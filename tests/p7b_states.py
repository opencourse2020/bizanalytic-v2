"""Synthetic P7B dashboard states, shared by tests/test_p7b_dashboard.py and tests/p7b_urls.py.

Every value is invented for presentation testing. Shapes follow the approved `dashboard` and
`app_features` context in docs/contracts/WORKSPACE_DASHBOARD_CONTRACT.md: independent attention,
pending and ready version cards, `current` as the compatibility field (first of attention, ready,
pending), report summaries with their own dataset_id and version_id, and counts as
already-formatted labels. These are fixture-only presentation states, not functional evidence;
the database-backed scenarios are in tests/test_p7b_final.py. Nothing here is customer data.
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


def card(state, *, number=2, dataset_pk=11, name="Q3 shipments (synthetic)", **extra):
    base = {
        "version": version(state, number=number, dataset_pk=dataset_pk, name=name),
        "counts": COUNTS if state in ("review", "ready") else {},
    }
    return base | extra


def slots(*, attention=None, ready=None, pending=None, **rest):
    """A dashboard as the adapter returns it: current is the first of attention, ready, pending."""
    return {
        "attention": attention,
        "ready": ready,
        "pending": pending,
        "current": attention or ready or pending,
        **rest,
    }


def summary(pk, kind, title, *, dataset_pk=11, version_pk=902, number=2):
    item = report(pk, kind, title)
    item.dataset_id, item.version_id = dataset_pk, version_pk
    item.document = {**item.document, "dataset_version": number}
    return item


READY = card(
    "ready",
    period_label="2026-07-01 to 2026-09-30",
    capabilities=CAPABILITIES,
    analysis_available=True,
)
OLDER_READY = card(
    "ready",
    number=1,
    dataset_pk=10,
    name="October LTL (synthetic)",
    period_label="2026-10-01 to 2026-10-31",
    capabilities=CAPABILITIES,
    analysis_available=True,
)


STATES = {
    # The backend confirmed there is no dataset.
    "new": {"dashboard": slots(datasets_total=0, recent_datasets=[], reports=[])},
    # Fallback: no dashboard context at all (a view that supplies only `workspace`).
    "neutral": {},
    # Datasets exist but none has a version yet.
    "shells": {"dashboard": slots(datasets_total=1, recent_datasets=RECENT[:1], reports=[])},
    # Attention: one per actionable P5A state.
    "select-sheet": {"dashboard": slots(datasets_total=1, attention=card("select_sheet"))},
    "mapping": {"dashboard": slots(datasets_total=1, attention=card("mapping"))},
    "pending-stale": {
        "dashboard": slots(datasets_total=1, attention=card("pending", retry_available=True))
    },
    "review-exclusions": {
        "dashboard": slots(
            datasets_total=2,
            attention=card("review", has_exclusions=True),
            recent_datasets=RECENT,
        )
    },
    "review-blocked": {
        "dashboard": slots(datasets_total=1, attention=card("review", blocked=True))
    },
    "review-clean": {"dashboard": slots(datasets_total=1, attention=card("review"))},
    "failed": {
        "dashboard": slots(
            datasets_total=1,
            attention=card(
                "failed",
                retry_available=True,
                failure="Processing could not be queued. Try again in a moment.",
            ),
        )
    },
    "failed-no-retry": {
        "dashboard": slots(datasets_total=1, attention=card("failed", retry_available=False))
    },
    # Waiting: background validation, no customer task.
    "pending": {"dashboard": slots(datasets_total=1, pending=card("pending"))},
    # Ready, without and with an available analysis route.
    "ready": {
        "dashboard": slots(
            datasets_total=2, ready={**READY, "analysis_available": False}, recent_datasets=RECENT
        )
    },
    # An older ready version and a newer upload that needs attention, at the same time.
    "mixed": {
        "app_features": ALL_FEATURES,
        "dashboard": slots(
            datasets_total=2,
            attention=card("mapping", number=1),
            ready=OLDER_READY,
            recent_datasets=RECENT,
            reports=[],
        ),
    },
    # An older ready version while a newer upload is validated in the background.
    "ready-pending": {
        "dashboard": slots(
            datasets_total=2, pending=card("pending", number=3), ready=READY, recent_datasets=RECENT
        )
    },
    # Ready with saved reports; the latest report belongs to an older dataset version.
    "reports": {
        "app_features": ALL_FEATURES,
        "dashboard": slots(
            datasets_total=2,
            attention=card("mapping", number=3),
            ready=READY,
            recent_datasets=RECENT,
            reports=[
                summary(31, "advanced", "Freight report · October LTL (synthetic)", dataset_pk=10),
                summary(30, "diagnostic", "Freight diagnostic · Q3 shipments (synthetic)"),
            ],
            latest_report=None,
        ),
    },
    # A temporarily unavailable report history and its fixed notice.
    "unavailable": {
        "app_features": ALL_FEATURES,
        "dashboard": slots(
            datasets_total=1,
            ready=card("ready", analysis_available=True),
            reports=[],
            reports_unavailable=True,
            notice={
                "level": "warning",
                "title": "Report history unavailable",
                "detail": "Try again later.",
            },
        ),
    },
    # Compatibility: a context that supplies only `current`.
    "legacy-current": {"dashboard": {"datasets_total": 1, "current": card("mapping")}},
}
STATES["reports"]["dashboard"]["latest_report"] = STATES["reports"]["dashboard"]["reports"][0]


def context(state):
    return {"workspace": WORKSPACE, "user": USER, **STATES[state]}
