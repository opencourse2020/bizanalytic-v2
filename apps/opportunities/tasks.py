from uuid import UUID

from celery import shared_task
from django.http import Http404

from .lifecycle import fail
from .registry import UnsupportedSize
from .services import execute


@shared_task(acks_late=True, soft_time_limit=60, time_limit=75, ignore_result=True)
def generate_opportunities(ws, pk, actor, token):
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
    except UnsupportedSize:
        reason = "unsupported_size"
    except Exception:
        reason = "processing_failure"
    fail(args, reason)
    return "failed"
