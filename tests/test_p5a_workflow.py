from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from threading import Barrier
from uuid import uuid4

import pytest
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError, connections, transaction
from django.http import Http404
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from kombu.exceptions import OperationalError

from apps.accounts.models import User
from apps.ingestion import services
from apps.ingestion.mapping import DEFAULTS
from apps.ingestion.models import Dataset, DatasetVersion, Shipment, SourceFile
from apps.ingestion.source_storage import key
from apps.ingestion.tasks import _validate, validate_version
from apps.workspaces.models import Workspace

from .p5a_fixtures import EXCEPTIONS, FREIGHT, MINIMAL, workbook

pytestmark = pytest.mark.django_db
State = DatasetVersion.State


def customer(label, *, verified=True):
    user = User.objects.create_user(
        f"{label}@example.invalid",
        verified_at=timezone.now() if verified else None,
    )
    return user, Workspace.objects.create(owner=user)


def file(data=MINIMAL, name="synthetic.csv"):
    return SimpleUploadedFile(name, data, content_type="application/octet-stream")


@pytest.fixture(autouse=True)
def private_storage(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "workspace-private"


@pytest.fixture
def account(client):
    user, workspace = customer("p5a-buyer")
    client.force_login(user)
    return user, workspace


def route(name, workspace, version=None):
    args = [workspace.pk] + ([version.dataset_id, version.number] if version else [])
    return reverse(f"ingestion:{name}", args=args)


def confirm_options(version, **overrides):
    columns = version.inspection["suggestions"]["columns"]
    fields = {"columns": columns}
    fields["options"] = {
        **DEFAULTS,
        "currency": "USD",
        "mode_default": "truckload",
        "shipper_confirmed": True,
        "source_label": "Synthetic export",
        "period_start": "2026-09-01",
        "period_end": "2026-09-30",
        **overrides,
    }
    return fields


def submit(user, workspace, version, **overrides):
    return services.submit_mapping(
        user,
        workspace.pk,
        version.dataset_id,
        version.number,
        **confirm_options(version, **overrides),
        revision=version.inspection["revision"],
    )


def mapping_body(version, **overrides):
    scope = confirm_options(version, **overrides)
    return {
        **scope["options"],
        "revision": version.inspection["revision"],
        **{f"column_{field}": str(i) for field, i in scope["columns"].items()},
    }


@pytest.mark.django_db(transaction=True)
def test_full_csv_flow_partial_review_and_immutability(client, account, settings):
    user, workspace = account
    start = client.post(route("upload", workspace), {"name": "Freight", "source": file(EXCEPTIONS)})
    assert start.status_code == 302
    version = DatasetVersion.objects.get()
    assert start.url == route("version", workspace, version)
    assert (settings.MEDIA_ROOT / key(version.source)).is_file()
    preview = client.get(start.url)
    assert preview.context["inspection"]["row_count"] == 8
    assert "no-store" in preview.headers["Cache-Control"]
    response = client.get(route("source", workspace, version))
    assert b"".join(response.streaming_content) == EXCEPTIONS
    assert response.headers["Content-Type"] == "application/octet-stream"
    assert client.get(f"/media/{key(version.source)}").status_code == 404
    assert (
        client.post(
            route("mapping", workspace, version), mapping_body(version, charge_basis="inclusive")
        ).status_code
        == 302
    )
    version.refresh_from_db()
    assert version.state == State.REVIEW and (
        version.raw_count,
        version.accepted_count,
        version.excluded_count,
    ) == (8, 3, 5)
    assert not services.ready_shipments(
        user, workspace.pk, version.dataset_id, version.number
    ).exists()
    confirm = route("finalize", workspace, version)
    assert (
        client.post(confirm, {"review_token": uuid4(), "accept_exclusions": True}).status_code
        == 409
    )
    assert client.post(confirm, {"review_token": version.job_id}).status_code == 409
    accepted = {"review_token": version.job_id, "accept_exclusions": True}
    assert client.post(confirm, accepted).status_code == 302
    version.refresh_from_db()
    before = version.ready_at
    assert version.state == State.READY and version.validation["exclusions_confirmed"]
    assert client.post(confirm, accepted).status_code == 302
    version.refresh_from_db()
    assert version.ready_at == before
    assert (
        services.ready_shipments(user, workspace.pk, version.dataset_id, version.number).count()
        == 3
    )
    assert (
        client.post(route("mapping", workspace, version), mapping_body(version)).status_code == 409
    )
    assert client.post(route("reprocess", workspace, version)).status_code == 302
    newer = DatasetVersion.objects.get(number=2)
    assert newer.state == State.MAPPING and newer.source_id == version.source_id
    replacement = reverse("ingestion:replace", args=[workspace.pk, version.dataset_id])
    assert client.post(replacement, {"source": file(FREIGHT)}).status_code == 302
    assert DatasetVersion.objects.filter(dataset_id=version.dataset_id).count() == 3


def test_upload_guards_and_scoped_urls(client, account, settings):
    user, workspace = account
    other, foreign_ws = customer("foreign")
    pending, pending_ws = customer("pending", verified=False)
    version = services.upload(user, workspace.pk, file(), "Owned only")
    foreign_version = services.upload(other, foreign_ws.pk, file(), "Foreign only")
    target = route("upload", workspace)
    anonymous = Client()
    assert anonymous.post(target, {}).status_code == 302
    strict = Client(enforce_csrf_checks=True)
    strict.force_login(user)
    assert strict.post(target, {}).status_code == 403
    client.force_login(pending)
    assert client.post(route("upload", pending_ws), {}).status_code == 404
    client.force_login(user)
    for action in ("version", "source"):
        assert client.get(route(action, foreign_ws, foreign_version)).status_code == 404
        assert client.get(route(action, workspace, foreign_version)).status_code == 404
    for action in ("mapping", "finalize", "retry", "reprocess", "worksheet"):
        assert client.post(route(action, workspace, foreign_version), {}).status_code == 404
    assert client.get("/workspace/999999/datasets/").status_code == 404
    assert not services.ready_shipments(other, workspace.pk, version.dataset_id, 1).exists()
    Workspace.objects.filter(pk=workspace.pk).update(status=Workspace.Status.SUSPENDED)
    assert client.get(route("history", workspace)).status_code == 404
    assert client.post(target, {}).status_code == 404
    assert not foreign_version.inspection["matching_fingerprint"]


def test_structural_failure_size_and_duplicate_fingerprint(client, account, settings):
    user, workspace = account
    target = route("upload", workspace)
    bad = client.post(target, {"name": "Wrong", "source": file(MINIMAL, "freight.xlsm")})
    assert bad.status_code == 400 and not SourceFile.objects.exists()
    settings.INGESTION_LIMITS = {"bytes": 100}
    huge = client.post(target, {"name": "Too big", "source": file(b"X" * 200)})
    assert huge.status_code == 413 and not SourceFile.objects.exists()
    settings.INGESTION_LIMITS = {}
    services.upload(user, workspace.pk, file(), "First")
    same = services.upload(user, workspace.pk, file(), "Second")
    assert same.inspection["matching_fingerprint"]


def test_xlsx_selection_and_stale_mapping(client, account):
    user, workspace = account
    version = services.upload(
        user, workspace.pk, file(workbook(second=True), "synthetic.xlsx"), "XLSX"
    )
    assert version.state == State.SELECT_SHEET
    target = route("worksheet", workspace, version)
    assert client.post(target, {"worksheet": "Unknown"}).status_code == 400
    assert client.post(target, {"worksheet": "Shipments"}).status_code == 302
    version.refresh_from_db()
    stale = mapping_body(version, charge_basis="inclusive")
    assert client.post(target, {"worksheet": "Also shipments"}).status_code == 302
    assert client.post(route("mapping", workspace, version), stale).status_code == 409
    version.refresh_from_db()
    assert version.inspection["preview"][0]["cells"][0] == "SYN-XLSX-2"


def test_db_disallows_source_from_other_dataset(account):
    user, workspace = account
    foreign, foreign_ws = customer("foreign-source")
    original = services.upload(user, workspace.pk, file(), "Own")
    version = services.upload(foreign, foreign_ws.pk, file(), "Other")
    with pytest.raises(IntegrityError), transaction.atomic():
        DatasetVersion.objects.create(
            dataset=original.dataset, source=version.source, number=2, state=State.MAPPING
        )


def test_blocking_report_cannot_be_finalized(client, account, django_capture_on_commit_callbacks):
    user, workspace = account
    data = FREIGHT.replace(b",USD,690,", b",EUR,690,")
    version = services.upload(user, workspace.pk, file(data), "Mixed")
    with django_capture_on_commit_callbacks(execute=True):
        submit(user, workspace, version, charge_basis="inclusive")
    version.refresh_from_db()
    assert version.validation["blocked"]
    assert (
        client.post(
            route("finalize", workspace, version),
            {
                "review_token": version.job_id,
                "accept_exclusions": True,
            },
        ).status_code
        == 409
    )


def test_tampered_source_retry_and_workspace_revocation(
    account, settings, monkeypatch, django_capture_on_commit_callbacks
):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(), "Synthetic")
    monkeypatch.setattr(services, "_publish", lambda *args: None)
    submitted = submit(user, workspace, version)
    path = settings.MEDIA_ROOT / key(version.source)
    path.write_bytes(b"changed")
    assert _validate(workspace.pk, version.pk, user.pk, str(submitted.job_id)) == "failed"
    version.refresh_from_db()
    assert version.failure_code == "source_unavailable" and not Shipment.objects.exists()
    path.write_bytes(MINIMAL)
    retry = services.retry_validation(user, workspace.pk, version.dataset_id, version.number)
    assert _validate(workspace.pk, version.pk, user.pk, str(submitted.job_id)) == "stale"
    Workspace.objects.filter(pk=workspace.pk).update(status=Workspace.Status.SUSPENDED)
    assert _validate(workspace.pk, version.pk, user.pk, str(retry.job_id)) == "denied"
    with pytest.raises(Http404):
        services.version_for(user, workspace.pk, version.dataset_id, version.number)
    assert not Shipment.objects.exists()


