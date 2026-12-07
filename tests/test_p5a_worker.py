import os
from time import monotonic, sleep
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from celery.contrib.testing.worker import start_worker

from apps.ingestion import services
from apps.ingestion.models import DatasetVersion
from apps.ingestion.tasks import validate_version
from config import celery_app

from .test_p5a_workflow import confirm_options, customer, file


@pytest.mark.django_db(transaction=True)
def test_ingestion_worker_via_real_redis(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "real-worker-storage"
    broker = (
        os.getenv("CELERY_BROKER_URL") or f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
    )
    location = urlsplit(broker)
    assert location.scheme == "redis" and location.hostname == "127.0.0.1"
    queue = "p5a-verify-" + uuid4().hex
    keys = ("broker_url", "task_always_eager", "task_default_queue")
    original = {key: celery_app.conf.get(key) for key in keys}
    celery_app.conf.update(broker_url=broker, task_always_eager=False, task_default_queue=queue)
    try:
        assert celery_app.conf.task_always_eager is False
        assert celery_app.connection_for_read().transport.driver_type == "redis"
        user, workspace = customer("p5a-worker")
        version = services.upload(user, workspace.pk, file(), "Broker-delivered synthetic source")
        with start_worker(
            celery_app, pool="solo", perform_ping_check=False, loglevel="WARNING", queues=[queue]
        ):
            services.submit_mapping(
                user,
                workspace.pk,
                version.dataset_id,
                version.number,
                **confirm_options(version),
                revision=version.inspection["revision"],
            )
            deadline = monotonic() + 15
            while monotonic() < deadline:
                version.refresh_from_db()
                if version.state != DatasetVersion.State.PENDING:
                    break
                sleep(0.1)
            assert version.state == DatasetVersion.State.REVIEW, version.failure_code
            assert version.shipments.count() == version.accepted_count == 2
            assert validate_version.name == "apps.ingestion.tasks.validate_version"
    finally:
        celery_app.conf.update(original)
