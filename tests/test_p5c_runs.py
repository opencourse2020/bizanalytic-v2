import json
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

from apps.analytics import services as analytics
from apps.analytics.models import AnalyticalRun
from apps.ingestion import services as intake
from apps.optimization import services
from apps.optimization.models import Scenario
from apps.optimization.tasks import allocate
from apps.workspaces.models import Workspace
from config import celery_app

from .test_p5a_workflow import customer, file, submit
from .test_p5c_math import scenario

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def ready(settings, tmp_path):
    settings.PRIVATE_ROOT = tmp_path / "runtime"
    settings.MEDIA_ROOT = tmp_path / "private"
    user, ws = customer("optimization")
    header = "ShipmentID,Date_ship,OriginCity,OriginState,Origin Country,DestinationCity,DestinationState,Destination Country,CarrierName,Mode,LoadWeight_lbs,Weight Unit,FreightCost_USD,Load Type"
    rows = [
        f"SYN-{i},2026-09-10,North,AA,US,South,BB,US,Carrier{i},FTL,100,lb,{100 + i},Dry"
        for i in range(101)
    ]
    v = intake.upload(user, ws.pk, file(("\n".join([header, *rows])).encode()), "Synthetic")
    submit(user, ws, v, charge_basis="inclusive")
    v.refresh_from_db()
    owner = (user, ws.pk, v.dataset_id, v.number)
    intake.finalize(*owner, accept_exclusions=False, review_token=v.job_id)
    run = analytics.start(*owner)
    run.refresh_from_db()
    assert run.state == "complete" and run.evidence["group_coverage"]["carrier"]["shown"] == 100
    args = user, ws.pk, run.pk
    job = services.submit(*args)
    job.refresh_from_db()
    assert job.state == "complete", job.failure
    screen = job.evidence["screening"]
    assert screen["eligible"] == 101 and screen["historical_gross"] == "15150.000000"
    (key,) = screen["groups"]
    assert len(screen["groups"][key]["carriers"]) == 101
    assert screen["groups"][key]["historical_gap"] == "100.000000"
    assert job.evidence["level"] == 1 and "results" not in job.evidence
    return args, scenario(key)


def queue(ready, monkeypatch):
    args, payload = ready
    messages = []
    monkeypatch.setattr(services, "enqueue", messages.append)
    job = services.submit(*args, payload, confirmed=True)
    return job, messages


def test_views_confirmation_and_ownership(ready, client, settings):
    args, payload = ready
    user, ws, pk = args
    path = reverse("optimization:create", args=[ws, pk])
    history = reverse("optimization:history", args=[ws])
    assert client.get(history).status_code == 302
    client.force_login(user)
    assert client.get(history).status_code == 200
    assert client.get(path).status_code == 200
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert csrf.post(path, {}).status_code == 403
    assert client.post(reverse("optimization:readiness", args=[ws, pk])).status_code == 302
    assert client.post(path, {"configuration": "{}"}).status_code == 400
    data = {"configuration": json.dumps(payload)}
    review = client.post(path, data)
    assert review.context["review"]
    data.update(action="submit", revision=review.context["form"].initial["revision"])
    assert client.post(path, data).status_code == 400
    data["confirm"] = "on"
    response = client.post(path, data)
    page = client.get(response.url)
    assert page.status_code == 200 and b"151.234" in page.content
    job = page.context["job"]
    assert job.evidence["level"] == 2 and job.evidence["results"][0]["verified"]
    assert services.submit(*args, payload, confirmed=True).pk == job.pk
    with pytest.raises(IntegrityError), transaction.atomic():
        Scenario.objects.filter(pk=job.scenario_id).update(inputs={})
    with pytest.raises(IntegrityError), transaction.atomic():
        services.Execution.objects.filter(pk=job.pk).update(evidence={"modified": True})
    other, foreign = customer("foreign-opt")
    client.force_login(other)
    for url in (
        path,
        history,
        response.url,
        reverse("optimization:detail", args=[foreign.pk, job.pk]),
        reverse("optimization:create", args=[foreign.pk, pk]),
    ):
        assert client.get(url).status_code == 404
    client.force_login(user)
    settings.ENVIRONMENT = "production"
    assert client.get(response.url).status_code == 404


