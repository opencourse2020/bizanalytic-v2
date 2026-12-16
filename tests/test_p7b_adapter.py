from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import OperationalError, connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.analytics import services as analytics
from apps.ingestion import services as intake
from apps.ingestion.models import Dataset, DatasetVersion
from apps.reports import services as reports
from apps.workspaces import dashboard as adapter
from apps.workspaces.models import Workspace

from .test_p5a_workflow import customer, file, submit

pytestmark = pytest.mark.django_db(transaction=True)
State = DatasetVersion.State


@pytest.fixture
def owner(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "uploads"
    user, ws = customer("adapter")
    client.force_login(user)
    return user, ws


def home(client, ws):
    response = client.get(reverse("workspaces:detail", args=[ws.pk]))
    assert response.status_code == 200
    return response


def test_empty_then_versions(owner, client):
    user, ws = owner
    ctx = home(client, ws).context
    assert ctx["app_features"] == dict(reports=True, opportunities=True, analytics=True)
    empty = ctx["dashboard"]
    assert empty["datasets_total"] == 0 and empty["current"] is None
    assert not empty["reports_unavailable"] and empty["reports"] == []
    v = intake.upload(user, ws.pk, file(), "First")
    assert home(client, ws).context["dashboard"]["attention"]["version"].pk == v.pk
    assert home(client, ws).context["dashboard"]["current"]["counts"] == {}
    new = intake.upload(user, ws.pk, file(), "Second")
    assert home(client, ws).context["dashboard"]["current"]["version"].pk == new.pk
    submit(user, ws, v)
    v.refresh_from_db()
    observed = home(client, ws).context["dashboard"]
    assert observed["attention"]["version"].pk == new.pk
    args = user, ws.pk, v.dataset_id, v.number
    intake.finalize(*args, accept_exclusions=False, review_token=v.job_id)
    result = home(client, ws).context["dashboard"]
    assert result["current"]["version"].pk == new.pk and result["ready"]["version"].pk == v.pk
    assert result["ready"]["analysis_available"] and result["ready"]["counts"]["accepted"] == "2"
    assert result["ready"]["period_label"] == "2026-09-01 to 2026-09-30"
    assert result["ready"]["capabilities"]
    replacement = intake.upload(user, ws.pk, file(), "First", dataset_id=v.dataset_id)
    listing = client.get(reverse("ingestion:history", args=[ws.pk])).context["datasets"]
    first = next(d for d in listing if d.pk == v.dataset_id)
    assert first.latest_version.pk == replacement.pk and first.has_ready_version
    submit(user, ws, new)
    new.refresh_from_db()
    intake.finalize(
        user, ws.pk, new.dataset_id, new.number, accept_exclusions=False, review_token=new.job_id
    )
    result = home(client, ws).context["dashboard"]
    assert result["ready"]["version"].pk == new.pk
    assert result["attention"]["version"].pk == replacement.pk


@pytest.mark.parametrize(
    ("state", "blocked", "excluded", "stale", "expected"),
    [
        (State.SELECT_SHEET, False, 0, False, "attention"),
        (State.MAPPING, False, 0, False, "attention"),
        (State.PENDING, False, 0, False, "pending"),
        (State.PENDING, False, 0, True, "attention"),
        (State.FAILED, False, 0, False, "attention"),
        (State.REVIEW, True, 0, False, "attention"),
        (State.REVIEW, False, 1, False, "attention"),
        (State.REVIEW, False, 0, False, "attention"),
    ],
)
def test_version_states(owner, client, state, blocked, excluded, stale, expected):
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Fixture")
    now = timezone.now()
    reviewed = state == State.REVIEW
    DatasetVersion.objects.filter(pk=v.pk).update(
        state=state,
        mapping={"options": {}},
        validation={"blocked": blocked},
        excluded_count=excluded,
        raw_count=1200 + excluded if reviewed else 0,
        accepted_count=1200 if reviewed else 0,
        validated_at=now if reviewed else None,
        queued_at=now - timedelta(minutes=4) if stale else now,
        failure_code="queue_unavailable" if state == State.FAILED else "",
    )
    info = home(client, ws).context["dashboard"]
    card = info[expected]
    assert info["current"] == card and card["version"].pk == v.pk
    assert card["blocked"] == blocked and card["has_exclusions"] == bool(excluded)
    assert card["retry_available"] == (stale or state == State.FAILED)
    assert bool(card["failure"]) == (state == State.FAILED)
    assert card["counts"] == (
        {"raw": "1,201" if excluded else "1,200", "accepted": "1,200", "excluded": str(excluded)}
        if reviewed
        else {}
    )
    assert not card["analysis_available"]


def test_query_growth_and_report_relationship(owner, client):
    user, ws = owner

    def measured():
        with CaptureQueriesContext(connection) as captures:
            info = home(client, ws).context["dashboard"]
            for item in info["recent_datasets"]:
                assert item.latest_version.number >= 1
            for item in info["reports"]:
                assert item["document"]["title"] and item["document"]["dataset_version"] == 1
        return info, len(captures), [q["sql"] for q in captures]

    _, empty, _ = measured()
    spaces = []
    for index in range(7):
        v = intake.upload(user, ws.pk, file(), f"Synthetic {index}")
        submit(user, ws, v)
        v.refresh_from_db()
        args = user, ws.pk, v.dataset_id, v.number
        intake.finalize(*args, accept_exclusions=False, review_token=v.job_id)
        run = analytics.start(*args)
        report = reports.generate(user, ws.pk, run.pk, "diagnostic")
        if index in (0, 6):
            _, n, sql = measured()
            spaces.append(n)
            assert not any(
                'FROM "ingestion_shipment"' in q or '"reports_report"."document",' in q for q in sql
            )
    newest = intake.upload(user, ws.pk, file(), "New batch")
    info, n, _ = measured()
    assert len(info["reports"]) == len(info["recent_datasets"]) == 5
    assert info["latest_report"]["pk"] == report.pk and info["latest_report"]["version_id"] == v.pk
    assert (
        info["attention"]["version"].pk == newest.pk
        and info["latest_report"]["dataset_id"] != newest.dataset_id
    )
    assert spaces[0] == spaces[1] == n <= 15
    print(
        f"Actual dashboard GET queries: empty={empty}, one={spaces[0]}, seven={spaces[1]}, eight={n}"
    )


def test_degraded_and_disabled(owner, client, settings, monkeypatch):
    user, ws = owner

    def unavailable(*args):
        raise OperationalError

    monkeypatch.setattr(adapter, "report_list", unavailable)
    data = home(client, ws).context["dashboard"]
    assert data["reports_unavailable"] and data["notice"]["level"] == "warning"

    def bug(*args):
        raise AssertionError("programming error")

    monkeypatch.setattr(adapter, "report_list", bug)
    with pytest.raises(AssertionError, match="programming error"):
        home(client, ws)
    settings.ENVIRONMENT = "production"
    ctx = home(client, ws).context
    assert not any(ctx["app_features"].values())
    assert not ctx["dashboard"]["reports_unavailable"]
    assert client.get(reverse("reports:history", args=[ws.pk])).status_code == 404


@pytest.mark.parametrize(
    "condition", ["foreign", "suspended", "inactive", "closed", "unverified", "staff"]
)
def test_workspace_boundary(owner, client, condition):
    user, ws = owner
    if condition == "foreign":
        _, ws = customer("another-owner")
    elif condition == "suspended":
        Workspace.objects.filter(pk=ws.pk).update(status=Workspace.Status.SUSPENDED)
        settings = client.get(reverse("accounts:settings"))
        assert settings.status_code == 200 and settings.context["workspace"] is None
    else:
        changes = {
            "inactive": {"is_active": False},
            "closed": {"is_active": False, "closure_requested_at": timezone.now()},
            "unverified": {"verified_at": None},
            "staff": {"is_staff": True},
        }
        User.objects.filter(pk=user.pk).update(**changes[condition])
    assert client.get(reverse("workspaces:detail", args=[ws.pk])).status_code in (302, 404)


@pytest.mark.parametrize(
    ("origin", "token", "referer", "status"),
    [
        ("https://testserver", "valid", None, 200),
        ("null", "valid", None, 403),
        ("https://foreign.invalid", "valid", None, 403),
        ("https://testserver", "absent", None, 403),
        ("https://testserver", "invalid", None, 403),
        (None, "valid", "https://testserver/account/login/", 200),
        (None, "valid", "https://foreign.invalid/", 403),
        (None, "valid", None, 403),
    ],
)
def test_csrf_https(origin, token, referer, status):
    browser = Client(enforce_csrf_checks=True)
    path = reverse("accounts:login")
    page = browser.get(path, secure=True)
    assert (
        page.headers["Referrer-Policy"] == "same-origin"
        and "no-store" in page.headers["Cache-Control"]
    )
    data = {}
    if token != "absent":
        data["csrfmiddlewaretoken"] = (
            page.cookies["csrftoken"].value if token == "valid" else "invalid"
        )
    headers = {}
    if origin is not None:
        headers["HTTP_ORIGIN"] = origin
    if referer:
        headers["HTTP_REFERER"] = referer
    assert browser.post(path, data, secure=True, **headers).status_code == status


def test_private_mutations_and_feedback(owner):
    user, ws = owner
    browser = Client(enforce_csrf_checks=True)
    browser.force_login(user)
    path = reverse("accounts:settings")
    page = browser.get(path)
    assert page.context["workspace"] == ws
    token = page.cookies["csrftoken"].value
    for name, args in (
        ("accounts:settings", []),
        ("accounts:logout", []),
        ("accounts:close", []),
        ("ingestion:upload", [ws.pk]),
    ):
        path = reverse(name, args=args)
        assert (
            browser.post(path, {"csrfmiddlewaretoken": token}, HTTP_ORIGIN="null").status_code
            == 403
        )
    response = browser.post(
        reverse("accounts:settings"),
        {"first_name": "Synthetic", "csrfmiddlewaretoken": token},
        HTTP_ORIGIN="http://testserver",
        follow=True,
    )
    assert "Profile saved." in [str(m) for m in response.context["messages"]]
    assert browser.get(reverse("accounts:logout")).status_code == 405
    assert browser.get(reverse("accounts:close")).status_code == 200
    user.refresh_from_db()
    assert user.closure_requested_at is None
    assert (
        browser.get(reverse("ingestion:upload", args=[ws.pk])).headers["Referrer-Policy"]
        == "same-origin"
    )


def test_rate_response_and_verify_handoff(client):
    from apps.accounts.limits import IdentityRateLimitMiddleware

    for _ in range(IdentityRateLimitMiddleware.limits["accounts:password_reset"] + 1):
        response = client.post(
            reverse("accounts:password_reset"), {"email": "unknown@example.invalid"}
        )
    assert response.status_code == 429 and response.headers["Retry-After"] == "900"
    assert (
        response.headers["Content-Type"].startswith("text/html")
        and "no-store" in response.headers["Cache-Control"]
    )
    token = uuid4().hex
    invalid = client.get(reverse("accounts:verify", args=[token]))
    assert invalid.status_code == 200 and token.encode() not in invalid.content
    from apps.accounts.services import SIGNER

    token = SIGNER.sign_object({"id": 999, "nonce": uuid4().hex})
    link = reverse("accounts:verify", args=[token])
    response = client.get(link)
    assert response.status_code == 302 and response.headers["Referrer-Policy"] == "no-referrer"
    form = client.get(response.url)
    assert form.headers["Referrer-Policy"] == "same-origin" and token.encode() not in form.content
    assert client.post(response.url, {"password": "synthetic"}).status_code == 400


def test_empty_dataset_shell_and_customer_without_workspace(owner, client):
    user, ws = owner
    Dataset.objects.create(workspace=ws, name="Versionless synthetic dataset")
    info = home(client, ws).context["dashboard"]
    assert info["datasets_total"] == 1 and info["recent_datasets"][0].latest_version is None
    assert info["ready"] is info["attention"] is info["current"] is None
    account = User.objects.create_user("standalone@example.invalid", verified_at=timezone.now())
    client.force_login(account)
    response = client.get(reverse("accounts:settings"))
    assert response.status_code == 200 and response.context["workspace"] is None
    assert not any(response.context["app_features"].values())


def test_verification_tabs_cannot_switch_account(client, mailoutbox):
    from .test_p4_identity import PASSWORD, verification_path

    def handoff(email):
        client.post(
            reverse("accounts:register"),
            {"email": email, "password1": PASSWORD, "password2": PASSWORD},
        )
        return client.get(verification_path(mailoutbox[-1])).url

    first = handoff("first@example.invalid")
    second = handoff("second@example.invalid")
    assert first != second
    assert client.post(first, {"password": PASSWORD}).status_code == 400
    assert not User.objects.filter(verified_at__isnull=False).exists()
    assert client.post(second, {"password": PASSWORD}).url == reverse("accounts:verified")
    assert client.post(second, {"password": PASSWORD}).status_code == 400
    assert User.objects.filter(email="second@example.invalid", verified_at__isnull=False).exists()


@pytest.mark.parametrize(
    ("name", "args"),
    [
        ("accounts:verify", ["synthetic-invalid-link"]),
        ("accounts:password_reset_confirm", ["MQ", "synthetic-invalid-link"]),
    ],
)
def test_token_urls_protected_on_csrf_rejection(name, args):
    response = Client(enforce_csrf_checks=True).post(reverse(name, args=args), secure=True)
    assert response.status_code == 403
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "no-store" in response.headers["Cache-Control"]
    assert b"synthetic-invalid-link" not in response.content
