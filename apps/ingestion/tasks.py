import logging

from billiard.exceptions import SoftTimeLimitExceeded
from celery import shared_task
from django.contrib.auth import get_user_model
from django.db import OperationalError, transaction
from django.utils import timezone

from apps.workspaces.access import owned_workspaces

from .models import DatasetVersion, Shipment
from .parsing import IntakeError, parse
from .source_storage import read_source
from .validation import validate

logger = logging.getLogger(__name__)
State = DatasetVersion.State


def _eligible(actor, workspace_id):
    return actor is not None and owned_workspaces(actor).filter(pk=workspace_id).exists()


def _finish_failed(version, code):
    version.state = State.FAILED
    version.failure_code = code
    version.save(update_fields=["state", "failure_code"])


@shared_task(bind=True, acks_late=True, soft_time_limit=90, time_limit=110, max_retries=2)
def validate_version(self, workspace_id, version_id, actor_id, job_id):
    try:
        return _validate(workspace_id, version_id, actor_id, job_id)
    except OperationalError as exc:
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=3 * (1 + self.request.retries)) from exc
    except SoftTimeLimitExceeded:
        pass
    except Exception:
        logger.error("Unexpected dataset validation failure")
    DatasetVersion.objects.filter(
        pk=version_id,
        dataset__workspace_id=workspace_id,
        dataset__workspace__owner_id=actor_id,
        job_id=job_id,
        state=State.PENDING,
    ).update(state=State.FAILED, failure_code="processing_failed")
    return "failed"


@transaction.atomic
def _validate(workspace_id, version_id, actor_id, job_id):
    version = (
        DatasetVersion.objects.select_for_update(of=("self",))
        .select_related("source", "dataset")
        .filter(
            pk=version_id,
            dataset__workspace_id=workspace_id,
            dataset__workspace__owner_id=actor_id,
            state=State.PENDING,
            job_id=job_id,
        )
        .first()
    )
    if version is None:
        return "stale"
    actor = get_user_model().objects.filter(pk=actor_id).first()
    if not _eligible(actor, workspace_id):
        _finish_failed(version, "authorization_changed")
        return "denied"
    try:
        source = version.source
        parsed = parse(read_source(source), source.format, version.mapping["worksheet"])
    except IntakeError as exc:
        _finish_failed(version, exc.code)
        return "failed"
    if parsed.headers != version.mapping["headers"]:
        _finish_failed(version, "source_unavailable")
        return "failed"
    rows, summary, capabilities = validate(parsed, version.mapping)
    if not _eligible(actor, workspace_id):
        _finish_failed(version, "authorization_changed")
        return "denied"
    Shipment.objects.bulk_create(
        (Shipment(version=version, **data) for data in rows),
        batch_size=200,
    )
    version.raw_count = len(parsed.rows)
    version.accepted_count = len(rows)
    version.excluded_count = version.raw_count - version.accepted_count
    version.validation = summary
    version.capabilities = capabilities
    version.validated_at = timezone.now()
    version.state = State.REVIEW
    version.save()
    return "review"
