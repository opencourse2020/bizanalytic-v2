"""P7B-CL-FINAL: database-backed dashboard and history scenarios on the actual routes.

Each test requests the real `workspaces:detail` or `ingestion:history` route with the combined
backend adapter (apps/workspaces/dashboard.py) and asserts what the production templates render.
Setup method, recorded per scenario in docs/design/P7B_FINAL_ACCEPTANCE_REPORT.md:

    service    created only through existing P5A/P5B/P6B services (upload, submit_mapping,
               finalize, analytics.start, reports.generate), as a customer would
    record     a service-created version whose state fields are then set directly, because the
               test environment runs validation eagerly and cannot hold a version in that state
               (the same method as tests/test_p7b_adapter.py)
    fault      a monkeypatched report lookup raising OperationalError

All data is synthetic. Nothing here is fixture-only presentation: those states are in
tests/test_p7b_dashboard.py.
"""

import re
from datetime import timedelta

import pytest
from django.db import OperationalError
from django.urls import reverse
from django.utils import timezone

from apps.analytics import services as analytics
from apps.ingestion import services as intake
from apps.ingestion.models import DatasetVersion
from apps.reports import services as reports
from apps.workspaces import dashboard as adapter
from apps.workspaces.models import Workspace

from .p5a_fixtures import EXCEPTIONS, workbook
from .test_p5a_workflow import customer, file, submit
from .test_p7b_accounts import assert_page

pytestmark = pytest.mark.django_db(transaction=True)
State = DatasetVersion.State
BANNED = ("$118", "annualized", "annualised", "savings", "estimated potential")