def test_enqueue_failure_and_explicit_retry(
    account, monkeypatch, django_capture_on_commit_callbacks
):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(), "Synthetic")
    with monkeypatch.context() as patch:

        def unavailable(*args, **kwargs):
            raise OperationalError

        patch.setattr(validate_version, "apply_async", unavailable)
        with django_capture_on_commit_callbacks(execute=True):
            submit(user, workspace, version)
    version.refresh_from_db()
    assert version.state == State.FAILED and version.failure_code == "queue_unavailable"
    with django_capture_on_commit_callbacks(execute=True):
        services.retry_validation(user, workspace.pk, version.dataset_id, 1)
    version.refresh_from_db()
    assert version.state == State.REVIEW and version.accepted_count == 2


@pytest.mark.django_db(transaction=True)
def test_concurrent_delivery_and_finalize_are_idempotent(account, monkeypatch):
    user, workspace = account
    monkeypatch.setattr(services, "_publish", lambda *args: None)
    version = services.upload(user, workspace.pk, file(), "Concurrent")
    job = str(submit(user, workspace, version).job_id)
    gate = Barrier(2)

    def execute():
        try:
            gate.wait(5)
            return _validate(workspace.pk, version.pk, user.pk, job)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        first, second = (pool.submit(execute) for _ in range(2))
        assert {first.result(timeout=10), second.result(timeout=10)} == {"review", "stale"}
    version.refresh_from_db()
    assert Shipment.objects.filter(version=version).count() == version.accepted_count == 2
    gate.reset()

    def finish():
        try:
            gate.wait(5)
            return services.finalize(
                user,
                workspace.pk,
                version.dataset_id,
                version.number,
                accept_exclusions=False,
                review_token=version.job_id,
            ).ready_at
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        a, b = (pool.submit(finish) for _ in range(2))
        assert a.result(timeout=10) == b.result(timeout=10)


