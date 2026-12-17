from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import Mock

import pytest
from django.db import connection, connections, transaction
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.analytics.models import AnalyticalRun
from apps.commerce.models import Delivery, DiagnosticUse, Purchase
from apps.ingestion import services
from apps.ingestion.models import DatasetVersion
from apps.ingestion.tasks import _validate

from .test_p5a_workflow import customer, file, mapping_body, route, submit

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def intake(settings, tmp_path, client):
    settings.MEDIA_ROOT = tmp_path / "private"
    user, ws = customer("concurrency")
    client.force_login(user)
    return (
        user,
        ws,
        services.upload(
            user,
            ws.pk,
            file(
                b"ShipmentID,Date_ship,OriginCity,DestinationCity,FreightCost_USD\nSYN-01,2026-09-10,North,South,25.00\n"
            ),
            "Synthetic source",
        ),
    )


def test_concurrent_mapping_one_commit(intake, monkeypatch):
    user, ws, v = intake
    barrier = Barrier(2)
    original = services.version_for
    publish = Mock()
    monkeypatch.setattr(services, "_publish", publish)

    def synchronized(*args, lock=False):
        if lock:
            barrier.wait(timeout=15)
        return original(*args, lock=lock)

    monkeypatch.setattr(services, "version_for", synchronized)

    def send(basis):
        try:
            client = Client()
            client.force_login(user)
            response = client.post(route("mapping", ws, v), mapping_body(v, charge_basis=basis))
            assert response.status_code in (302, 409)
            if response.status_code == 409:
                assert (
                    response.context["version"].inspection["revision"] != v.inspection["revision"]
                )
            return response.status_code, basis
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = sorted(pool.map(send, ["unknown", "inclusive"]))
    assert [code for code, _ in results] == [302, 409]
    prior = v.inspection["revision"]
    v.refresh_from_db()
    assert (
        v.mapping["options"]["charge_basis"] == results[0][1] and v.inspection["revision"] != prior
    )
    publish.assert_called_once_with(ws.pk, v.pk, user.pk, str(v.job_id))


def test_invalid_rollback_remap_and_stale_worker(intake, monkeypatch, client):
    user, ws, v = intake
    path = route("mapping", ws, v)
    original = mapping_body(v)
    publish = Mock()
    monkeypatch.setattr(services, "_publish", publish)
    assert client.post(path, {**original, "currency": "invalid"}).status_code == 400
    with pytest.raises(RuntimeError), transaction.atomic():
        submit(user, ws, v)
        raise RuntimeError("roll back")
    v.refresh_from_db()
    assert v.inspection["revision"] == original["revision"] and not v.mapping and not v.job_id
    publish.assert_not_called()
    assert client.post(path, original).status_code == 302
    v.refresh_from_db()
    old_job = v.job_id
    assert _validate(ws.pk, v.pk, user.pk, str(old_job)) == "review"
    v.refresh_from_db()
    assert client.post(path, mapping_body(v, charge_basis="inclusive")).status_code == 302
    v.refresh_from_db()
    snapshot = (v.mapping, v.job_id, v.inspection["revision"])
    assert _validate(ws.pk, v.pk, user.pk, str(old_job)) == "stale"
    assert client.post(path, original).status_code == 409
    v.refresh_from_db()
    assert snapshot == (v.mapping, v.job_id, v.inspection["revision"])
    assert publish.call_count == 2 and v.job_id != old_job


def test_limits_and_both_413_responses(intake, client, settings):
    _, ws, v = intake
    limits = {"bytes": 200, "rows": 23, "columns": 11, "sheets": 2}
    settings.INGESTION_LIMITS = limits | {"archive_bytes": 99999}
    for path in [route("upload", ws), reverse("ingestion:replace", args=[ws.pk, v.dataset_id])]:
        assert client.get(path).context["upload_limits"] == limits
        response = client.post(
            path, {"name": "private-marker", "source": file(b"x" * 300, "private-marker.csv")}
        )
        assert response.status_code == 413 and path.encode() in response.content
        assert (
            b"<h1>Upload too large</h1>" in response.content
            and b"private-marker" not in response.content
        )
    with CaptureQueriesContext(connection) as queries:
        response = Client().post(
            reverse("ingestion:replace", args=[987654, 123456]),
            b"private-marker" * 7000,
            content_type="application/octet-stream",
        )
    assert len(queries) == 0 and response.status_code == 413
    assert reverse("workspaces:home").encode() in response.content
    for marker in [b"987654", b"123456", b"private-marker"]:
        assert marker not in response.content


