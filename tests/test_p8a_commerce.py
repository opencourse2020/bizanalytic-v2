import hashlib
import hmac
import json
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.db import IntegrityError, connections, transaction
from django.http import Http404
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.analytics import services as analytics
from apps.commerce import provider, services
from apps.commerce.models import Attempt, DiagnosticUse, Offer, Purchase, Receipt
from apps.ingestion import services as intake
from apps.interpretation import services as interpretations
from apps.reports import services as reports
from apps.workspaces.models import Workspace

from .p5a_fixtures import MINIMAL
from .test_p5a_workflow import customer, file, submit
from .test_p5c_runs import ready as ready

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def shop(ready, settings, monkeypatch):
    args, _ = ready
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = 1
    settings.STRIPE_TEST_WEBHOOK_SECRET = "whsec_synthetic"
    Offer.objects.create(price="price_fixture", currency="usd", minor_units=1234, active=True)
    monkeypatch.setattr(
        provider, "create", lambda a: ("cs_test_fixture", "https://checkout.stripe.com/example")
    )
    return args


def payload(shop, monkeypatch):
    order, _ = services.checkout(*shop)
    attempt = order.attempts.get()
    data = {
        "id": attempt.session,
        "mode": "payment",
        "livemode": False,
        "client_reference_id": str(order.pk),
        "metadata": {"attempt": str(attempt.pk)},
        "amount_total": 1234,
        "currency": "usd",
        "status": "complete",
        "payment_status": "paid",
        "payment_intent": "pi_fixture",
        "line_items": {
            "has_more": False,
            "data": [{"price": {"id": "price_fixture"}, "quantity": 1}],
        },
    }
    monkeypatch.setattr(provider, "retrieve", lambda sid: data)
    event = {
        "id": "evt_fixture",
        "object": "event",
        "livemode": False,
        "type": "checkout.session.completed",
        "data": {"object": data.copy()},
    }
    return order, data, event


def signed(client, event, valid=True, age=0):
    raw = json.dumps(event).encode()
    stamp = str(int(time.time()) - age)
    digest = hmac.new(b"whsec_synthetic", stamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
    return client.post(
        reverse("commerce:webhook"),
        raw,
        content_type="application/json",
        HTTP_STRIPE_SIGNATURE=f"t={stamp},v1={digest if valid else 'bad'}",
    )


def race(func):
    barrier = Barrier(2)

    def execute():
        try:
            barrier.wait(timeout=10)
            return func()
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(lambda _: execute(), range(2)))


def test_lifecycle(shop, client, monkeypatch):
    user, ws, analysis = shop
    client.force_login(user)
    checkout = reverse("commerce:checkout", args=[ws, analysis])
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert csrf.post(checkout).status_code == 403
    current = services.source(*shop).version
    start = reverse("analytics:start", args=[ws, current.dataset_id, current.number])
    assert client.post(start, {"confirm": "on"}, follow=True).json()["analysis"] == analysis
    assert client.get(reverse("commerce:allowance", args=[ws])).json()["remaining_diagnostics"] == 1
    preflight = client.get(reverse("commerce:offer", args=[ws, analysis])).json()
    assert preflight["offer"] == {"currency": "usd", "minor_units": 1234}
    assert preflight["unavailable_measures"] and preflight["refund_terms"] == "pending_owner_policy"
    assert client.post(checkout, {"price": "1"}).status_code == 400
    assert client.post(checkout).status_code == 303
    order, data, event = payload(shop, monkeypatch)
    assert Attempt.objects.count() == Purchase.objects.count() == 1
    status = reverse("commerce:status", args=[ws, order.pk])
    assert client.get(status).json()["entitled"] is False
    with pytest.raises(Http404):
        reports.generate(*shop, "advanced")
    assert signed(client, event, False).status_code == 400 and not Receipt.objects.exists()
    assert signed(client, event, age=600).status_code == 400
    for field, wrong in [
        ("amount_total", 1),
        ("currency", "cad"),
        ("client_reference_id", "wrong"),
        ("livemode", True),
    ]:
        original = data[field]
        data[field] = wrong
        assert signed(client, event).status_code == 400 and not Receipt.objects.exists()
        data[field] = original
    data["payment_status"] = "unpaid"
    assert signed(client, event).status_code == 200
    assert client.get(status).json()["payment"] == "pending"
    data["payment_status"] = "paid"
    event.update(id="evt_success", type="checkout.session.async_payment_succeeded")
    assert signed(client, event).status_code == 200
    assert signed(client, event).status_code == 200
    services.process(dict(event, id="evt_old", type="checkout.session.expired"))
    assert order.attempts.get().state == "paid"
    with monkeypatch.context() as m:

        def fail(*args, **kwargs):
            raise ValueError("test")

        m.setattr(reports, "assemble", fail)
        assert client.post(reverse("commerce:fulfill", args=[ws, analysis])).status_code == 503
    state = client.get(status).json()
    assert state["entitled"] and state["fulfillment"] == "failed"
    report = services.fulfill(*shop)
    assert services.fulfill(*shop).pk == report.pk
    assert client.get(reverse("reports:download", args=[ws, report.pk])).status_code == 200
    assert services.checkout(*shop)[1] is None
    public_pdf = client.get("/sample-report/download.pdf")
    assert (
        hashlib.sha256(public_pdf.content).hexdigest()
        == "29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54"
    )
    other, other_ws = customer("other-shop")
    client.force_login(other)
    for path in [
        status,
        reverse("reports:detail", args=[other_ws.pk, report.pk]),
        reverse("commerce:status", args=[other_ws.pk, order.pk]),
    ]:
        assert client.get(path).status_code == 404


