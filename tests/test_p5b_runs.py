import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from time import monotonic, sleep
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from celery import Celery
from celery.contrib.testing.worker import start_worker
from django.db import IntegrityError, connections, transaction
from django.http import Http404
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.analytics import services
from apps.analytics.models import AnalyticalRun
from apps.analytics.tasks import analyze_version
from apps.ingestion import services as intake
from apps.workspaces.models import Workspace
from config import celery_app

from .p5a_fixtures import FREIGHT
from .test_p5a_workflow import customer, file, submit

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def ready(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "p5b-private"
    user, ws = customer("analytics")
    version = intake.upload(user, ws.pk, file(FREIGHT), "Synthetic")
    submit(
        user,
        ws,
        version,
        charge_basis="inclusive",
        components_disjoint=True,
        distance_basis="actual",
        delivery_clock="duration",
    )
    version.refresh_from_db()
    intake.finalize(
        user,
        ws.pk,
        version.dataset_id,
        version.number,
        accept_exclusions=False,
        review_token=version.job_id,
    )
    return user, ws.pk, version.dataset_id, version.number


def queued(ready, monkeypatch):
    tasks = []
    monkeypatch.setattr(services, "publish", tasks.append)
    run = services.start(*ready)
    assert len(tasks) == 1
    return run, tasks


def test_lifecycle_and_access(ready, client, settings):
    user, ws, d, n = ready
    start = reverse("analytics:start", args=[ws, d, n])
    history = reverse("analytics:history", args=[ws])
    assert client.get(start).status_code == 302
    client.force_login(user)
    assert client.get(start).status_code == 200
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert csrf.post(start, {"confirm": "on"}).status_code == 403
    assert client.post(start, {}).status_code == 400
    response = client.post(start, {"confirm": "on"})
    run = AnalyticalRun.objects.get()
    assert response.url == reverse("analytics:detail", args=[ws, run.pk])
    assert (
        run.state == "complete"
        and run.evidence["scalars"]["gross_charges"]["value"] == "2500.100000"
    )
    assert run.evidence["context"] == run.context and run.context["schema"] == "shipment-v1"
    assert "SYN-F01" not in str(run.evidence)
    assert services.start(*ready).pk == run.pk
    assert client.get(history).context["runs"].paginator.count == 1
    page = client.get(response.url)
    assert b"2500.100000" in page.content and "no-store" in page["Cache-Control"]
    with pytest.raises(IntegrityError), transaction.atomic():
        AnalyticalRun.objects.filter(pk=run.pk).update(evidence={"changed": True})
    other, foreign = customer("other")
    client.force_login(other)
    for path in [
        response.url,
        start,
        history,
        reverse("analytics:detail", args=[foreign.pk, run.pk]),
        reverse("analytics:start", args=[foreign.pk, d, n]),
    ]:
        assert client.get(path).status_code == 404
    assert (
        client.get(reverse("analytics:history", args=[foreign.pk])).context["runs"].paginator.count
        == 0
    )
    client.force_login(user)
    settings.ENVIRONMENT = "production"
    assert client.get(response.url).status_code == 404


def test_draft_and_wrong_scope(ready):
    user, ws, d, n = ready
    draft = intake.reprocess(*ready)
    with pytest.raises(Http404):
        services.start(user, ws, d, draft.number)
    someone, other = customer("foreign")
    with pytest.raises(Http404):
        services.start(someone, ws, d, n)
    with pytest.raises(IntegrityError), transaction.atomic():
        AnalyticalRun.objects.create(
            actor=someone, workspace=other, version=draft, context={}, signature="fake"
        )
    assert not AnalyticalRun.objects.exists()


@pytest.mark.parametrize("closed", [True, False])
def test_revocation_and_tampered_job(ready, monkeypatch, closed):
    user, ws, _, _ = ready
    run, tasks = queued(ready, monkeypatch)
    args = tasks[0]
    for index in range(4):
        changed = list(args)
        changed[index] = str(uuid4()) if index == 3 else args[index] + 1
        assert analyze_version(*changed) == "stale"
    if closed:
        user.closure_requested_at = timezone.now()
        user.is_active = False
        user.save()
    else:
        Workspace.objects.filter(pk=ws).update(status=Workspace.Status.SUSPENDED)
    assert analyze_version(*args) == "failed"
    run.refresh_from_db()
    assert run.failure_code == "authorization_changed" and not run.evidence
    assert not services.history(user, ws).exists()


def test_recheck_before_publish(ready, monkeypatch):
    run, tasks = queued(ready, monkeypatch)
    calculate = services.analyze

    def revoke(*args):
        result = calculate(*args)
        Workspace.objects.filter(pk=ready[1]).update(status=Workspace.Status.SUSPENDED)
        return result

    monkeypatch.setattr(services, "analyze", revoke)
    assert analyze_version(*tasks[0]) == "failed"
    run.refresh_from_db()
    assert not run.evidence and run.failure_code == "authorization_changed"


def test_retry_and_stale_delivery(ready, monkeypatch):
    run, tasks = queued(ready, monkeypatch)
    assert services.start(*ready).pk == run.pk and len(tasks) == 1
    AnalyticalRun.objects.filter(pk=run.pk).update(queued_at=timezone.now() - timedelta(minutes=6))
    services.start(*ready)
    assert analyze_version(*tasks[0]) == "stale"
    with monkeypatch.context() as patch:

        def broken(*args):
            raise ValueError("private input")

        patch.setattr(services, "analyze", broken)
        assert analyze_version(*tasks[1]) == "failed"
    run.refresh_from_db()
    assert run.failure_code == "processing_failed" and not run.evidence
    services.start(*ready)
    assert analyze_version(*tasks[2]) == "complete"
    assert analyze_version(*tasks[2]) == "stale"
    assert AnalyticalRun.objects.count() == 1


def test_concurrent_finalization(ready, monkeypatch):
    run, tasks = queued(ready, monkeypatch)
    barrier = Barrier(2)

    def deliver(_):
        try:
            barrier.wait(timeout=5)
            return analyze_version(*tasks[0])
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(deliver, range(2))) == ["complete", "stale"]
    run.refresh_from_db()
    assert run.state == "complete" and run.evidence["scalars"]["shipment_count"]["value"] == 4


