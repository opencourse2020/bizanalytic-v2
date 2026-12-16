"""P7B dashboard and history components: fixture-rendered states (no database).

These render the production templates with the synthetic context in tests/p7b_states.py, shaped
like docs/contracts/WORKSPACE_DASHBOARD_CONTRACT.md. They prove presentation behaviour only; the
database-backed actual-route scenarios are in tests/test_p7b_final.py and tests/test_p7b_accounts.py.
"""

import re

import pytest
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import reverse

from . import p7b_states
from .p7b_states import STATES, WORKSPACE

BANNED = ["$118", "156K", "annualized", "annualised", "savings", "estimated potential", "lorem"]


def render(state, path="/workspace/"):
    request = RequestFactory().get(path)
    request.user = p7b_states.USER
    return render_to_string("p4_workspaces/home.html", p7b_states.context(state), request=request)


def ids(html):
    return re.findall(r'\sid="([^"]+)"', html)


@pytest.mark.parametrize("state", sorted(STATES))
def test_every_state_is_honest_and_well_formed(state):
    html = render(state)
    lower = html.lower()
    for word in BANNED:
        assert word not in lower, (state, word)
    found = ids(html)
    assert len(found) == len(set(found)), f"duplicate ids in {state}"
    assert '<main id="main-content"' in html
    assert html.count("<h1") == 1
    assert 'name="robots" content="noindex, nofollow"' in html
    # Sign-out is a POST form with CSRF, never a link.
    assert f'action="{reverse("accounts:logout")}"' in html
    assert f'href="{reverse("accounts:logout")}"' not in html
    assert "csrfmiddlewaretoken" in html


def test_neutral_state_claims_nothing_about_contents():
    html = render("neutral")
    assert "Upload freight data or continue where you left off" in html
    assert reverse("ingestion:upload", args=[WORKSPACE.pk]) in html
    assert reverse("ingestion:history", args=[WORKSPACE.pk]) in html
    assert "No datasets" not in html and "first freight dataset" not in html


def test_new_workspace_state_a():
    html = render("new")
    assert "Upload your first freight dataset" in html
    assert "How the free diagnostic works" in html
    assert "CSV" in html and "Excel (.xlsx)" in html
    assert reverse("public:sample_report") in html
    assert "Recent reports" not in html  # no app_features: reports stay hidden


@pytest.mark.parametrize(
    ("state", "heading", "action"),
    [
        ("select-sheet", "Choose the worksheet to import", "Select worksheet"),
        ("mapping", "Confirm your column mapping", "Confirm mapping"),
        ("pending-stale", "Validation is taking longer than expected", "Retry validation"),
        ("review-exclusions", "Review excluded rows, then finalize", "Review exclusions"),
        ("review-blocked", "Fix the blocking issues", "Review issues"),
        ("review-clean", "Finalize your dataset", "Finalize dataset"),
        ("failed", "Processing didn't finish", "Retry or remap"),
        ("failed-no-retry", "Processing didn't finish", "Open version"),
    ],
)
def test_action_required_states_b(state, heading, action):
    html = render(state)
    version = reverse("ingestion:version", args=[WORKSPACE.pk, 11, 2])
    assert heading in html
    assert f'href="{version}">{action}</a>' in html
    assert "Data readiness" not in html


def test_zero_count_is_shown_not_treated_as_unavailable():
    ctx = p7b_states.context("ready")
    ready = {
        **ctx["dashboard"]["ready"],
        "counts": {"raw": "1,284", "accepted": "1,284", "excluded": "0"},
    }
    ctx = {**ctx, "dashboard": {**ctx["dashboard"], "ready": ready, "current": ready}}
    request = RequestFactory().get("/workspace/")
    request.user = p7b_states.USER
    html = render_to_string("p4_workspaces/home.html", ctx, request=request)
    excluded = re.search(r"<dt>Excluded rows</dt><dd>(.*?)</dd>", html).group(1)
    assert excluded == "0"


def test_review_shows_backend_count_labels():
    html = render("review-exclusions")
    assert "1,310" in html and "1,284" in html and "26" in html
    assert "Recent datasets" in html


def test_ready_state_c_without_analysis_route():
    html = render("ready")
    assert "Your dataset is ready" in html
    assert "Analysis isn't available in this workspace yet" in html
    assert "/analytics/" not in html
    assert "2026-07-01 to 2026-09-30" in html
    assert "Fields present; more evidence needed" in html
    assert "Not supported by this data" in html
    assert "No planned and actual delivery pairs were mapped." in html


