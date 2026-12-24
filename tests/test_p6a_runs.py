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

from apps.interpretation import lifecycle, services
from apps.interpretation.models import Interpretation
from apps.interpretation.tasks import interpret_run
from apps.opportunities import services as opportunities
from apps.optimization import services as optimization
from apps.workspaces.models import Workspace
from config import celery_app

from .test_p5a_workflow import customer
from .test_p5c_runs import ready as ready

pytestmark = pytest.mark.django_db(transaction=True)


def queue(ready, monkeypatch):
    messages = []
    monkeypatch.setattr(lifecycle, "enqueue", messages.append)
    return services.submit(*ready[0]), messages


@pytest.mark.parametrize("closed", [True, False])
def test_revocation(ready, monkeypatch, closed):
    job, messages = queue(ready, monkeypatch)
    user, ws, _ = ready[0]
    if closed:
        user.is_active = False
        user.closure_requested_at = timezone.now()
        user.save()
    else:
        original = services.compute

        def revoke(*args):
            result = original(*args)
            Workspace.objects.filter(pk=ws).update(status=Workspace.Status.SUSPENDED)
            return result

        monkeypatch.setattr(services, "compute", revoke)
    assert interpret_run(*messages[0]) == "failed"
    job.refresh_from_db()
    assert job.failure == "authorization_changed" and not job.evidence


def test_redelivery(ready, monkeypatch):
    job, messages = queue(ready, monkeypatch)
    args, _ = ready
    assert interpret_run(*messages[0][:3], str(uuid4())) == "stale"
    assert interpret_run(args[1] + 1, *messages[0][1:]) == "stale"
    Interpretation.objects.filter(pk=job.pk).update(queued_at=timezone.now() - timedelta(minutes=6))
    services.submit(*args)
    assert interpret_run(*messages[0]) == "stale"
    with monkeypatch.context() as m:

        def fail(*_):
            raise ValueError("private input")

        m.setattr(services, "compute", fail)
        assert interpret_run(*messages[1]) == "failed"
    job.refresh_from_db()
    assert job.failure == "processing_failure" and not job.evidence
    services.submit(*args)
    assert interpret_run(*messages[2]) == "complete"
    assert interpret_run(*messages[2]) == "stale"


def test_concurrent(ready, monkeypatch):
    job, messages = queue(ready, monkeypatch)
    barrier = Barrier(2)

    def deliver(_):
        try:
            barrier.wait(timeout=5)
            return interpret_run(*messages[0])
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(deliver, range(2))) == ["complete", "stale"]
    job.refresh_from_db()
    assert job.state == "complete"


def test_real_interpretation_worker(ready):
    broker = (
        os.getenv("CELERY_BROKER_URL") or f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
    )
    location = urlsplit(broker)
    assert location.scheme == "redis" and location.hostname == "127.0.0.1"
    queue = "p6a-verify-" + uuid4().hex
    app = Celery("p6a-worker", broker=broker, set_as_current=False)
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
            assert interpret_run.app is app and not app.conf.task_always_eager
            assert app.connection_for_read().transport.driver_type == "redis"
            assert app.connection_for_write().transport.driver_type == "redis"
            args, _ = ready
            run = services.submit(*args)
            deadline = monotonic() + 15
            while monotonic() < deadline:
                run.refresh_from_db()
                if run.state in ("complete", "failed"):
                    break
                sleep(0.1)
            assert run.state == "complete", run.failure
            assert run.evidence["origin"] == "fallback" and run.evidence["reason"] == "disabled"
    finally:
        celery_app.set_current()
        celery_app.set_default()
        app.close()


def test_private_workflow(ready, client, settings):
    args, payload = ready
    user, ws, pk = args
    start = reverse("interpretation:start", args=[ws, pk])
    history = reverse("interpretation:history", args=[ws])
    assert client.get(history).status_code == 302
    client.force_login(user)
    assert client.get(start).status_code == client.get(history).status_code == 200
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert csrf.post(start, {"confirm": "on"}).status_code == 403
    assert client.post(start, {}).status_code == 400
    response = client.post(start, {"confirm": "on"})
    page = client.get(response.url)
    assert "no-store" in page["Cache-Control"]
    public = page.context["job"]
    assert "private" not in public["evidence"]
    assert "pins" not in public and "signature" not in public
    assert b"carrier100" not in page.content
    job = Interpretation.objects.get(pk=services.submit(*args).pk)
    assert job.state == "complete", job.failure
    assert job.evidence["origin"] == "fallback"
    assert services.submit(*args).pk == job.pk
    assert job.evidence["projection"]["group_totals"]["carrier"] == 101
    assert any(item.get("label") == "carrier100" for item in job.evidence["private"].values())
    with transaction.atomic(), pytest.raises(IntegrityError):
        Interpretation.objects.filter(pk=job.pk).update(evidence={"tampered": True})
    other, foreign = customer("foreign-interpret")
    client.force_login(other)
    for url in (
        response.url,
        history,
        start,
        reverse("interpretation:detail", args=[foreign.pk, job.pk]),
    ):
        assert client.get(url).status_code == 404
    with pytest.raises(Http404):
        services.submit(other, foreign.pk, pk)
    client.force_login(user)
    settings.ENVIRONMENT = "production"
    assert client.get(response.url).status_code == 404


def test_pinned_sources(ready, settings):
    args, payload = ready
    settings.INTERPRETATION = {"provider": "fake"}
    opt = optimization.submit(*args, payload, confirmed=True)
    generation = opportunities.submit(*args, [opt.pk])
    generation.refresh_from_db()
    assert generation.state == "complete"
    with pytest.raises(Http404):
        services.submit(*args, [], generation.pk)
    with pytest.raises(Http404):
        services.submit(*args, [opt.pk + 999])
    job = services.submit(*args, [opt.pk], generation.pk)
    job.refresh_from_db()
    assert job.state == "complete", job.failure
    saved = job.evidence
    assert saved["origin"] == "fake"
    assert any(
        f.get("classification") == "conditional_reduction" for f in saved["projection"]["facts"]
    )
    payload["base"]["assumptions"] = "Different plan"
    later = optimization.submit(*args, payload, confirmed=True)
    with pytest.raises(Http404):
        services.submit(*args, [later.pk], generation.pk)
    assert services.submit(*args, [opt.pk], generation.pk).pk == job.pk
    job.refresh_from_db()
    assert job.evidence == saved
    assert (
        job.pins["generation"] == generation.pk and job.pins["executions"][0]["execution"] == opt.pk
    )


def test_queue_failure(ready, monkeypatch):
    def offline(**kwargs):
        raise OSError("private")

    monkeypatch.setattr(interpret_run, "apply_async", offline)
    job = services.submit(*ready[0])
    job.refresh_from_db()
    assert job.failure == "queue_unavailable" and not job.evidence


def test_duplicate_requests(ready):
    barrier = Barrier(2)

    def submit(_):
        try:
            barrier.wait(timeout=5)
            return services.submit(*ready[0]).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert len(set(pool.map(submit, range(2)))) == 1
    assert Interpretation.objects.get().state == "complete"
