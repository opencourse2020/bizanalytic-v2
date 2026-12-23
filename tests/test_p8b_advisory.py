from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

import pytest
from django.contrib.auth.models import Permission
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, connections, transaction
from django.test import Client
from django.urls import reverse

from apps.accounts.models import User
from apps.advisory import services
from apps.advisory.models import Lead
from apps.commerce.models import Delivery, DiagnosticUse, Purchase
from apps.reports import services as reports

from .test_p5a_workflow import customer
from .test_p5c_runs import ready as ready

pytestmark = pytest.mark.django_db(transaction=True)


def path(service="freight"):
    return reverse("advisory:inquiry") + "?service=" + service


def body(client, service="freight", **values):
    form = client.get(path(service)).context["form"]
    return {
        "name": "Synthetic Prospect",
        "email": "buyer@example.invalid",
        "submission": form.initial["submission"],
        **values,
    }


@pytest.mark.parametrize(
    ("service", "inputs"),
    [
        ("freight", {"modes": ["ltl", "ftl"], "annual_spend": "under_250k"}),
        ("ecommerce", {"monthly_orders": "under_1k", "carriers": "Synthetic parcel carrier"}),
    ],
)
def test_public_intake_and_replay(client, service, inputs):
    for url in (
        "/pricing/",
        "/contact/",
        "/freight-advisory/" if service == "freight" else "/ecommerce-advisory/",
    ):
        assert path(service) in client.get(url).content.decode()
    data = body(client, service, **inputs)
    for _ in range(2):
        assert client.post(path(service), data).url == reverse("advisory:received")
    lead = Lead.objects.get()
    assert (
        lead.service == service and lead.source == "public" and lead.qualification_inputs == inputs
    )
    assert not lead.report_id and not lead.workspace_id and not lead.consent_at
    assert (
        lead.events.count() == 1
        and len(mail.outbox) == 2
        and lead.acknowledgement == lead.staff_notice == "sent"
    )
    assert client.post(path(service), {**data, "name": "Other"}).status_code == 409
    assert lead.name not in client.get(reverse("advisory:received")).content.decode()
    assert not any(lead.email in m.body or lead.name in m.body for m in mail.outbox)


def test_validation_token_binding_and_provisional_config(client, settings):
    settings.ADVISORY_MONTHLY_ORDER_BANDS = [("pilot", "Pilot range")]
    settings.ADVISORY_REQUIRED_FIELDS = ("company",)
    assert client.get(path("other")).status_code == 404
    assert client.get(path() + "&service=ecommerce").status_code == 404
    data = body(client, "ecommerce", monthly_orders="wrong")
    response = client.post(path("ecommerce"), data)
    assert response.status_code == 400 and set(response.context["form"].errors) == {
        "monthly_orders",
        "company",
    }
    data.update(company="Example", monthly_orders="pilot")
    assert Client().post(path("ecommerce"), data).status_code == 400
    assert client.post(path(), data).status_code == 400
    assert client.post(path("ecommerce"), dict(data, submission="invalid")).status_code == 400
    assert (
        client.post(path("ecommerce"), dict(data, share_report="on", report=1)).status_code == 400
    )
    assert not Lead.objects.exists()
    assert client.post(path("ecommerce"), data).status_code == 302


def test_peer_throttle_and_csrf(client):
    for _ in range(20):
        assert client.post(path(), {}).status_code == 400
    response = client.post(path(), {}, HTTP_X_FORWARDED_FOR="192.0.2.92")
    assert response.status_code == 429 and int(response["Retry-After"]) > 0
    assert Client(enforce_csrf_checks=True).post(path(), {}).status_code == 403
    assert not Lead.objects.exists()


def test_concurrent_replay(client):
    data = body(client)
    barrier = Barrier(2)

    def post():
        try:
            other = Client()
            other.cookies = client.cookies.copy()
            barrier.wait(timeout=10)
            return other.post(path(), data).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = [pool.submit(post) for _ in range(2)]
        assert [result.result(timeout=30) for result in outcomes] == [302, 302]
    assert Lead.objects.get().events.count() == 1 and len(mail.outbox) == 2


def test_notification_failure_is_visible_and_not_retried(client):
    data = body(client)
    with patch("apps.advisory.services.send_mail", side_effect=[OSError("test"), 1]) as sender:
        assert client.post(path(), data).status_code == 302
        assert client.post(path(), data).status_code == 302
        assert sender.call_count == 2
    lead = Lead.objects.get()
    assert lead.acknowledgement == "failed" and lead.staff_notice == "sent"


def test_database_constraints(client):
    client.post(path(), body(client))
    for update in (
        {"service": "other"},
        {"status": "other"},
        {"consent_scope": "report-metadata-1"},
        {"source": "workspace"},
    ):
        with pytest.raises(IntegrityError), transaction.atomic():
            Lead.objects.update(**update)


