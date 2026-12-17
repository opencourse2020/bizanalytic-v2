import logging
from datetime import timedelta
from functools import partial
from hashlib import sha256
from pathlib import PurePosixPath
from uuid import uuid4

from django.db import transaction
from django.db.models import Max, Q
from django.http import Http404
from django.utils import timezone
from kombu.exceptions import OperationalError as BrokerError

from apps.workspaces.access import owned_workspaces, require_owned_object, require_workspace

from .mapping import suggestions, validate_snapshot
from .models import Dataset, DatasetVersion, Shipment, SourceFile
from .parsing import CONTROL, FORMATS, IntakeError, parse, read_bounded
from .source_storage import read_source, remove_reserved_file, write_source

logger = logging.getLogger(__name__)
State = DatasetVersion.State
PENDING_RETRY_DELAY = timedelta(minutes=2)


class TransitionError(ValueError):
    pass


def dataset_for(user, workspace_id, dataset_id):
    return require_owned_object(
        user, Dataset.objects.all(), workspace_id=workspace_id, object_id=dataset_id
    )


def version_for(user, workspace_id, dataset_id, number, *, lock=False):
    dataset = dataset_for(user, workspace_id, dataset_id)
    versions = DatasetVersion.objects.filter(
        dataset=dataset, source__dataset=dataset, number=number
    ).select_related("source", "dataset")
    if lock:
        versions = versions.select_for_update(of=("self",))
    version = versions.first()
    if version is None:
        raise Http404
    return version


def _dataset_currency(dataset):
    return (
        dataset.versions.filter(state=State.READY)
        .order_by("number")
        .values_list("mapping__options__currency", flat=True)
        .first()
    )


def _next_number(dataset):
    return (dataset.versions.aggregate(last=Max("number"))["last"] or 0) + 1


def _inspection(parsed):
    inspection = parsed.metadata()
    inspection["revision"] = uuid4().hex
    if parsed.headers:
        inspection["suggestions"] = suggestions(parsed.headers)
    return inspection


def upload(user, workspace_id, upload_file, name, dataset_id=None):
    workspace = require_workspace(user, workspace_id)
    if dataset_id is not None:
        dataset_for(user, workspace_id, dataset_id)
    filename = CONTROL.sub("", PurePosixPath(upload_file.name.replace("\\", "/")).name)
    ext = PurePosixPath(filename).suffix.lower()
    if ext not in FORMATS:
        raise IntakeError("unsupported_format")
    format_name = FORMATS[ext]
    data = read_bounded(upload_file)
    parsed = parse(data, format_name)
    digest = sha256(data).hexdigest()
    # Keep a durable reservation so a crash during private storage is recoverable.
    with transaction.atomic(durable=True):
        dataset = (
            dataset_for(user, workspace_id, dataset_id)
            if dataset_id is not None
            else Dataset.objects.create(workspace=workspace, name=name)
        )
        source = SourceFile.objects.create(
            dataset=dataset,
            storage_id=uuid4(),
            filename=filename[:120],
            format=format_name,
            bytes_count=len(data),
            sha256=digest,
        )
    wrote_file = False
    try:
        with transaction.atomic(durable=True):
            require_workspace(user, workspace_id)
            source = (
                SourceFile.objects.select_for_update(of=("self",))
                .select_related("dataset")
                .get(pk=source.pk)
            )
            dataset = Dataset.objects.select_for_update().get(
                pk=source.dataset_id, workspace_id=workspace_id
            )
            duplicate = SourceFile.objects.filter(
                dataset__workspace=workspace,
                sha256=digest,
                versions__isnull=False,
            ).exists()
            write_source(source, data)
            wrote_file = True
            inspection = _inspection(parsed)
            inspection["matching_fingerprint"] = duplicate
            return DatasetVersion.objects.create(
                dataset=dataset,
                source=source,
                number=_next_number(dataset),
                state=State.MAPPING if parsed.headers else State.SELECT_SHEET,
                inspection=inspection,
            )
    except OSError:
        if wrote_file:
            _discard_reservation(source.pk)
        raise IntakeError("source_unavailable") from None
    except Exception:
        if wrote_file:
            _discard_reservation(source.pk)
        raise


def _discard_reservation(source_id):
    try:
        with transaction.atomic():
            source = (
                SourceFile.objects.select_for_update(of=("self",))
                .select_related("dataset")
                .get(pk=source_id)
            )
            if not source.versions.exists():
                remove_reserved_file(source, apply=True)
    except (OSError, RuntimeError, SourceFile.DoesNotExist):
        logger.warning("Private source reservation requires cleanup")


@transaction.atomic
def select_sheet(user, workspace_id, dataset_id, number, worksheet):
    version = version_for(user, workspace_id, dataset_id, number, lock=True)
    if version.state not in (State.SELECT_SHEET, State.MAPPING):
        raise TransitionError("Worksheet can be changed only before validation.")
    if version.source.format != "xlsx" or worksheet not in version.inspection["worksheets"]:
        raise IntakeError("worksheet_invalid")
    parsed = parse(read_source(version.source), "xlsx", worksheet)
    inspection = _inspection(parsed)
    inspection["matching_fingerprint"] = version.inspection["matching_fingerprint"]
    version.inspection = inspection
    version.mapping = {}
    version.state = State.MAPPING
    version.save(update_fields=["inspection", "mapping", "state"])
    return version


