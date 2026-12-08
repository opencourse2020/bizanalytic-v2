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

from apps.opportunities import lifecycle, services
from apps.opportunities.models import Generation, Review
from apps.opportunities.tasks import generate_opportunities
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


def test_workflow(ready, client, settings):
    args, _ = ready
    user, ws, pk = args
    history = reverse("opportunities:history", args=[ws])
    start = reverse("opportunities:start", args=[ws, pk])
    assert client.get(history).status_code == 302
    client.force_login(user)
    assert client.get(start).status_code == client.get(history).status_code == 200
    assert client.post(start, {"service": 10001}).status_code == 400
    assert client.post(start, {"executions": [999999]}).status_code == 400
    response = client.post(start, {})
    page = client.get(response.url)
    job = page.context["job"]
    assert job.state == "complete", job.failure
    assert "no-store" in page["Cache-Control"]
    assert services.submit(*args).pk == job.pk
    assert services.submit(*args, service=8900).pk != job.pk
    saved = job.evidence
    assert saved["pins"]["context"]["accepted"] == 101
    finding = saved["findings"][0]["id"]
    detail = reverse("opportunities:finding", args=[ws, job.pk, finding])
    review = reverse("opportunities:review", args=[ws, job.pk, finding])
    assert client.get(detail).context["status"] == "new"
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert (
        csrf.post(start, {}).status_code
        == csrf.post(review, {"status": "dismissed"}).status_code
        == 403
    )
    assert client.get(review).status_code == 405
    assert client.post(review, {"status": "implemented"}).status_code == 400
    for status in ("reviewed", "dismissed", "new"):
        assert client.post(review, {"status": status}, follow=True).context["status"] == status
        assert client.get(response.url).context["items"][0]["status"] == status
    job.refresh_from_db()
    assert job.reviews.count() == 3 and job.evidence == saved
    other, foreign = customer("foreign-opp")
    with pytest.raises(IntegrityError), transaction.atomic():
        Generation.objects.filter(pk=job.pk).update(evidence={"modified": 1})
    with pytest.raises(IntegrityError), transaction.atomic():
        job.reviews.update(status="dismissed")
    for actor, key in ((user, "fake"), (other, finding)):
        with pytest.raises(IntegrityError), transaction.atomic():
            Review.objects.create(generation=job, actor=actor, finding=key, status="reviewed")
    client.force_login(other)
    for url in (
        history,
        start,
        response.url,
        detail,
        reverse("opportunities:detail", args=[foreign.pk, job.pk]),
    ):
        assert client.get(url).status_code == 404
    assert client.post(review, {"status": "reviewed"}).status_code == 404
    with pytest.raises(Http404):
        services.submit(other, foreign.pk, pk)
    client.force_login(user)
    settings.ENVIRONMENT = "production"
    assert client.get(detail).status_code == 404


def test_pinned_cases_survive_newer_execution(ready):
    args, payload = ready
    key = next(iter(payload["base"]["cohorts"]))
    payload["variations"] = [
        dict(cohort=key, carrier="A", field="capacity", value=2, assumption="Two available slots")
    ]
    original = optimization.submit(*args, payload, confirmed=True)
    original.refresh_from_db()
    generation = services.submit(*args, [original.pk])
    generation.refresh_from_db()
    saved = generation.evidence
    assert saved["pins"]["executions"] == [
        dict(
            execution=original.pk,
            signature=original.scenario.signature,
            input="scenario-1",
            model="allocation-1",
            schema="optimization-1",
        )
    ]
    payload["base"]["assumptions"] = "Separate later plan"
    later = optimization.submit(*args, payload, confirmed=True)
    later.refresh_from_db()
    assert later.state == "complete" and later.pk > original.pk
    assert services.submit(*args, [original.pk]).pk == generation.pk
    assert services.submit(*args, [later.pk]).pk != generation.pk
    generation.refresh_from_db()
    assert generation.evidence == saved
    modeled = [f for f in saved["findings"] if f["scenario"]]
    assert {(f["rule"], f["scenario"]["index"]) for f in modeled} == {
        (rule, index) for rule in ("OPP-03", "OPP-08") for index in (0, 1)
    }
    for finding in modeled:
        ref = finding["references"]["scenario"]
        index = ref["index"]
        assert (
            ref
            == finding["scenario"]
            == dict(execution=original.pk, signature=original.scenario.signature, index=index)
        )
        assert saved["scenario_assessments"][index]["reference"] == ref
        case = original.evidence["results"][index]
        assert finding["values"]["level"] == case["level"] == 2
        assert finding["values"]["proof"] == case["outcome"] == "optimal"
        assert finding["values"]["baseline_feasible"] is True
        assert case["inputs"]["assumptions"] in finding["assumptions"]
        assert original.scenario.inputs["base"]["assumptions"] in finding["assumptions"]
        if finding["rule"] == "OPP-03":
            assert finding["financial"]["classification"] == "conditional_reduction"
            assert finding["financial"]["amount"] == case["difference"]
        else:
            assert finding["financial"]["classification"] == "unquantified"


