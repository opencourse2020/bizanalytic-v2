import logging

from django.db import OperationalError, transaction
from django.db.models import Case, Exists, F, IntegerField, OuterRef, Prefetch, Q, Value, When
from django.http import Http404
from django.utils import timezone

from apps.analytics.services import analysis_available
from apps.commerce.services import enabled as commercial_sandbox
from apps.ingestion.models import Dataset, DatasetVersion
from apps.ingestion.parsing import ERRORS
from apps.ingestion.services import PENDING_RETRY_DELAY, retry_available
from apps.reports import services as reports
from apps.reports.numbers import amount
from apps.reports.policy import DIAGNOSTIC, KINDS, require_access

from .access import owned_workspaces, private_tools_available

logger = logging.getLogger(__name__)
State = DatasetVersion.State
LIMIT = 5


def features(workspace):
    available = workspace is not None and private_tools_available()
    report_access = False
    if available:
        try:
            require_access(DIAGNOSTIC)
        except Http404:
            pass
        else:
            report_access = True
    raw_tools = available and not commercial_sandbox()
    return {"analytics": raw_tools, "reports": report_access, "opportunities": raw_tools}


def navigation(request):
    namespace = request.resolver_match.namespace if request.resolver_match else ""
    if namespace not in {
        "accounts",
        "workspaces",
        "ingestion",
        "analytics",
        "opportunities",
        "optimization",
        "reports",
        "interpretation",
    }:
        return {"app_features": features(None)}
    workspace = getattr(request, "dashboard_workspace", None)
    if workspace is None:
        workspace = owned_workspaces(request.user).first()
    context = {"app_features": features(workspace)}
    if namespace == "accounts":
        context["workspace"] = workspace
    return context


def dataset_list(workspace, *, require_versions=False):
    valid_versions = DatasetVersion.objects.filter(source__dataset_id=F("dataset_id"))
    visible = valid_versions.filter(dataset_id=OuterRef("pk"))
    newest = valid_versions.only("id", "dataset_id", "number", "state").order_by("-number", "-pk")[
        :1
    ]
    datasets = Dataset.objects.filter(workspace=workspace)
    if require_versions:
        datasets = datasets.filter(Exists(visible))
    return (
        datasets.annotate(has_ready_version=Exists(visible.filter(state=State.READY)))
        .prefetch_related(Prefetch("versions", queryset=newest, to_attr="recent_versions"))
        .order_by("-created_at", "-pk")
    )


def version_card(version, flags):
    if version is None:
        return None
    confirmed = version.mapping.get("options", {})
    start, end = confirmed.get("period_start"), confirmed.get("period_end")
    reviewed = version.state in (State.READY, State.REVIEW) and version.validated_at is not None
    counts = (
        {
            key: amount(getattr(version, key + "_count"), "count")
            for key in ("raw", "accepted", "excluded")
        }
        if reviewed
        else {}
    )
    caps = (
        [
            {
                "label": key.replace("_", " ").capitalize(),
                "status": item["status"],
                "note": " ".join(
                    dict.fromkeys(
                        filter(None, [item.get("reason", ""), *item.get("limitations", [])])
                    )
                ),
            }
            for key, item in sorted(version.capabilities.items())
        ]
        if reviewed
        else []
    )
    return dict(
        version=version,
        blocked=version.state == State.REVIEW and bool(version.blocking),
        has_exclusions=reviewed and version.excluded_count > 0,
        retry_available=retry_available(version),
        failure=ERRORS.get(version.failure_code, ""),
        counts=counts,
        period_label=f"{start} to {end}"
        if start and end and confirmed.get("shipper_confirmed")
        else None,
        capabilities=caps,
        analysis_available=flags["analytics"] and analysis_available(version),
    )


def report_list(user, workspace):
    rows = (
        reports.history(user, workspace.pk)
        .order_by("-created_at", "-pk")
        .values(
            "pk",
            "kind",
            "created_at",
            "analysis__version_id",
            "analysis__version__number",
            "analysis__version__dataset_id",
            "document__title",
            "document__subtitle",
            "document__scope",
        )[:LIMIT]
    )
    return [
        dict(
            pk=row["pk"],
            kind=row["kind"],
            get_kind_display=dict(KINDS)[row["kind"]],
            created_at=row["created_at"],
            dataset_id=row["analysis__version__dataset_id"],
            version_id=row["analysis__version_id"],
            document=dict(
                title=row["document__title"],
                subtitle=row["document__subtitle"],
                scope=row["document__scope"],
                dataset_version=row["analysis__version__number"],
            ),
        )
        for row in rows
    ]


def dashboard(user, workspace):
    flags = features(workspace)
    datasets = dataset_list(workspace)
    versions = (
        DatasetVersion.objects.filter(
            dataset__workspace=workspace, source__dataset_id=F("dataset_id")
        )
        .select_related("dataset", "source")
        .only(
            "dataset__name",
            "source__dataset_id",
            "number",
            "state",
            "mapping",
            "schema_version",
            "queued_at",
            "ready_at",
            "validated_at",
            "failure_code",
            "accepted_count",
            "raw_count",
            "excluded_count",
            "capabilities",
        )
        .annotate(blocking=F("validation__blocked"))
    )
    actionable_pending = Q(
        state=State.PENDING, queued_at__lte=timezone.now() - PENDING_RETRY_DELAY
    ) & ~Q(mapping={})
    unfinished = (
        versions.exclude(state=State.READY)
        .annotate(
            waiting=Case(
                When(Q(state=State.PENDING) & ~actionable_pending, then=Value(1)),
                default=Value(0),
                output_field=IntegerField(),
            )
        )
        .order_by("waiting", "-created_at", "-pk")
        .first()
    )
    attention = version_card(unfinished, flags) if unfinished and not unfinished.waiting else None
    pending = version_card(unfinished, flags) if unfinished and unfinished.waiting else None
    ready = version_card(
        versions.filter(state=State.READY).order_by("-ready_at", "-pk").first(), flags
    )
    saved = []
    unavailable = False
    if flags["reports"]:
        try:
            with transaction.atomic():
                saved = report_list(user, workspace)
        except OperationalError:
            logger.warning("Report history temporarily unavailable")
            unavailable = True
    notice = (
        {"level": "warning", "title": "Report history unavailable", "detail": "Try again later."}
        if unavailable
        else None
    )
    return dict(
        datasets_total=datasets.count(),
        recent_datasets=list(datasets[:LIMIT]),
        current=attention or ready or pending,
        attention=attention,
        ready=ready,
        pending=pending,
        reports=saved,
        reports_unavailable=unavailable,
        latest_report=saved[0] if saved else None,
        notice=notice,
    )
