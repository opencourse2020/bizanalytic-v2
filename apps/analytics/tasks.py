from uuid import UUID

from celery import shared_task
from django.http import Http404

from .services import execute, fail


@shared_task(acks_late=True, soft_time_limit=120, time_limit=150, ignore_result=True)
def analyze_version(workspace_id, run_id, actor_id, attempt):
    if any(type(key) is not int or not 0 < key < 2**63 for key in (workspace_id, run_id, actor_id)):
        return "stale"
    try:
        UUID(str(attempt))
    except ValueError:
        return "stale"
    args = (workspace_id, run_id, actor_id, attempt)
    try:
        return execute(args)
    except Http404:
        code = "authorization_changed"
    except Exception:
        # Never serialize row values or exception details into the broker or logs.
        code = "processing_failed"
    fail(args, code)
    return "failed"