def test_support_and_variations(ready, settings):
    args, payload = ready
    run = AnalyticalRun.objects.get(pk=args[2])
    key = next(iter(payload["base"]["cohorts"]))
    payload["variations"] = [
        dict(cohort=key, carrier="A", field="capacity", value=1, assumption="Reduced availability")
    ]
    review = services.pin(run, payload)["review_key"]
    settings.OPTIMIZATION_REVIEWS = {
        review: {
            k: "Synthetic independent record " + k
            for k in ["reviewer", "rates", "eligibility", "capacity", "service", "commitments"]
        }
    }
    job = services.submit(*args, payload, confirmed=True)
    job.refresh_from_db()
    assert [r["level"] for r in job.evidence["results"]] == [3, 2]
    assert job.evidence["results"][1]["changes"][key]["A"] == 1
    payload["base"]["assumptions"] = "Changed"
    assert services.pin(run, payload)["review"] is None


def test_invalid_sources(ready):
    args, payload = ready
    user, ws, pk = args
    run = AnalyticalRun.objects.get(pk=pk)
    version = run.version
    draft = intake.reprocess(user, ws, version.dataset_id, version.number)
    with pytest.raises(Http404):
        analytics.start(user, ws, draft.dataset_id, draft.number)
    with pytest.raises(Http404):
        services.submit(user, ws, pk + 999)
    other, foreign = customer("other-source")
    with pytest.raises(IntegrityError), transaction.atomic():
        Scenario.objects.create(
            actor=other, workspace=foreign, analysis=run, signature="wrong", inputs={}, pins={}
        )
    payload["base"]["cohorts"] = {"missing": next(iter(payload["base"]["cohorts"].values()))}
    job = services.submit(*args, payload, confirmed=True)
    job.refresh_from_db()
    assert job.evidence["outcome"] == "insufficient_evidence"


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
            evidence = original(*args)
            Workspace.objects.filter(pk=ws).update(status=Workspace.Status.SUSPENDED)
            return evidence

        monkeypatch.setattr(services, "compute", revoke)
    assert allocate(*messages[0]) == "failed"
    job.refresh_from_db()
    assert not job.evidence and job.failure == "authorization_changed"


def test_retries(ready, monkeypatch):
    job, messages = queue(ready, monkeypatch)
    args, payload = ready
    assert allocate(*messages[0][:3], str(uuid4())) == "stale"
    assert allocate(args[1] + 1, *messages[0][1:]) == "stale"
    services.Execution.objects.filter(pk=job.pk).update(
        queued_at=timezone.now() - timedelta(minutes=6)
    )
    services.submit(*args, payload, confirmed=True)
    assert allocate(*messages[0]) == "stale"
    with monkeypatch.context() as m:
        m.setattr(services, "optimize", lambda *_: {"outcome": "solver_unavailable"})
        assert allocate(*messages[1]) == "failed"
    job.refresh_from_db()
    assert job.failure == "solver_unavailable"
    services.submit(*args, payload, confirmed=True)
    assert allocate(*messages[2]) == "complete"
    assert allocate(*messages[2]) == "stale"


def test_concurrent(ready, monkeypatch):
    job, messages = queue(ready, monkeypatch)
    barrier = Barrier(2)

    def deliver(_):
        try:
            barrier.wait(timeout=5)
            return allocate(*messages[0])
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(deliver, range(2))) == ["complete", "stale"]
    job.refresh_from_db()
    assert job.evidence["outcome"] == "optimal"


def test_real_optimization_worker(ready):
    broker = (
        os.getenv("CELERY_BROKER_URL") or f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
    )
    location = urlsplit(broker)
    assert location.scheme == "redis" and location.hostname == "127.0.0.1"
    queue = "p5c-verify-" + uuid4().hex
    app = Celery("p5c-worker", broker=broker, set_as_current=False)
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
            assert allocate.app is app and not app.conf.task_always_eager
            assert app.connection_for_read().transport.driver_type == "redis"
            assert app.connection_for_write().transport.driver_type == "redis"
            args, payload = ready
            run = services.submit(*args, payload, confirmed=True)
            deadline = monotonic() + 15
            while monotonic() < deadline:
                run.refresh_from_db()
                if run.state in ("complete", "failed"):
                    break
                sleep(0.1)
            assert run.state == "complete", run.failure
            assert run.evidence["results"][0]["optimized"]["cost"] == "151.2340"
    finally:
        celery_app.set_current()
        celery_app.set_default()
        app.close()
