from datetime import timedelta
from functools import partial
from uuid import uuid4

from django.db import transaction
from django.http import Http404
from django.utils import timezone
from kombu.exceptions import OperationalError

from . import provider, services
from .models import Delivery, DiagnosticUse, Purchase

LEASE = timedelta(minutes=5)


def dispatch(pk, attempt):
    from .tasks import deliver

    try:
        deliver.apply_async(args=[pk, attempt], retry=False)
    except (OperationalError, OSError, TimeoutError):
        Delivery.objects.filter(pk=pk, attempt=attempt, state="queued").update(
            state="failed", failure="queue_unavailable"
        )


def submit(user, ws, analysis, kind):
    services.scope(user, ws)
    run = services.source(user, ws, analysis)
    if kind == "advanced":
        if not Purchase.objects.filter(
            workspace_id=ws, analysis=run, version=run.version, paid_intent__isnull=False
        ).exists():
            raise Http404
    elif kind == "diagnostic":
        if not DiagnosticUse.objects.filter(workspace_id=ws, version=run.version).exists():
            available = services.remaining(user, ws)
            if not available:
                raise services.AllowanceUnavailable(
                    "allowance_unconfigured" if available is None else "allowance_exhausted"
                )
    else:
        raise Http404
    with transaction.atomic():
        job, created = Delivery.objects.select_for_update().get_or_create(analysis=run, kind=kind)
        if (
            created
            or job.state == "failed"
            or (job.state != "complete" and job.updated < timezone.now() - LEASE)
        ):
            job.attempt = uuid4()
            job.state = "queued"
            job.failure = ""
            job.save()
            transaction.on_commit(partial(dispatch, job.pk, str(job.attempt)))
    job.refresh_from_db()
    return job


def execute(pk, attempt):
    rows = Delivery.objects.filter(pk=pk, attempt=attempt)
    if not rows.filter(state="queued").update(state="running", updated=timezone.now()):
        return "stale"
    with transaction.atomic():
        job = rows.select_for_update().filter(state="running").first()
        if not job:
            return "stale"
        run = job.analysis
        try:
            generate = services.fulfill if job.kind == "advanced" else services.diagnostic
            report = generate(run.actor, run.workspace_id, run.pk)
        except (services.AllowanceUnavailable, provider.Unavailable, Http404) as exc:
            job.state = "failed"
            job.failure = "authority_unavailable" if isinstance(exc, Http404) else str(exc)
        else:
            job.state = "complete"
            job.report = report
        job.save()
        return job.state