def test_concurrent_checkout_events_and_grants(shop, monkeypatch):
    assert len(set(race(lambda: services.checkout(*shop)[0].pk))) == 1
    order, _, event = payload(shop, monkeypatch)
    race(lambda: services.process(event))
    assert Receipt.objects.count() == 1 and Attempt.objects.count() == 1
    order.refresh_from_db()
    assert order.paid_intent == "pi_fixture"
    with pytest.raises(IntegrityError), transaction.atomic():
        Purchase.objects.filter(pk=order.pk).update(paid_intent=None)


def test_diagnostic_usage(shop, monkeypatch, settings):
    user, ws, analysis = shop
    with pytest.raises(Http404):
        services.diagnostic(user, ws, analysis + 999)
    with monkeypatch.context() as m:

        def fail(*args, **kwargs):
            raise RuntimeError

        m.setattr(reports, "assemble", fail)
        with pytest.raises(provider.Unavailable, match="diagnostic_retry"):
            services.diagnostic(*shop)
    assert not DiagnosticUse.objects.exists()
    assert len(set(race(lambda: services.diagnostic(*shop).pk))) == 1
    assert services.remaining(user, ws) == 0
    assert DiagnosticUse.objects.count() == 1
    settings.ENVIRONMENT = "production"
    with pytest.raises(Http404):
        services.diagnostic(*shop)


def test_reversal_records_and_closed_access(shop, monkeypatch):
    order, _, event = payload(shop, monkeypatch)
    services.process(
        dict(
            event,
            id="evt_dispute",
            type="charge.dispute.created",
            data={
                "object": {
                    "id": "dp_example",
                    "payment_intent": "pi_fixture",
                    "status": "needs_response",
                }
            },
        )
    )
    services.process(event)
    user, ws, _ = shop
    assert services.purchase_for(user, ws, order.pk).paid_intent
    refund = dict(
        event,
        id="evt_refund",
        type="charge.refunded",
        data={
            "object": {
                "id": "ch_fixture",
                "status": "succeeded",
                "refunded": False,
                "payment_intent": "pi_fixture",
            }
        },
    )
    services.process(refund)
    assert Receipt.objects.get(event="evt_refund").provider_status == "partial_refund"
    workspace = order.workspace
    workspace.status = "suspended"
    workspace.save(update_fields=["status"])
    with pytest.raises(Http404):
        services.purchase_for(user, ws, order.pk)
    workspace.status = Workspace.Status.ACTIVE
    workspace.save(update_fields=["status"])
    user.closure_requested_at = timezone.now()
    user.is_active = False
    user.save(update_fields=["is_active", "closure_requested_at"])
    with pytest.raises(Http404):
        services.fulfill(*shop)


