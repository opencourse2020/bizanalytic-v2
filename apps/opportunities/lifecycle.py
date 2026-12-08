from datetime import timedelta
from functools import partial
from uuid import uuid4

from django.db import transaction
from django.utils import timezone
from kombu.exceptions import OperationalError

from .models import Generation

State = Generation.State


def attempt_query(ws, pk, actor, token):
    return Generation.objects.filter(
        pk=pk,
        workspace_id=ws,
        actor_id=actor,
        attempt=token,
        analysis__actor_id=actor,
        analysis__workspace_id=ws,
    )


def fail(args, reason, states=(State.QUEUED, State.RUNNING)):
    attempt_query(*args).filter(state__in=states).update(
        state=State.FAILED, failure=reason, finished_at=timezone.now()
    )


def enqueue(args):
    from .tasks import generate_opportunities

    try:
        generate_opportunities.apply_async(args=args, retry=False)
    except (OperationalError, TimeoutError, OSError):
        fail(args, "queue_unavailable", (State.QUEUED,))


def queue(job, created):
    ws = job.workspace_id
    if not created:
        if job.state == State.COMPLETE or (
            job.state != State.FAILED
            and (job.started_at or job.queued_at) > timezone.now() - timedelta(minutes=5)
        ):
            return job
        job.attempt = uuid4()
        job.queued_at = timezone.now()
        job.started_at = job.finished_at = None
        job.failure = ""
        job.state = State.QUEUED
        job.save(
            update_fields=["attempt", "queued_at", "started_at", "finished_at", "failure", "state"]
        )
    transaction.on_commit(partial(enqueue, (ws, job.pk, job.actor_id, str(job.attempt))))
    return job
