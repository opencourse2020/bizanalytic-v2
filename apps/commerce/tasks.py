from celery import shared_task

from .delivery import execute


@shared_task(ignore_result=True)
def deliver(pk, attempt):
    return execute(pk, attempt)