def test_real_analytics_worker(ready):
    broker = (
        os.getenv("CELERY_BROKER_URL") or f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
    )
    location = urlsplit(broker)
    assert location.scheme == "redis" and location.hostname == "127.0.0.1"
    queue = "p5b-verify-" + uuid4().hex
    app = Celery("p5b-worker", broker=broker, set_as_current=False)
    app.conf.update(
        task_default_queue=queue,
        task_always_eager=False,
        accept_content=["json"],
        task_serializer="json",
        task_ignore_result=True,
        worker_hijack_root_logger=False,
    )
    try:
        with start_worker(
            app, pool="solo", perform_ping_check=False, loglevel="WARNING", queues=[queue]
        ):
            assert analyze_version.app is app and not app.conf.task_always_eager
            assert app.connection_for_read().transport.driver_type == "redis"
            assert app.connection_for_write().transport.driver_type == "redis"
            run = services.start(*ready)
            deadline = monotonic() + 15
            while monotonic() < deadline:
                run.refresh_from_db()
                if run.state in ("complete", "failed"):
                    break
                sleep(0.1)
            assert run.state == "complete", run.failure_code
            assert run.evidence["scalars"]["on_time_rate"]["value"] == "0.5"
    finally:
        celery_app.set_current()
        celery_app.set_default()
        app.close()


def test_queue_failure_recoverable(ready, monkeypatch):
    with monkeypatch.context() as patch:

        def unavailable(**kwargs):
            raise OSError("private broker details")

        patch.setattr(analyze_version, "apply_async", unavailable)
        run = services.start(*ready)
    run.refresh_from_db()
    assert run.failure_code == "queue_unavailable"
    services.start(*ready)
    run.refresh_from_db()
    assert run.state == "complete" and not run.failure_code


def test_invalid_task_shape_and_changed_method(ready, monkeypatch):
    run, tasks = queued(ready, monkeypatch)
    assert analyze_version(*tasks[0][:3], "invalid") == "stale"
    assert analyze_version(True, *tasks[0][1:]) == "stale"
    assert analyze_version(*tasks[0]) == "complete"
    monkeypatch.setattr(services, "ENGINE", "synthetic-next")
    second = services.start(*ready)
    assert second.pk != run.pk and second.signature != run.signature
    run.refresh_from_db()
    assert run.evidence["context"]["engine"] == "freight-1"
