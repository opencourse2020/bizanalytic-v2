from uuid import UUID

from celery import shared_task
from django.http import Http404

from .inputs import Invalid
from .services import execute, fail


@shared_task(acks_late=True, soft_time_limit=90, time_limit=110, ignore_result=True)
def allocate(ws, pk, actor, token):
    if any(type(i) is not int or not 0 < i < 2**63 for i in (ws, pk, actor)):
        return "stale"
    try:
        UUID(str(token))
    except ValueError:
        return "stale"
    args = (ws, pk, actor, token)
    try:
        return execute(args)
    except Http404:
        reason = "authorization_changed"
    except Invalid:
        reason = "invalid_inputs"
    except Exception:
        reason = "processing_failure"
    fail(args, reason)
    return "failed"