def test_retry_and_version_specific_preparation(intake, client, settings, monkeypatch):
    user, ws, v = intake
    url = route("version", ws, v)

    def ctx():
        return client.get(url).context

    assert not ctx()["analysis_available"] and ctx()["analysis_start_url"] is None
    assert not ctx()["retry_available"]
    with monkeypatch.context() as m:
        m.setattr(services, "_publish", lambda *args: None)
        submit(user, ws, v)
    assert not ctx()["retry_available"]
    premature = client.post(route("retry", ws, v))
    assert premature.status_code == 409 and not premature.context["retry_available"]
    qs = DatasetVersion.objects.filter(pk=v.pk)
    qs.update(queued_at=timezone.now() - timedelta(minutes=5))
    assert ctx()["retry_available"]
    qs.update(state="failed")
    assert ctx()["retry_available"]
    assert client.post(route("retry", ws, v)).status_code == 302
    v.refresh_from_db()
    services.finalize(
        user, ws.pk, v.dataset_id, v.number, accept_exclusions=False, review_token=v.job_id
    )
    start = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    settings.COMMERCE_SANDBOX = True
    assert ctx()["analysis_start_url"] == start and not ctx()["retry_available"]
    assert client.get(start).status_code == 200
    assert all(not m.objects.exists() for m in (AnalyticalRun, Delivery, Purchase, DiagnosticUse))
    from apps.analytics import services as analytics

    with monkeypatch.context() as scoped:
        scoped.setattr(analytics, "SCHEMA_VERSION", "incompatible-schema")
        assert not ctx()["analysis_available"] and ctx()["analysis_start_url"] is None
        assert client.get(start).status_code == 404
    for env in ("production", "staging"):
        settings.ENVIRONMENT = env
        assert ctx()["analysis_start_url"] is None and client.get(start).status_code == 404


def test_access_remains_workspace_scoped(intake, client):
    user, ws, v = intake
    other, _ = customer("other-workspace")
    paths = [
        route("version", ws, v),
        route("upload", ws),
        reverse("ingestion:dataset", args=[ws.pk, v.dataset_id]),
        reverse("ingestion:replace", args=[ws.pk, v.dataset_id]),
        reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number]),
    ]
    for who in (other, user):
        if who == user:
            ws.status = "suspended"
            ws.save(update_fields=["status"])
        client.force_login(who)
        for path in paths:
            assert client.get(path).status_code == 404
        assert client.post(route("mapping", ws, v), mapping_body(v)).status_code == 404
        assert client.post(route("retry", ws, v)).status_code == 404


def test_backend_upload_limit_rendering(intake, client, settings):
    _, ws, v = intake
    # Exercise the backend fallback independently of the project-level frontend template.
    settings.TEMPLATES = [{**engine, "DIRS": []} for engine in settings.TEMPLATES]
    settings.INGESTION_LIMITS = {"bytes": 18000, "rows": 741, "columns": 38, "sheets": 7}
    for path in (route("upload", ws), reverse("ingestion:replace", args=[ws.pk, v.dataset_id])):
        body = client.get(path).content
        for value in (b"18000 bytes", b"741 rows", b"38 columns", b"7 worksheets"):
            assert value in body


def test_paginated_attention_and_ready_history(intake, client):
    _, ws, v = intake
    url = reverse("ingestion:dataset", args=[ws.pk, v.dataset_id])

    def read(page):
        with CaptureQueriesContext(connection) as queries:
            r = client.get(url, {"page": page})
            metadata = tuple(
                r.context[key]
                for key in ("latest_version_number", "latest_ready_number", "needs_attention")
            )
            cards = [(x.number, x.needs_attention) for x in r.context["versions"]]
        return metadata, cards, len(queries)

    small, _, initial = read(1)
    assert small == (1, None, True)
    now = timezone.now()

    def add(n, state):
        return DatasetVersion.objects.create(
            dataset=v.dataset,
            source=v.source,
            number=n,
            state=state,
            raw_count=1,
            accepted_count=1,
            ready_at=now if state == "ready" else None,
            validated_at=now if state == "ready" else None,
            queued_at=now,
        )

    add(2, "ready")
    add(3, "ready")
    assert read(1)[0] == (3, 3, True)
    for n in range(4, 30):
        add(n, "pending")
    metadata, cards, count = read(1)
    assert metadata == (29, 3, True) and all(not flag for _, flag in cards)
    assert read(2)[1][-1] == (1, True)
    assert count == initial
    print("Dataset detail queries for one and twenty-nine versions:", initial, count)
    DatasetVersion.objects.filter(pk=v.pk).update(state="pending", queued_at=now)
    assert read(1)[0] == (29, 3, False)
    DatasetVersion.objects.filter(pk=v.pk).update(
        queued_at=now - timedelta(minutes=4), mapping={"options": {}}
    )
    assert read(2)[1][-1] == (1, True)
    add(30, "ready")
    metadata, first_page, _ = read(1)
    assert metadata == (30, 30, True) and first_page[0] == (30, False)
    assert (3, False) in read(2)[1]