def test_provider_checkout_parameters(ready, settings, monkeypatch):
    args, _ = ready
    settings.COMMERCE_SANDBOX = True
    Offer.objects.create(price="price_test", currency="cad", minor_units=1255, active=True)
    order, attempt = services.prepare(*args)
    api = Mock()
    price = SimpleNamespace(
        id="price_test",
        livemode=False,
        active=True,
        type="one_time",
        currency="cad",
        unit_amount=1255,
        billing_scheme="per_unit",
    )
    api.prices.retrieve.return_value = price
    api.checkout.sessions.create.return_value = SimpleNamespace(
        id="cs_test_X", livemode=False, url="https://checkout.stripe.com/c/pay/test"
    )
    monkeypatch.setattr(provider, "client", lambda: SimpleNamespace(v1=api))
    assert provider.create(attempt)[0] == "cs_test_X"
    params = api.checkout.sessions.create.call_args.args[0]
    assert params["currency"] == "cad" and params["metadata"] == {"attempt": str(attempt.pk)}
    assert params["line_items"] == [{"price": "price_test", "quantity": 1}]
    assert (
        params["success_url"]
        == params["cancel_url"]
        == settings.COMMERCE_RETURN_ORIGIN
        + reverse("commerce:status", args=[order.workspace_id, order.pk])
    )
    assert api.checkout.sessions.create.call_args.kwargs["options"]["idempotency_key"] == str(
        attempt.pk
    )
    price.unit_amount = 1
    with pytest.raises(provider.Unavailable, match="price_mismatch"):
        provider.create(attempt)
    settings.COMMERCE_RETURN_ORIGIN = "http://example.org"
    with pytest.raises(provider.Unavailable, match="return_origin"):
        provider.create(attempt)
    assert api.checkout.sessions.create.call_count == 1


def test_pinned_fulfillment_and_private_boundaries(shop, client, monkeypatch):
    user, ws, analysis = shop
    chosen = interpretations.submit(*shop)
    chosen.refresh_from_db()
    assert chosen.state == "complete"
    prior = reports._generate(*shop, "advanced", interpretation_id=chosen.pk)
    document = prior.document
    client.force_login(user)
    detail = reverse("reports:detail", args=[ws, prior.pk])
    assert client.get(detail).status_code == 404
    for name in (
        "opportunities:history",
        "interpretation:history",
        "analytics:history",
        "optimization:history",
    ):
        assert client.get(reverse(name, args=[ws])).status_code == 404
    order, _, event = payload(shop, monkeypatch)
    assert order.interpretation_id == chosen.pk
    services.process(event)
    assert services.fulfill(*shop).pk == prior.pk
    prior.refresh_from_db()
    assert prior.document == document and client.get(detail).status_code == 200
    with pytest.raises(IntegrityError), transaction.atomic():
        Purchase.objects.filter(pk=order.pk).update(interpretation=None)


def test_allowance_and_terminal_checkout(shop, settings, client, monkeypatch):
    user, ws, analysis = shop
    client.force_login(user)
    path = reverse("commerce:diagnostic", args=[ws, analysis])
    for limit, code in ((None, "allowance_unconfigured"), (0, "allowance_exhausted")):
        settings.DIAGNOSTIC_ALLOWANCE = limit
        response = client.post(path)
        assert response.status_code == 409 and response.json()["error"] == code
    order, data, event = payload(shop, monkeypatch)
    data.update(status="expired", payment_status="unpaid")
    services.process(dict(event, type="checkout.session.expired"))
    assert order.attempts.get().state == "expired"
    assert services.prepare(*shop)[1].state == "initiated"
    assert order.attempts.count() == 2
    fresh = order.attempts.get(state="initiated")
    data["metadata"] = {"attempt": str(fresh.pk)}
    data.update(id="cs_test_second", status="complete")
    services.process(
        dict(
            event,
            id="evt_failed",
            type="checkout.session.async_payment_failed",
            data={"object": data},
        )
    )
    fresh.refresh_from_db()
    assert fresh.state == "failed" and not services.purchase_for(user, ws, order.pk).paid_intent


def test_two_versions_competing_for_one_diagnostic_and_paid_scope(shop, monkeypatch):
    user, ws, first = shop
    first_run = services.source(*shop)
    version = intake.upload(
        user, ws, file(MINIMAL), "Second version", dataset_id=first_run.version.dataset_id
    )
    submit(user, Workspace.objects.get(pk=ws), version)
    version.refresh_from_db()
    args = user, ws, version.dataset_id, version.number
    intake.finalize(*args, accept_exclusions=False, review_token=version.job_id)
    second = analytics.start(*args).pk
    barrier = Barrier(2)

    def consume(analysis):
        try:
            barrier.wait(timeout=10)
            services.diagnostic(user, ws, analysis)
            return "delivered"
        except services.AllowanceUnavailable as exc:
            return str(exc)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(consume, [first, second])) == ["allowance_exhausted", "delivered"]
    assert DiagnosticUse.objects.count() == 1
    order, _, event = payload(shop, monkeypatch)
    services.process(event)
    with pytest.raises(Http404):
        services.fulfill(user, ws, second)
    with pytest.raises(IntegrityError), transaction.atomic():
        Purchase.objects.filter(pk=order.pk).update(version=version)
