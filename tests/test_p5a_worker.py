import os
from time import monotonic, sleep
from unittest.mock import Mock
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from celery import Celery
from celery.contrib.testing.worker import start_worker

from apps.ingestion import services
from apps.ingestion.models import DatasetVersion
from apps.ingestion.tasks import validate_version
from config import celery_app

from .test_p5a_workflow import confirm_options, customer, file


@pytest.mark.django_db(transaction=True)
def test_ingestion_worker_via_real_redis(settings, tmp_path, monkeypatch):
    settings.MEDIA_ROOT = tmp_path / "real-worker-storage"
    broker = (
        os.getenv("CELERY_BROKER_URL") or f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
    )
    location = urlsplit(broker)
    assert location.scheme == "redis" and location.hostname == "127.0.0.1"
    queue = "p5a-verify-" + uuid4().hex
    # Earlier eager tests may have initialized the project's producer pool.
    # Give the worker and its on-commit publisher a fresh app and Redis pool.
    worker_app = Celery("p5a-test-worker", broker=broker, set_as_current=False)
    worker_app.conf.update(
        task_default_queue=queue,
        task_always_eager=False,
        accept_content=["json"],
        task_serializer="json",
        task_ignore_result=True,
        worker_hijack_root_logger=False,
    )
    try:
        user, workspace = customer("p5a-worker")
        version = services.upload(user, workspace.pk, file(), "Broker-delivered synthetic source")
        with start_worker(
            worker_app, pool="solo", perform_ping_check=False, loglevel="WARNING", queues=[queue]
        ):
            assert validate_version.app is worker_app
            assert not worker_app.conf.task_always_eager
            assert worker_app.connection_for_read().transport.driver_type == "redis"
            assert worker_app.connection_for_write().transport.driver_type == "redis"
            original_revision = version.inspection["revision"]
            publisher = Mock(wraps=services._publish)
            monkeypatch.setattr(services, "_publish", publisher)
            accepted = services.submit_mapping(
                user,
                workspace.pk,
                version.dataset_id,
                version.number,
                **confirm_options(version),
                revision=version.inspection["revision"],
            )
            with pytest.raises(services.TransitionError, match="preview changed"):
                services.submit_mapping(
                    user,
                    workspace.pk,
                    version.dataset_id,
                    version.number,
                    **confirm_options(version),
                    revision=original_revision,
                )
            publisher.assert_called_once_with(
                workspace.pk, version.pk, user.pk, str(accepted.job_id)
            )
            deadline = monotonic() + 15
            while monotonic() < deadline:
                version.refresh_from_db()
                if version.state != DatasetVersion.State.PENDING:
                    break
                sleep(0.1)
            assert version.state == DatasetVersion.State.REVIEW, version.failure_code
            assert version.job_id == accepted.job_id
            assert version.shipments.count() == version.accepted_count == 2
    finally:
        celery_app.set_current()
        celery_app.set_default()
        worker_app.close()