def test_reports_state_d_requires_feature_and_shows_saved_labels():
    html = render("reports")
    start = reverse("analytics:start", args=[WORKSPACE.pk, 11, 2])
    assert f'href="{start}">Analyse this version</a>' in html
    assert "Latest report" in html and "Earlier reports" in html
    assert reverse("reports:detail", args=[WORKSPACE.pk, 31]) in html
    # The latest report keeps its own dataset (10), not the dataset that needs attention (11).
    assert "Built from dataset version 2" in html
    assert f'href="{reverse("ingestion:dataset", args=[WORKSPACE.pk, 10])}">View source' in html
    assert "1,284 accepted of 1,310 source records · 26 excluded" in html
    assert "/pdf/" not in html  # no entitlement inferred from the history list
    assert reverse("reports:history", args=[WORKSPACE.pk]) in html
    assert reverse("opportunities:history", args=[WORKSPACE.pk]) in html


def test_unavailable_state_e():
    html = render("unavailable")
    assert "Report history unavailable" in html
    assert "Report history is temporarily unavailable." in html
    assert 'role="status"' in html
    assert "Not available" in html  # missing period and counts are not shown as zero


def test_navigation_hides_local_only_routes_without_capability():
    html = render("ready")
    assert reverse("ingestion:history", args=[WORKSPACE.pk]) in html
    assert reverse("reports:history", args=[WORKSPACE.pk]) not in html
    assert reverse("opportunities:history", args=[WORKSPACE.pk]) not in html
    assert reverse("analytics:history", args=[WORKSPACE.pk]) not in html
    assert reverse("accounts:settings") in html
    assert "Billing" not in html and "Purchase" not in html


def test_mixed_attention_and_older_ready_render_together():
    html = render("mixed")
    mapping = reverse("ingestion:version", args=[WORKSPACE.pk, 11, 1])
    ready = reverse("ingestion:version", args=[WORKSPACE.pk, 10, 1])
    start = reverse("analytics:start", args=[WORKSPACE.pk, 10, 1])
    assert "Confirm your column mapping" in html and f'href="{mapping}">Confirm mapping</a>' in html
    assert "Data readiness" in html and "October LTL (synthetic)" in html
    assert "2026-10-01 to 2026-10-31" in html
    assert f'href="{start}">Analyse this version</a>' in html
    assert f'href="{ready}">View ready version</a>' in html
    assert "stays available while other uploads are checked" in html
    assert reverse("analytics:history", args=[WORKSPACE.pk]) in html
    assert "No saved reports yet" in html


def test_pending_is_a_status_not_a_customer_task():
    html = render("pending")
    assert "In progress" in html and "Checking your shipments" in html
    assert "You don't need to do anything now" in html
    assert "Next step" not in html and "Retry" not in html and "%" not in html
    both = render("ready-pending")
    assert "Checking your shipments" in both and "Data readiness" in both
    assert reverse("analytics:start", args=[WORKSPACE.pk, 11, 2]) in both


def test_compatibility_and_shell_fallbacks():
    legacy = render("legacy-current")
    assert "Confirm your column mapping" in legacy and "Data readiness" not in legacy
    shells = render("shells")
    assert "Upload freight data or continue where you left off" in shells
    assert "first freight dataset" not in shells and "Data readiness" not in shells


def test_dataset_rows_show_latest_and_ready_independently():
    rows = [
        p7b_states.dataset(11, "Q3 shipments (synthetic)"),
        p7b_states.dataset(10, "October LTL (synthetic)"),
    ]
    rows[0].latest_version, rows[0].has_ready_version = (
        p7b_states.version("mapping", number=2),
        True,
    )
    rows[1].latest_version, rows[1].has_ready_version = p7b_states.version("ready", number=1), True
    html = render_to_string(
        "p5a_ingestion/history.html",
        {"workspace": WORKSPACE, "datasets": rows},
        request=history_request(),
    )
    assert "Latest: version 2" in html and "Confirm mapping" in html
    assert html.count("Earlier ready version available") == 1


def history_request():
    request = RequestFactory().get("/")
    request.user = p7b_states.USER
    return request


def test_history_components_empty_and_listed():
    request = history_request()
    empty = render_to_string(
        "p5a_ingestion/history.html", {"workspace": WORKSPACE, "datasets": []}, request=request
    )
    assert "No datasets yet" in empty
    assert reverse("ingestion:upload", args=[WORKSPACE.pk]) in empty
    listed = render_to_string(
        "p5a_ingestion/history.html",
        {"workspace": WORKSPACE, "datasets": p7b_states.RECENT},
        request=request,
    )
    assert reverse("ingestion:dataset", args=[WORKSPACE.pk, 11]) in listed
    assert "Q3 shipments (synthetic)" in listed


@pytest.mark.parametrize(
    "state", ["select_sheet", "mapping", "pending", "review", "failed", "ready"]
)
def test_version_history_uses_backend_state_labels(state):
    version = p7b_states.version(state)
    html = render_to_string(
        "p5a_ingestion/dataset.html",
        {"workspace": WORKSPACE, "dataset": version.dataset, "versions": [version]},
        request=history_request(),
    )
    assert p7b_states.LABELS[state] in html
    assert reverse("ingestion:version", args=[WORKSPACE.pk, 11, 2]) in html
    assert reverse("ingestion:replace", args=[WORKSPACE.pk, 11]) in html