def test_read_only_support_metadata_and_orphan_dry_run(client, account, settings):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(), "Synthetic metadata")
    staff = User.objects.create_user("p5a-support@example.invalid", is_staff=True)
    client.force_login(staff)
    url = reverse("admin:ingestion_datasetversion_change", args=[version.pk])
    assert client.get(url).status_code == 403
    staff.user_permissions.add(Permission.objects.get(codename="view_datasetversion"))
    response = client.get(url)
    assert response.status_code == 200 and b"SYN-001" not in response.content
    assert client.post(url, {"state": "ready"}).status_code == 403
    orphan = SourceFile.objects.create(
        dataset=version.dataset,
        storage_id=uuid4(),
        filename="synthetic.csv",
        format="csv",
        bytes_count=1,
        sha256="0" * 64,
    )
    synthetic = settings.MEDIA_ROOT / key(orphan)
    synthetic.write_bytes(b"x")
    cutoff = timezone.now() - timedelta(seconds=2)
    SourceFile.objects.filter(pk=orphan.pk).update(created_at=cutoff - timedelta(days=1))
    report = StringIO()
    call_command("reconcile_ingestion_sources", before=cutoff.isoformat(), stdout=report)
    assert "dry run" in report.getvalue() and synthetic.exists()
    call_command(
        "reconcile_ingestion_sources", before=cutoff.isoformat(), apply=True, stdout=report
    )
    assert not synthetic.exists()
    assert SourceFile.objects.filter(pk=version.source_id).exists()
    assert Dataset.objects.filter(pk=version.dataset_id).exists()


def test_ready_version_sets_currency_scope(client, account, django_capture_on_commit_callbacks):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(), "USD dataset")
    with django_capture_on_commit_callbacks(execute=True):
        submit(user, workspace, version)
    version.refresh_from_db()
    assert (
        client.post(
            route("finalize", workspace, version), {"review_token": version.job_id}
        ).status_code
        == 302
    )
    replacement = services.upload(user, workspace.pk, file(), "Same dataset", version.dataset_id)
    response = client.post(
        route("mapping", workspace, replacement), mapping_body(replacement, currency="EUR")
    )
    assert response.status_code == 409
    assert b"separate dataset" in response.content
