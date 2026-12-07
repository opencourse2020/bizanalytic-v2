from secrets import token_urlsafe

import pytest
from django.contrib.auth import authenticate
from django.core.management import call_command
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.urls import reverse

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_migration_state():
    assert connection.vendor == "postgresql"
    executor = MigrationExecutor(connection)
    assert ("accounts", "0001_initial") in executor.loader.applied_migrations
    assert not executor.migration_plan(executor.loader.graph.leaf_nodes())


def test_identity():
    password = token_urlsafe()
    user = User.objects.create_user(" Buyer@Example.invalid ", password)
    assert user.email == "buyer@example.invalid"
    assert user.password != password and user.check_password(password)
    assert not user.is_staff and not user.is_superuser
    assert authenticate(email="BUYER@example.invalid", password=password) == user
    assert authenticate(email=user.email, password="wrong") is None
    user.is_active = False
    user.save()
    assert authenticate(email=user.email, password=password) is None


def test_email_constraints():
    with pytest.raises(ValueError):
        User.objects.create_user(" ")
    user = User.objects.create_user("ops@example.invalid")
    assert not user.has_usable_password()
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user("OPS@EXAMPLE.INVALID")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.filter(pk=user.pk).update(email="Mixed@example.invalid")


@pytest.mark.parametrize("flag", ["is_active", "is_staff", "is_superuser"])
def test_invalid_superuser(flag):
    with pytest.raises(ValueError, match=flag):
        User.objects.create_superuser("admin@example.invalid", **{flag: False})


def test_admin(client, monkeypatch):
    password = token_urlsafe()
    monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", password)
    call_command("createsuperuser", interactive=False, email="Admin@example.invalid", verbosity=0)
    user = User.objects.get()
    assert user.is_staff and user.is_superuser and user.is_active
    assert (
        client.post(
            reverse("admin:login"), {"username": user.email, "password": password}
        ).status_code
        == 302
    )
    assert client.get(reverse("admin:index")).status_code == 200
    url = reverse("admin:accounts_user_add")
    assert client.get(url).status_code == 200
    data = {
        "email": "New@example.invalid",
        "password1": password,
        "password2": password,
        "usable_password": "true",
    }
    assert client.post(url, data).status_code == 302
    created = User.objects.get(email="new@example.invalid")
    assert created.check_password(password)
    assert client.get(reverse("admin:accounts_user_change", args=[created.pk])).status_code == 200
