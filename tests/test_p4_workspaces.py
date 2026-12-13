from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.auth.models import AnonymousUser, Permission
from django.db import IntegrityError, connections, transaction
from django.http import Http404
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts import services
from apps.accounts.models import User
from apps.workspaces.access import require_workspace
from apps.workspaces.files import download_private_file
from apps.workspaces.models import Workspace

pytestmark = pytest.mark.django_db


def customer(label):
    return User.objects.create_user(f"{label}@example.invalid", verified_at=timezone.now())


def test_single_owner_constraint_and_idempotence():
    owner = customer("owner")
    first = services.provision_workspace(owner)
    assert first == services.provision_workspace(owner)
    with pytest.raises(IntegrityError), transaction.atomic():
        Workspace.objects.create(owner=owner)
    with pytest.raises(ValueError, match="verified"):
        services.provision_workspace(User.objects.create_user("pending@example.invalid"))
    with pytest.raises(ValueError, match="verified"):
        services.provision_workspace(User.objects.create_superuser("staff@example.invalid"))


@pytest.mark.django_db(transaction=True)
def test_concurrent_verification_provisions_exactly_once(mailoutbox):
    services.register("concurrent@example.invalid", "test-synthetic-password")
    token = mailoutbox[0].body.strip().split("/")[-2]
    gate = Barrier(2)

    def verify():
        try:
            gate.wait(timeout=5)
            return services.verify(token, "test-synthetic-password")
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = (pool.submit(verify) for _ in range(2))
        assert sorted([a.result(timeout=10), b.result(timeout=10)]) == [False, True]
    assert Workspace.objects.filter(owner__email="concurrent@example.invalid").count() == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_provisioning_is_idempotent():
    owner = customer("race")
    gate = Barrier(2)

    def provision():
        try:
            gate.wait(timeout=5)
            return services.provision_workspace(owner).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = (pool.submit(provision) for _ in range(2))
        assert a.result(timeout=10) == b.result(timeout=10)
    assert Workspace.objects.count() == 1


def test_workspace_access_matrix(client):
    owner = customer("owner")
    buyer = customer("independent")
    ws = services.provision_workspace(owner)
    other_ws = services.provision_workspace(buyer)
    ws.name = "Owner workspace"
    ws.save(update_fields=["name"])
    home = reverse("workspaces:home")
    detail = reverse("workspaces:detail", args=[ws.pk])
    other = reverse("workspaces:detail", args=[other_ws.pk])
    assert client.get(home).url.startswith(reverse("accounts:login"))
    client.force_login(owner)
    assert client.get(home, {"workspace_id": other_ws.pk}).context["workspace"] == ws
    assert client.get(detail).status_code == 200
    assert client.get(other).status_code == 404
    pending = User.objects.create_user("pending@example.invalid")
    client.force_login(pending)
    assert client.get(detail).status_code == 404
    staff = User.objects.create_superuser("staff@example.invalid")
    client.force_login(staff)
    assert client.get(detail).status_code == 404
    client.force_login(owner)
    Workspace.objects.filter(pk=ws.pk).update(status=Workspace.Status.SUSPENDED)
    assert client.get(detail).status_code == 404
    assert client.get(reverse("accounts:settings")).status_code == 200
    assert b"Owner workspace" not in client.get(detail).content


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize(("area", "root"), [("upload", "MEDIA_ROOT"), ("report", "REPORT_ROOT")])
def test_private_files(settings, tmp_path, area, root):
    owner = customer("owner")
    other = customer("other")
    ws = services.provision_workspace(owner)
    other_ws = services.provision_workspace(other)
    settings.MEDIA_ROOT = tmp_path / "uploads"
    settings.STORAGES = {
        **settings.STORAGES,
        "reports": {
            "BACKEND": "apps.core.storage.PrivateStorage",
            "OPTIONS": {"location": tmp_path / "reports"},
        },
    }
    storage_id = uuid4()
    base = settings.MEDIA_ROOT if root == "MEDIA_ROOT" else tmp_path / "reports"
    folder = base / str(ws.pk)
    folder.mkdir(parents=True)
    (folder / storage_id.hex).write_bytes(b"synthetic file fixture")
    response = download_private_file(owner, workspace_id=ws.pk, area=area, storage_id=storage_id)
    try:
        assert response.headers["Content-Disposition"] == 'attachment; filename="download.bin"'
        assert response.headers["Content-Type"] == "application/octet-stream"
        assert response.headers["Cache-Control"] == "private, no-store"
        assert b"".join(response.streaming_content) == b"synthetic file fixture"
    finally:
        response.close()
    for user, workspace_id, purpose, key in (
        (owner, ws.pk, area, str(tmp_path)),
        (owner, ws.pk, area, uuid4()),
        (owner, ws.pk, "invalid", storage_id),
        (owner, None, area, storage_id),
        (owner, other_ws.pk, area, storage_id),
        (other, ws.pk, area, storage_id),
        (other, other_ws.pk, area, storage_id),
        (AnonymousUser(), ws.pk, area, storage_id),
    ):
        with pytest.raises(Http404) as error:
            download_private_file(user, workspace_id=workspace_id, area=purpose, storage_id=key)
        assert str(tmp_path) not in str(error.value)
    with pytest.raises(Http404):
        require_workspace(other, ws.pk)
    assert Client().get(f"/media/{ws.pk}/{storage_id.hex}").status_code == 404


def test_admin_permission_and_audit(client):
    owner = customer("owner")
    workspace = services.provision_workspace(owner)
    worker = User.objects.create_user("support@example.invalid", is_staff=True)
    account_list = reverse("admin:accounts_user_changelist")
    account_detail = reverse("admin:accounts_user_change", args=[owner.pk])
    workspace_list = reverse("admin:workspaces_workspace_changelist")
    workspace_detail = reverse("admin:workspaces_workspace_change", args=[workspace.pk])
    client.force_login(worker)
    assert client.get(account_list).status_code == 403
    assert client.get(workspace_list).status_code == 403
    worker.user_permissions.add(
        Permission.objects.get(content_type__app_label="accounts", codename="view_user"),
        Permission.objects.get(content_type__app_label="workspaces", codename="view_workspace"),
    )
    assert client.get(account_detail).status_code == 200
    assert client.get(workspace_list).status_code == 200
    assert client.post(account_detail, {"is_superuser": "on"}).status_code == 403
    assert client.post(workspace_detail, {"status": Workspace.Status.SUSPENDED}).status_code == 403

    worker.user_permissions.add(
        Permission.objects.get(content_type__app_label="workspaces", codename="change_workspace"),
    )
    assert (
        client.post(
            workspace_detail, {"status": Workspace.Status.SUSPENDED, "owner": worker.pk}
        ).status_code
        == 302
    )
    workspace.refresh_from_db()
    owner.refresh_from_db()
    assert workspace.owner_id == owner.pk and not owner.is_superuser
    assert workspace.status == Workspace.Status.SUSPENDED
    log = LogEntry.objects.get(action_flag=CHANGE, user=worker)
    assert str(workspace.pk) == log.object_id and "status" in log.get_change_message().lower()


def test_unverified_staff_cannot_register_workspace_via_customer_login(client):
    admin = User.objects.create_superuser("admin@example.invalid", "synthetic-password")
    response = client.post(
        reverse("accounts:login"), {"username": admin.email, "password": "synthetic-password"}
    )
    assert response.status_code == 200
    assert not Workspace.objects.exists()