@pytest.fixture
def owner(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "uploads"
    user, ws = customer("p7b-final")
    client.force_login(user)
    return user, ws


def page(client, ws):
    response = client.get(reverse("workspaces:detail", args=[ws.pk]))
    assert response.status_code == 200
    html = response.content.decode()
    assert_page(html)
    lower = html.lower()
    for word in BANNED:
        assert word not in lower, word
    return html, response.context["dashboard"]


def ready(user, ws, name, *, data=None):
    """service: upload, map, validate and finalize a version."""
    v = intake.upload(user, ws.pk, file(data) if data else file(), name)
    submit(user, ws, v)
    v.refresh_from_db()
    intake.finalize(
        user, ws.pk, v.dataset_id, v.number, accept_exclusions=False, review_token=v.job_id
    )
    v.refresh_from_db()
    return v


def version_url(ws, v):
    return reverse("ingestion:version", args=[ws.pk, v.dataset_id, v.number])


def section(html, title_id):
    match = re.search(rf'<section[^>]*aria-labelledby="{title_id}".*?</section>', html, re.S)
    assert match, title_id
    return match.group(0)


def test_s01_empty_workspace(owner, client):  # service
    user, ws = owner
    html, data = page(client, ws)
    assert data["datasets_total"] == 0 and data["current"] is None
    assert "Upload your first freight dataset" in html
    assert "Data readiness" not in html and "In progress" not in html


def test_s02_worksheet_selection(owner, client):  # service
    user, ws = owner
    v = intake.upload(user, ws.pk, file(workbook(second=True), "synthetic.xlsx"), "Workbook")
    assert v.state == State.SELECT_SHEET
    html, data = page(client, ws)
    assert data["attention"]["version"].pk == v.pk
    assert f'href="{version_url(ws, v)}">Select worksheet</a>' in html


def test_s03_mapping_required(owner, client):  # service
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Mapping")
    html, _ = page(client, ws)
    assert "Confirm your column mapping" in html
    assert f'href="{version_url(ws, v)}">Confirm mapping</a>' in html


def test_s04_pending_validation_is_not_a_task(owner, client):  # record
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Pending")
    DatasetVersion.objects.filter(pk=v.pk).update(
        state=State.PENDING, mapping={"options": {}}, queued_at=timezone.now()
    )
    html, data = page(client, ws)
    assert data["pending"]["version"].pk == v.pk and data["attention"] is None
    card = section(html, "processing-title")
    assert "In progress" in card and "You don't need to do anything now" in card
    assert "Next step" not in html and "Retry" not in html
    assert f'href="{version_url(ws, v)}">View progress</a>' in card


def test_s04b_stale_pending_becomes_attention(owner, client):  # record
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Stale")
    DatasetVersion.objects.filter(pk=v.pk).update(
        state=State.PENDING,
        mapping={"options": {}},
        queued_at=timezone.now() - timedelta(minutes=5),
    )
    html, data = page(client, ws)
    assert data["attention"]["retry_available"]
    assert "Validation is taking longer than expected" in html
    assert f'href="{version_url(ws, v)}">Retry validation</a>' in html


def test_s05_blocking_validation(owner, client):  # record
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Blocked")
    DatasetVersion.objects.filter(pk=v.pk).update(
        state=State.REVIEW,
        validation={"blocked": True},
        validated_at=timezone.now(),
        raw_count=1200,
        accepted_count=1200,
        excluded_count=0,
    )
    html, _ = page(client, ws)
    assert "Fix the blocking issues" in html
    assert f'href="{version_url(ws, v)}">Review issues</a>' in html


def test_s06_review_without_exclusions(owner, client):  # service
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Clean")
    submit(user, ws, v)
    v.refresh_from_db()
    assert v.state == State.REVIEW and v.excluded_count == 0
    html, data = page(client, ws)
    assert not data["attention"]["has_exclusions"] and not data["attention"]["blocked"]
    assert f'href="{version_url(ws, v)}">Finalize dataset</a>' in html
    facts = re.search(r'<dl class="bz-facts.*?</dl>', html, re.S).group(0)
    assert "<dt>Excluded</dt><dd>0</dd>" in facts  # an actual zero is shown as 0


def test_s07_review_requires_exclusion_acceptance(owner, client):  # service
    user, ws = owner
    v = intake.upload(user, ws.pk, file(EXCEPTIONS), "Exceptions")
    submit(user, ws, v)
    v.refresh_from_db()
    assert v.state == State.REVIEW and v.excluded_count > 0
    html, data = page(client, ws)
    card = data["attention"]
    if card["blocked"]:
        pytest.fail("synthetic exceptions fixture blocked; scenario needs a nonblocking review")
    assert "Review excluded rows, then finalize" in html
    assert f'href="{version_url(ws, v)}">Review exclusions</a>' in html
    assert card["counts"]["excluded"] in html


@pytest.mark.parametrize(("mapping", "action"), [({"options": {}}, "Retry or remap"), ({}, None)])
def test_s08_s09_failed_processing(owner, client, mapping, action):  # record
    user, ws = owner
    v = intake.upload(user, ws.pk, file(), "Failed")
    DatasetVersion.objects.filter(pk=v.pk).update(
        state=State.FAILED, mapping=mapping, failure_code="queue_unavailable"
    )
    html, data = page(client, ws)
    assert data["attention"]["retry_available"] is bool(mapping)
    assert "Processing didn't finish" in html and data["attention"]["failure"] in html
    label = action or "Open version"
    assert f'href="{version_url(ws, v)}">{label}</a>' in html
    if not action:
        assert "Retry" not in html


def test_s10_ready_dataset(owner, client):  # service
    user, ws = owner
    v = ready(user, ws, "Ready")
    html, data = page(client, ws)
    assert data["attention"] is None and data["ready"]["version"].pk == v.pk
    start = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    assert "Your dataset is ready" in html and f'href="{start}">Analyse this dataset</a>' in html
    readiness = section(html, "readiness-title")
    assert "2026-09-01 to 2026-09-30" in readiness
    for label in ("Source rows", "Accepted shipments", "Excluded rows"):
        assert f"<dt>{label}</dt>" in readiness
    assert "Not available" not in readiness
    assert "What this data supports" in readiness


def test_s11_older_ready_plus_newer_unfinished(owner, client):  # service
    user, ws = owner
    old = ready(user, ws, "Older ready")
    new = intake.upload(user, ws.pk, file(), "Newer upload")
    html, data = page(client, ws)
    assert data["attention"]["version"].pk == new.pk and data["ready"]["version"].pk == old.pk
    assert f'href="{version_url(ws, new)}">Confirm mapping</a>' in html
    readiness = section(html, "readiness-title")
    assert "Older ready" in readiness and "stays available" in readiness
    start = reverse("analytics:start", args=[ws.pk, old.dataset_id, old.number])
    assert f'href="{start}">Analyse this version</a>' in readiness
    assert f'href="{version_url(ws, old)}">View ready version</a>' in readiness
    assert html.index("next-step-title") < html.index("readiness-title")


def test_s12_older_ready_plus_pending(owner, client):  # service + record
    user, ws = owner
    old = ready(user, ws, "Older ready")
    new = intake.upload(user, ws.pk, file(), "Validating")
    DatasetVersion.objects.filter(pk=new.pk).update(
        state=State.PENDING, mapping={"options": {}}, queued_at=timezone.now()
    )
    html, data = page(client, ws)
    assert data["pending"]["version"].pk == new.pk and data["ready"]["version"].pk == old.pk
    assert "Checking your shipments" in section(html, "processing-title")
    assert "Older ready" in section(html, "readiness-title")
    assert "Next step" not in html


def test_s13_multiple_ready_versions(owner, client):  # service
    user, ws = owner
    first = ready(user, ws, "First ready")
    second = ready(user, ws, "Second ready")
    html, data = page(client, ws)
    assert data["ready"]["version"].pk == second.pk
    readiness = section(html, "readiness-title")
    assert "Second ready" in readiness and "First ready" not in readiness
    recent = section(html, "recent-datasets-title")
    assert "First ready" in recent and "Second ready" in recent
    assert first.pk != second.pk


def test_s14_s15_reports_keep_their_own_version(owner, client):  # service
    user, ws = owner
    old = ready(user, ws, "Reported dataset")
    run = analytics.start(user, ws.pk, old.dataset_id, old.number)
    report = reports.generate(user, ws.pk, run.pk, "diagnostic")
    newer = intake.upload(user, ws.pk, file(), "Reported dataset", dataset_id=old.dataset_id)
    other = intake.upload(user, ws.pk, file(), "Unrelated upload")
    html, data = page(client, ws)
    latest = data["latest_report"]
    assert latest["pk"] == report.pk and latest["version_id"] == old.pk
    assert data["attention"]["version"].pk == other.pk and newer.number == 2
    card = section(html, "recent-reports-title")
    assert "Latest report" in card
    assert reverse("reports:detail", args=[ws.pk, report.pk]) in card
    assert f"Built from dataset version {old.number}" in card
    source = reverse("ingestion:dataset", args=[ws.pk, old.dataset_id])
    assert f'href="{source}">View source dataset</a>' in card
    assert "/pdf/" not in card and "Buy" not in card and "Regenerate" not in card


def test_s16_report_history_unavailable(owner, client, monkeypatch):  # fault
    user, ws = owner
    ready(user, ws, "Ready")

    def unavailable(*args):
        raise OperationalError("synthetic outage")

    monkeypatch.setattr(adapter, "report_list", unavailable)
    html, data = page(client, ws)
    assert data["reports_unavailable"]
    assert 'role="status"' in html and "Report history unavailable" in html
    assert "Report history is temporarily unavailable" in section(html, "recent-reports-title")
    assert "No saved reports yet" not in html and "synthetic outage" not in html
    assert "Data readiness" in html  # the outage does not hide the ready version


def test_s17_disabled_analytical_features(owner, client, settings):  # service
    user, ws = owner
    v = ready(user, ws, "Ready")
    settings.ENVIRONMENT = "production"
    html, data = page(client, ws)
    assert not data["ready"]["analysis_available"]
    assert "/analytics/" not in html and "/reports/" not in html and "/opportunities/" not in html
    assert "Analysis isn't available in this workspace yet" in html
    assert f'href="{version_url(ws, v)}">View dataset</a>' in html


def test_s18_suspended_workspace(owner, client):  # record
    user, ws = owner
    Workspace.objects.filter(pk=ws.pk).update(status=Workspace.Status.SUSPENDED)
    assert client.get(reverse("workspaces:detail", args=[ws.pk])).status_code == 404
    assert client.get(reverse("ingestion:history", args=[ws.pk])).status_code == 404
    settings_page = client.get(reverse("accounts:settings"))
    assert settings_page.status_code == 200
    assert f"/workspace/{ws.pk}/" not in settings_page.content.decode()


def test_s20_dataset_history_latest_and_ready(owner, client):  # service
    user, ws = owner
    old = ready(user, ws, "Replaced dataset")
    intake.upload(user, ws.pk, file(), "Replaced dataset", dataset_id=old.dataset_id)
    only_ready = ready(user, ws, "Ready only")
    intake.upload(user, ws.pk, file(), "Mapping only")
    response = client.get(reverse("ingestion:history", args=[ws.pk]))
    html = response.content.decode()
    assert_page(html)
    rows = re.findall(r'<li class="bz-history-item">(.*?)</li>', html, re.S)
    by_name = {re.search(r'">([^<]+)</a>', row).group(1): row for row in rows}
    replaced = by_name["Replaced dataset"]
    assert "Latest: version 2" in replaced and "Confirm mapping" in replaced
    assert "Earlier ready version available" in replaced
    ready_row = by_name["Ready only"]
    assert "Latest: version 1" in ready_row and ">Ready</span>" in ready_row
    assert "Earlier ready version available" not in ready_row
    mapping_row = by_name["Mapping only"]
    assert "Confirm mapping" in mapping_row
    assert "Earlier ready version available" not in mapping_row
    assert only_ready.state == State.READY


def test_s21_rendered_pages_keep_query_counts_bounded(owner, client):  # service
    """The templates read prefetched values only, so more datasets add no queries per row."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    user, ws = owner
    routes = [
        reverse("workspaces:detail", args=[ws.pk]),
        reverse("ingestion:history", args=[ws.pk]),
    ]

    def counts():
        result = []
        for route in routes:
            with CaptureQueriesContext(connection) as captured:
                assert client.get(route).status_code == 200
            result.append(len(captured))
        return result

    ready(user, ws, "First ready")
    intake.upload(user, ws.pk, file(), "First mapping")
    before = counts()
    ready(user, ws, "Second ready")
    intake.upload(user, ws.pk, file(), "Second mapping")
    ready(user, ws, "Third ready")
    assert counts() == before