def _publish(workspace_id, version_id, user_id, job):
    from .tasks import validate_version

    try:
        validate_version.apply_async(
            args=(workspace_id, version_id, user_id, job),
            retry=False,
        )
    except (BrokerError, OSError, TimeoutError):
        DatasetVersion.objects.filter(pk=version_id, job_id=job, state=State.PENDING).update(
            state=State.FAILED, failure_code="queue_unavailable"
        )
        logger.warning("Dataset validation could not be queued")


def _queue(version, user_id):
    version.state = State.PENDING
    version.job_id = uuid4()
    version.queued_at = timezone.now()
    version.failure_code = ""
    version.validation = {}
    version.capabilities = {}
    version.raw_count = 0
    version.accepted_count = 0
    version.excluded_count = 0
    version.validated_at = None
    version.save()
    # The previous draft is hidden while validation is pending. Remove it in the same transaction.
    version.shipments.all().delete()
    transaction.on_commit(
        partial(_publish, version.dataset.workspace_id, version.pk, user_id, str(version.job_id)),
        robust=True,
    )


@transaction.atomic
def submit_mapping(user, workspace_id, dataset_id, number, columns, options, *, revision):
    version = version_for(user, workspace_id, dataset_id, number, lock=True)
    if revision != version.inspection["revision"]:
        raise TransitionError(
            "The source preview changed. Review the current mapping and reconfirm your choices."
        )
    if version.state not in (State.MAPPING, State.REVIEW, State.FAILED):
        raise TransitionError("This version does not accept mapping changes.")
    errors = validate_snapshot(columns, options, len(version.inspection["headers"]))
    if errors:
        raise TransitionError(" ".join(errors))
    current_currency = _dataset_currency(version.dataset)
    if current_currency and current_currency != options["currency"]:
        raise TransitionError("Use a separate dataset for a different currency.")
    version.inspection["revision"] = uuid4().hex
    version.mapping = {
        "columns": columns,
        "options": options,
        "headers": version.inspection["headers"],
        "worksheet": version.inspection["worksheet"],
        "confirmed_at": timezone.now().isoformat(),
    }
    _queue(version, user.pk)
    return version


def attention_condition():
    stale = Q(queued_at__lte=timezone.now() - PENDING_RETRY_DELAY) & ~Q(mapping={})
    return ~Q(state__in=(State.READY, State.PENDING)) | (Q(state=State.PENDING) & stale)


def retry_available(version):
    stale = (
        version.state == State.PENDING
        and version.queued_at
        and version.queued_at <= timezone.now() - PENDING_RETRY_DELAY
    )
    return bool(version.mapping and (version.state == State.FAILED or stale))


@transaction.atomic
def retry_validation(user, workspace_id, dataset_id, number):
    version = version_for(user, workspace_id, dataset_id, number, lock=True)
    if not retry_available(version):
        raise TransitionError("Validation retry is unavailable until the job fails or is stale.")
    _queue(version, user.pk)
    return version


@transaction.atomic
def finalize(user, workspace_id, dataset_id, number, *, accept_exclusions, review_token):
    version = version_for(user, workspace_id, dataset_id, number, lock=True)
    if version.state == State.READY:
        return version
    if review_token != version.job_id:
        raise TransitionError("Validation changed. Review the latest results before finalizing.")
    if (
        version.state != State.REVIEW
        or version.validation.get("blocked")
        or not version.accepted_count
    ):
        raise TransitionError("Complete validation and resolve blocking issues before finalizing.")
    if version.excluded_count and not accept_exclusions:
        raise TransitionError("Review and explicitly accept the row exclusions.")
    dataset = Dataset.objects.select_for_update().get(pk=version.dataset_id)
    current_currency = _dataset_currency(dataset)
    if current_currency and current_currency != version.mapping["options"]["currency"]:
        raise TransitionError("Use a separate dataset for a different currency.")
    version.validation = {
        **version.validation,
        "exclusions_confirmed": bool(version.excluded_count and accept_exclusions),
    }
    version.state = State.READY
    version.ready_at = timezone.now()
    version.save(update_fields=["state", "ready_at", "validation"])
    return version


@transaction.atomic
def reprocess(user, workspace_id, dataset_id, number):
    base = version_for(user, workspace_id, dataset_id, number)
    if base.state != State.READY:
        raise TransitionError("Reprocessing requires a finalized version.")
    dataset = Dataset.objects.select_for_update().get(pk=base.dataset_id)
    return DatasetVersion.objects.create(
        dataset=dataset,
        source=base.source,
        number=_next_number(dataset),
        state=State.MAPPING,
        inspection=base.inspection,
        mapping=base.mapping,
    )


def ready_shipments(user, workspace_id, dataset_id, number):
    # Keep workspace and version scope in the query consumed downstream.
    return Shipment.objects.filter(
        version__dataset_id=dataset_id,
        version__number=number,
        version__state=State.READY,
        version__dataset__workspace__in=owned_workspaces(user).filter(pk=workspace_id),
    )