def test_consent_authorization_and_policy_changes(client, ready, settings):
    args, _ = ready
    user, workspace, _ = args
    report = reports.generate(*args, "diagnostic")
    client.force_login(user)
    data = body(client, report=str(report.pk))
    assert client.post(path(), data).status_code == 302
    private = Lead.objects.get()
    assert (
        private.workspace_id == workspace
        and private.report_id is None
        and private.consent_scope == ""
    )
    shared = body(client, report=str(report.pk), share_report="on")
    settings.COMMERCE_SANDBOX = True
    assert client.post(path(), shared).status_code == 400
    settings.COMMERCE_SANDBOX = False
    assert client.post(path(), shared).status_code == 302
    lead = Lead.objects.get(report=report)
    assert lead.consent_at and lead.consent_scope == "report-metadata-1"
    assert services.shared_context(lead).startswith(f"Report {report.pk} · Freight diagnostic")
    assert not any(m.objects.exists() for m in (Purchase, Delivery, DiagnosticUse))
    other, _ = customer("foreign-prospect")
    client.force_login(other)
    assert client.post(path(), body(client, report=report.pk, share_report="on")).status_code == 400
    assert Lead.objects.count() == 2
    settings.COMMERCE_SANDBOX = True
    assert services.shared_context(lead).startswith("Unavailable")
    settings.COMMERCE_SANDBOX = False
    detail = reverse("admin:advisory_lead_change", args=[lead.pk])
    reader = staff("private-context-reader", "view_lead", "view_shared_context")
    client.force_login(reader)
    html = client.get(detail).content.decode()
    assert f"Report {report.pk} · Freight diagnostic" in html
    assert "SYN-0" not in html and "opportunity_register" not in html
    reader.user_permissions.remove(Permission.objects.get(codename="view_shared_context"))
    assert "Shared report context" not in client.get(detail).content.decode()
    settings.COMMERCE_SANDBOX = False
    user.workspace.status = "suspended"
    user.workspace.save(update_fields=["status"])
    assert services.shared_context(lead).startswith("Unavailable")


def staff(label, *permissions):
    user = User.objects.create_user(label + "@example.invalid", is_staff=True)
    user.user_permissions.set(
        Permission.objects.filter(content_type__app_label="advisory", codename__in=permissions)
    )
    return user


def test_staff_workflow_and_concurrent_change_guard(client):
    client.post(path(), body(client))
    lead = Lead.objects.get()
    change = reverse("admin:advisory_lead_change", args=[lead.pk])
    viewer = staff("observer", "view_lead")
    agent = staff("advisor", "change_lead")
    outsider = staff("unassigned")
    form = {
        "expected_revision": 1,
        "status": "qualifying",
        "assigned_to": agent.pk,
        "follow_up_on": "2027-01-02",
        "note": "Discovery fit requires human review.",
    }
    client.force_login(outsider)
    assert client.get(change).status_code == 403
    client.force_login(viewer)
    assert client.get(change).status_code == 200
    assert "Shared report context" not in client.get(change).content.decode()
    assert client.post(change, form).status_code == 403
    client.force_login(agent)
    assert client.post(change, dict(form, assigned_to=outsider.pk)).status_code == 200
    assert client.post(change, dict(form, status="engaged")).status_code == 200
    assert client.post(change, form).status_code == 302
    lead.refresh_from_db()
    assert lead.assigned_to == agent and lead.status == "qualifying" and lead.revision == 2
    assert lead.events.last().actor == agent and lead.events.last().note == form["note"]
    assert client.post(change, dict(form, note="stale")).status_code == 200
    assert lead.events.count() == 2
    for i, status in enumerate(("discovery", "proposal", "engaged"), 2):
        assert (
            client.post(change, dict(form, status=status, expected_revision=i)).status_code == 302
        )
    assert lead.events.count() == 5
    assert client.get(reverse("admin:advisory_lead_delete", args=[lead.pk])).status_code == 403


def test_attachment_rejected_and_external_delivery_disabled(client, settings):
    data = body(client)
    data["attachment"] = SimpleUploadedFile("sample.txt", b"synthetic")
    assert client.post(path(), data).status_code == 400 and not Lead.objects.exists()
    del data["attachment"]
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    with patch("apps.advisory.services.send_mail") as sender:
        assert client.post(path(), data).status_code == 302
        sender.assert_not_called()
    lead = Lead.objects.get()
    assert lead.acknowledgement == lead.staff_notice == "disabled"


def test_email_budget_across_new_forms_and_peers(client):
    for i in range(6):
        assert client.post(path(), body(client), REMOTE_ADDR=f"192.0.2.{i + 1}").status_code == 302
    denied = client.post(path(), body(client), REMOTE_ADDR="192.0.2.12")
    assert denied.status_code == 429 and Lead.objects.count() == 6 and len(mail.outbox) == 12
