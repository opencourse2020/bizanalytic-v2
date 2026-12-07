"""Manual integration probe. Run with the local settings and the V2 Compose broker."""

from threading import Event

from celery.contrib.testing.worker import start_worker
from celery.signals import task_postrun
from django.conf import settings

from apps.core.tasks import smoke
from config import celery_app


def run():
    if settings.ENVIRONMENT != "local" or celery_app.conf.task_always_eager:
        raise RuntimeError("Use local settings and turn eager mode off")
    if not celery_app.conf.broker_url.startswith("redis://127.0.0.1:"):
        raise RuntimeError("Use a dedicated local Redis broker")
    done = Event()
    seen = []

    @task_postrun.connect(weak=False)
    def completed(task_id, retval, state, **kwargs):
        seen.append((task_id, retval, state))
        done.set()

    with start_worker(celery_app, pool="solo", perform_ping_check=False, loglevel="WARNING"):
        result = smoke.delay()
        if not done.wait(15) or (result.id, "ok", "SUCCESS") not in seen:
            raise RuntimeError("No successful worker acknowledgement")
        print("Redis worker postrun SUCCESS ok")
