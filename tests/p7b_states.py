"""Synthetic P7B dashboard states, shared by tests/test_p7b_dashboard.py and tests/p7b_urls.py.

Every value is invented for presentation testing. Shapes follow the proposed `dashboard` and
`app_features` context in docs/design/P7B_BACKEND_HANDOFF.md (H1–H3); counts are already-formatted
labels, as the backend formatter would supply them. Nothing here is customer data or a real result.
"""

from datetime import UTC, datetime
from types import SimpleNamespace

WORKSPACE = SimpleNamespace(pk=7, name="Synthetic Freight Co.", status="active")
USER = SimpleNamespace(
    is_authenticated=True,
    is_anonymous=False,
    email="synthetic.customer@example.invalid",
    first_name="Sam",
    last_name="Rivera",
    verified_at=datetime(2026, 12, 1, tzinfo=UTC),
)
LABELS = {
    "select_sheet": "Select worksheet",
    "mapping": "Confirm mapping",
    "pending": "Validation pending",
    "review": "Review validation",
    "failed": "Processing failed",
    "ready": "Ready",
}


def dataset(pk, name, created="2026-12-02"):
    return SimpleNamespace(
        pk=pk, name=name, created_at=datetime.fromisoformat(created).replace(tzinfo=UTC)
    )


def version(state, *, number=2, dataset_pk=11, name="Q3 shipments (synthetic)"):
    return SimpleNamespace(
        state=state,
        get_state_display=LABELS[state],
        number=number,
        dataset_id=dataset_pk,
        dataset=dataset(dataset_pk, name),
        created_at=datetime(2026, 12, 3, 9, 30, tzinfo=UTC),
        ready_at=datetime(2026, 12, 3, 10, 5, tzinfo=UTC) if state == "ready" else None,
    )


def report(pk, kind, title):
    return SimpleNamespace(
        pk=pk,
        kind=kind,
        get_kind_display="Advanced freight report" if kind == "advanced" else "Freight diagnostic",
        created_at=datetime(2026, 12, 4, tzinfo=UTC),
        document={
            "title": title,
            "subtitle": "2026-07-01 to 2026-09-30 · USD",
            "scope": "1,284 accepted of 1,310 source records · 26 excluded",
            "dataset_version": 2,
        },
    )


RECENT = [dataset(11, "Q3 shipments (synthetic)"), dataset(10, "October LTL (synthetic)")]
COUNTS = {"raw": "1,310", "accepted": "1,284", "excluded": "26"}
CAPABILITIES = [
    {"label": "Freight expenditure", "status": "supported", "note": ""},
    {"label": "Carrier and lane comparison", "status": "supported", "note": ""},
    {
        "label": "Delivery timeliness",
        "status": "unsupported",
        "note": "No planned and actual delivery pairs were mapped.",
    },
    {
        "label": "Carrier optimization",
        "status": "structural_only",
        "note": "Also needs demand, alternatives, capacities and commitments.",
    },
]
ALL_FEATURES = {"reports": True, "opportunities": True, "analytics": True}


def current(state, **extra):
    base = {"version": version(state), "counts": COUNTS if state in ("review", "ready") else {}}
    return base | extra


STATES = {
    # State A: the backend confirmed there is no dataset.
    "new": {"dashboard": {"datasets_total": 0, "recent_datasets": [], "reports": []}},
    # Neutral: today's real route, with no dashboard context.
    "neutral": {},
    # State B: action required, one per P5A state.
    "select-sheet": {"dashboard": {"datasets_total": 1, "current": current("select_sheet")}},
    "mapping": {"dashboard": {"datasets_total": 1, "current": current("mapping")}},
    "pending": {"dashboard": {"datasets_total": 1, "current": current("pending")}},
    "review-exclusions": {
        "dashboard": {
            "datasets_total": 2,
            "current": current("review", has_exclusions=True),
            "recent_datasets": RECENT,
        }
    },
    "review-blocked": {
        "dashboard": {"datasets_total": 1, "current": current("review", blocked=True)}
    },
    "review-clean": {"dashboard": {"datasets_total": 1, "current": current("review")}},
    "failed": {
        "dashboard": {
            "datasets_total": 1,
            "current": current(
                "failed",
                retry_available=True,
                failure="Processing could not be queued. Try again in a moment.",
            ),
        }
    },
    # State C: ready, without and with an available analysis route.
    "ready": {
        "dashboard": {
            "datasets_total": 2,
            "current": current(
                "ready",
                period_label="2026-07-01 to 2026-09-30",
                capabilities=CAPABILITIES,
                analysis_available=False,
            ),
            "recent_datasets": RECENT,
        }
    },
    # State D: ready with saved reports, in an environment that exposes reports.
    "reports": {
        "app_features": ALL_FEATURES,
        "dashboard": {
            "datasets_total": 2,
            "current": current(
                "ready",
                period_label="2026-07-01 to 2026-09-30",
                capabilities=CAPABILITIES,
                analysis_available=True,
            ),
            "recent_datasets": RECENT,
            "reports": [
                report(31, "advanced", "Freight report · Q3 shipments (synthetic)"),
                report(30, "diagnostic", "Freight diagnostic · Q3 shipments (synthetic)"),
            ],
        },
    },
    # State E: a temporarily unavailable section and a non-sensitive notice.
    "unavailable": {
        "app_features": ALL_FEATURES,
        "dashboard": {
            "datasets_total": 1,
            "current": current("ready", analysis_available=True),
            "reports_unavailable": True,
            "notice": {
                "level": "warning",
                "title": "Some information is temporarily unavailable.",
                "detail": "Refresh in a few minutes.",
            },
        },
    },
}


def context(state):
    return {"workspace": WORKSPACE, "user": USER, **STATES[state]}
