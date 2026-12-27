from datetime import timedelta
from functools import partial
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F
from django.http import Http404
from django.utils import timezone
from kombu.exceptions import OperationalError as BrokerError

from apps.ingestion.models import DatasetVersion
from apps.ingestion.schema import SCHEMA_VERSION
from apps.ingestion.services import ready_shipments, version_for
from apps.workspaces.access import owned_workspaces

from .engine import analyze
from .evidence import identity
from .models import AnalyticalRun
from .registry import ENGINE, PARAMETERS, SCHEMA, VERSION

State = AnalyticalRun.State
LEASE = timedelta(minutes=5)


def analysis_available(version):
    return (
        version.state == DatasetVersion.State.READY
        and version.schema_version == SCHEMA_VERSION
        and version.source.dataset_id == version.dataset_id
        and version.accepted_count <= PARAMETERS["row_limit"]
        and bool(version.mapping.get("options", {}).get("shipper_confirmed"))
    )


def snapshot(version):
    if not analysis_available(version):
        raise Http404
    context = dict(
        workspace=version.dataset.workspace_id,
        dataset=version.dataset_id,
        version=version.pk,
        number=version.number,
        sha256=version.source.sha256,
        schema=version.schema_version,
        mapping_hash=identity(version.mapping),
        options={k: v for k, v in version.mapping["options"].items() if k != "source_label"},
        raw=version.raw_count,
        accepted=version.accepted_count,
        excluded=version.excluded_count,
        engine=ENGINE,
        definitions=VERSION,
        evidence_schema=SCHEMA,
        parameters=PARAMETERS,
    )
    return {**context, "signature": identity(context)}


def history(user, workspace_id):
    return (
        AnalyticalRun.objects.filter(
            workspace__in=owned_workspaces(user).filter(pk=workspace_id),
            actor=user,
            version__dataset__workspace_id=workspace_id,
            version__state=DatasetVersion.State.READY,
            version__source__dataset_id=F("version__dataset_id"),
        )
        .defer("evidence")
        .order_by("-pk")
    )


def _attempt(workspace_id, run_id, actor_id, attempt):
    return AnalyticalRun.objects.filter(
        pk=run_id,
        workspace_id=workspace_id,
        actor_id=actor_id,
        attempt=attempt,
        version__dataset__workspace_id=workspace_id,
        workspace__owner_id=actor_id,
    )


def fail(args, code, states=(State.QUEUED, State.RUNNING)):
    _attempt(*args).filter(state__in=states).update(
        state=State.FAILED, finished_at=timezone.now(), failure_code=code
    )


def publish(args):
    from .tasks import analyze_version

    try:
        analyze_version.apply_async(args=args, retry=False)
    except (BrokerError, OSError, TimeoutError):
        fail(args, "queue_unavailable", (State.QUEUED,))


def retry_available(run):
    if run.state == State.FAILED:
        return True
    return (
        run.state in (State.QUEUED, State.RUNNING)
        and (run.started_at or run.queued_at) <= timezone.now() - LEASE
    )


@transaction.atomic
def start(user, workspace_id, dataset_id, number):
    version = version_for(user, workspace_id, dataset_id, number, lock=True)
    context = snapshot(version)
    run, created = (
        AnalyticalRun.objects.select_for_update()
        .defer("evidence")
        .get_or_create(
            workspace_id=workspace_id,
            actor=user,
            version=version,
            signature=context["signature"],
            defaults={"context": context},
        )
    )
    if not created:
        if not retry_available(run):
            return run
        run.attempt = uuid4()
        run.state = State.QUEUED
        run.started_at = run.finished_at = None
        run.failure_code = ""
        run.queued_at = timezone.now()
        run.save(
            update_fields=[
                "attempt",
                "state",
                "started_at",
                "finished_at",
                "failure_code",
                "queued_at",
            ]
        )
    args = (workspace_id, run.pk, user.pk, str(run.attempt))
    transaction.on_commit(partial(publish, args))
    return run


def authority(run, lock=False):
    actor = get_user_model().objects.get(pk=run.actor_id)
    scope = owned_workspaces(actor)
    if lock:
        scope = scope.select_for_update()
    if not scope.filter(pk=run.workspace_id).first():
        raise Http404
    version = version_for(actor, run.workspace_id, run.version.dataset_id, run.version.number)
    if (
        version.pk != run.version_id
        or run.context != snapshot(version)
        or run.signature != run.context["signature"]
    ):
        raise Http404
    return actor


def execute(args):
    pending = _attempt(*args).select_related("version").defer("evidence")
    with transaction.atomic():
        run = pending.select_for_update(of=("self",)).filter(state=State.QUEUED).first()
        if run is None:
            return "stale"
        actor = authority(run)
        run.state = State.RUNNING
        run.started_at = timezone.now()
        run.save(update_fields=["state", "started_at"])
    shipments = ready_shipments(actor, run.workspace_id, run.version.dataset_id, run.version.number)
    fields = [
        f.name
        for f in shipments.model._meta.fields
        if f.name
        not in {
            "id",
            "version",
            "source_labels",
            "shipment_id",
            "customer_reference",
            "invoice_date",
            "payment_date",
            "carrier_fuel_expense",
        }
    ]
    records = shipments.filter(version_id=run.version_id).order_by("source_row").values(*fields)
    evidence = analyze(records[: run.context["accepted"] + 1].iterator(chunk_size=500), run.context)
    with transaction.atomic():
        current = pending.select_for_update(of=("self",)).filter(state=State.RUNNING).first()
        if current is None:
            return "stale"
        authority(current, lock=True)
        current.state = State.COMPLETE
        current.finished_at = timezone.now()
        current.evidence = evidence
        current.save(update_fields=["state", "finished_at", "evidence"])
    return "complete"