def test_optimization_binding(ready, client):
    args, payload = ready
    user, ws, pk = args
    job = optimization.submit(*args, payload, confirmed=True)
    job.refresh_from_db()
    assert job.state == "complete"
    client.force_login(user)
    page = client.post(
        reverse("opportunities:start", args=[ws, pk]), {"executions": [job.pk]}, follow=True
    )
    request = page.context["job"]
    assert request.state == "complete", request.failure
    result = request.evidence["scenario_assessments"][0]
    assert result["reference"]["signature"] == job.scenario.signature
    assert result["assessment"]["difference"] == job.evidence["results"][0]["difference"]
    assert services.submit(*args, [job.pk]).pk == request.pk
    with pytest.raises(Http404):
        services.submit(*args, [job.pk + 9999])
    other, foreign = customer("other-opp")
    assert not services.available(other, foreign.pk, pk).filter(pk=job.pk).exists()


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
    assert generate_opportunities(*messages[0]) == "failed"
    job.refresh_from_db()
    assert job.failure == "authorization_changed" and not job.evidence


def test_redelivery(ready, monkeypatch):
    job, messages = queue(ready, monkeypatch)
    args, _ = ready
    assert generate_opportunities(*messages[0][:3], str(uuid4())) == "stale"
    assert generate_opportunities(args[1] + 1, *messages[0][1:]) == "stale"
    Generation.objects.filter(pk=job.pk).update(queued_at=timezone.now() - timedelta(minutes=6))
    services.submit(*args)
    assert generate_opportunities(*messages[0]) == "stale"
    with monkeypatch.context() as m:

        def fail(*_):
            raise ValueError("private input")

        m.setattr(services, "compute", fail)
        assert generate_opportunities(*messages[1]) == "failed"
    job.refresh_from_db()
    assert job.failure == "processing_failure" and not job.evidence
    services.submit(*args)
    assert generate_opportunities(*messages[2]) == "complete"
    assert generate_opportunities(*messages[2]) == "stale"


def test_concurrent(ready, monkeypatch):
    job, messages = queue(ready, monkeypatch)
    barrier = Barrier(2)

    def deliver(_):
        try:
            barrier.wait(timeout=5)
            return generate_opportunities(*messages[0])
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(deliver, range(2))) == ["complete", "stale"]
    job.refresh_from_db()
    assert job.state == "complete"


def test_real_opportunity_worker(ready):
    broker = (
        os.getenv("CELERY_BROKER_URL") or f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
    )
    location = urlsplit(broker)
    assert location.scheme == "redis" and location.hostname == "127.0.0.1"
    queue = "p5d-verify-" + uuid4().hex
    app = Celery("p5d-worker", broker=broker, set_as_current=False)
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
            assert generate_opportunities.app is app and not app.conf.task_always_eager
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
            assert run.evidence["outcomes"]["OPP-10"] == "detected"
    finally:
        celery_app.set_current()
        celery_app.set_default()
        app.close()
