from datetime import timedelta
from urllib.parse import urlsplit

import pytest
from django.contrib.auth import SESSION_KEY
from django.contrib.auth.tokens import default_token_generator
from django.core import signing
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts import services
from apps.accounts.limits import IdentityRateLimitMiddleware
from apps.accounts.models import User
from apps.workspaces.models import Workspace

pytestmark = pytest.mark.django_db
PASSWORD = "test-P4_Second-Wind^9"
NEXT_PASSWORD = "test-P4_Later*Crossing-77"
EMAIL = "buyer@example.invalid"


def verification_path(mail):
    return urlsplit(mail.body.strip().splitlines()[-1]).path


def register(client):
    return client.post(
        reverse("accounts:register"),
        {"email": " Buyer@EXAMPLE.INVALID ", "password1": PASSWORD, "password2": PASSWORD},
    )


def verified_customer(email=EMAIL):
    return User.objects.create_user(email, PASSWORD, verified_at=timezone.now())


def test_registration_verification_and_login(
    client, mailoutbox, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        response = register(client)
        assert len(mailoutbox) == 0
    assert response.url == reverse("accounts:check_email")
    user = User.objects.get(email=EMAIL)
    assert not user.verified_at and not Workspace.objects.exists()
    assert user.check_password(PASSWORD)
    assert mailoutbox[0].to == [EMAIL]
    path = verification_path(mailoutbox[0])
    assert client.get(path).headers["Referrer-Policy"] == "no-referrer"
    user.refresh_from_db()
    assert user.verified_at is None
    login = reverse("accounts:login")
    assert client.post(login, {"username": EMAIL, "password": PASSWORD}).status_code == 200
    assert SESSION_KEY not in client.session
    assert client.post(path, {"password": "wrong"}).status_code == 400
    assert client.post(path, {"password": PASSWORD}).url == reverse("accounts:verified")
    assert client.post(path, {"password": PASSWORD}).status_code == 400
    user.refresh_from_db()
    assert user.verified_at and user.verification_nonce is None
    workspace = Workspace.objects.get(owner=user)
    response = client.post(login, {"username": "BUYER@EXAMPLE.INVALID", "password": PASSWORD})
    assert response.url == reverse("workspaces:home")
    assert client.get(response.url).context["workspace"] == workspace
    assert client.get(reverse("accounts:logout")).status_code == 405
    assert client.post(reverse("accounts:logout")).status_code == 302
    assert SESSION_KEY not in client.session


def test_invalid_and_duplicate_registration(client, mailoutbox, django_capture_on_commit_callbacks):
    url = reverse("accounts:register")
    response = client.post(url, {"email": "bad", "password1": "1234", "password2": "wrong"})
    assert set(response.context["form"].errors) >= {"email", "password2"}
    weak = client.post(url, {"email": EMAIL, "password1": "12345678", "password2": "12345678"})
    assert "password1" in weak.context["form"].errors
    assert not User.objects.exists()
    with django_capture_on_commit_callbacks(execute=True):
        first = register(client)
        second = register(client)
    assert first.url == second.url == reverse("accounts:check_email")
    assert User.objects.count() == 1 and len(mailoutbox) == 1


def test_resend_expiration_and_replacement(
    client, mailoutbox, django_capture_on_commit_callbacks, monkeypatch
):
    old_stamp = signing.b62_encode(int((timezone.now() - timedelta(hours=25)).timestamp()))
    with monkeypatch.context() as patcher:
        patcher.setattr(services.SIGNER, "timestamp", lambda: old_stamp)
        with django_capture_on_commit_callbacks(execute=True):
            register(client)
    expired = verification_path(mailoutbox[0])
    assert client.post(expired, {"password": PASSWORD}).status_code == 400
    with django_capture_on_commit_callbacks(execute=True):
        assert client.post(reverse("accounts:verify_resend"), {"email": EMAIL}).status_code == 302
        assert (
            client.post(
                reverse("accounts:verify_resend"), {"email": "other@example.invalid"}
            ).status_code
            == 302
        )
    assert len(mailoutbox) == 1

    User.objects.filter(email=EMAIL).update(
        verification_sent_at=timezone.now() - timedelta(minutes=6)
    )
    with django_capture_on_commit_callbacks(execute=True):
        client.post(reverse("accounts:verify_resend"), {"email": EMAIL})
        client.post(reverse("accounts:verify_resend"), {"email": EMAIL})
    prior = verification_path(mailoutbox[-1])
    assert len(mailoutbox) == 2
    User.objects.filter(email=EMAIL).update(
        verification_sent_at=timezone.now() - timedelta(minutes=6)
    )
    with django_capture_on_commit_callbacks(execute=True):
        client.post(reverse("accounts:verify_resend"), {"email": EMAIL})
    current = verification_path(mailoutbox[-1])
    assert len(mailoutbox) == 3 and prior != current
    assert client.post(prior, {"password": PASSWORD}).status_code == 400
    assert client.post(current, {"password": PASSWORD}).status_code == 302


def test_rolled_back_registration_does_not_notify(mailoutbox, django_capture_on_commit_callbacks):
    with (
        django_capture_on_commit_callbacks(execute=True),
        pytest.raises(ValueError),
        transaction.atomic(),
    ):
        services.register(EMAIL, PASSWORD)
        raise ValueError("discard")
    assert not User.objects.exists() and not mailoutbox


def test_csrf_and_login_redirects(client):
    user = verified_customer()
    services.provision_workspace(user)
    protected = Client(enforce_csrf_checks=True)
    url = reverse("accounts:register")
    assert protected.post(url, {"email": "new@example.invalid"}).status_code == 403
    token = protected.get(url).cookies["csrftoken"].value
    assert protected.post(url, {"csrfmiddlewaretoken": token}).status_code == 200
    login = reverse("accounts:login")
    response = client.post(
        login, {"username": EMAIL, "password": PASSWORD, "next": "https://external.invalid/"}
    )
    assert response.url == reverse("workspaces:home")
    assert protected.post(reverse("accounts:logout")).status_code == 403
    client.post(reverse("accounts:logout"))
    target = reverse("accounts:settings")
    assert (
        client.post(login, {"username": EMAIL, "password": PASSWORD, "next": target}).url == target
    )
    user.is_active = False
    user.save(update_fields=["is_active"])
    assert client.get(target).status_code == 302
    assert client.post(login, {"username": EMAIL, "password": PASSWORD}).status_code == 200


def test_recovery_links_are_canonical_and_single_use(
    client, mailoutbox, django_capture_on_commit_callbacks
):
    user = verified_customer()
    url = reverse("accounts:password_reset")
    with django_capture_on_commit_callbacks(execute=True):
        known = client.post(url, {"email": "BUYER@EXAMPLE.INVALID"})
        unknown = client.post(url, {"email": "other@example.invalid"})
    assert known.url == unknown.url == reverse("accounts:check_email")
    assert len(mailoutbox) == 1 and mailoutbox[0].to == [EMAIL]
    link = urlsplit(mailoutbox[0].body.splitlines()[2])
    assert link.netloc == "127.0.0.1:8000"
    confirmation = client.get(link.path)
    assert confirmation.status_code == 302
    assert "set-password" in confirmation.url
    assert client.get(confirmation.url).context["validlink"]
    with django_capture_on_commit_callbacks(execute=True):
        response = client.post(
            confirmation.url, {"new_password1": NEXT_PASSWORD, "new_password2": NEXT_PASSWORD}
        )
    assert response.url == reverse("accounts:password_reset_complete")
    assert "reset" in mailoutbox[-1].subject and len(mailoutbox) == 2
    user.refresh_from_db()
    assert user.check_password(NEXT_PASSWORD)
    assert not client.get(link.path).context["validlink"]


def test_expired_recovery_and_ineligible_customers(
    client, mailoutbox, django_capture_on_commit_callbacks, monkeypatch
):
    user = verified_customer()
    with django_capture_on_commit_callbacks(execute=True):
        client.post(reverse("accounts:password_reset"), {"email": EMAIL})
    path = urlsplit(mailoutbox[0].body.splitlines()[2]).path
    with monkeypatch.context() as patcher:
        patcher.setattr(
            default_token_generator,
            "_now",
            lambda: timezone.now().replace(tzinfo=None) + timedelta(hours=2),
        )
        assert not client.get(path).context["validlink"]
    user.is_active = False
    user.save(update_fields=["is_active"])
    assert not client.get(path).context["validlink"]
    User.objects.create_user("pending@example.invalid", PASSWORD)
    with django_capture_on_commit_callbacks(execute=True):
        for email in (EMAIL, "pending@example.invalid"):
            assert (
                client.post(reverse("accounts:password_reset"), {"email": email}).status_code == 302
            )
    assert len(mailoutbox) == 1


def test_settings_password_change_and_closure(
    client, mailoutbox, django_capture_on_commit_callbacks
):
    user = verified_customer()
    workspace = services.provision_workspace(user)
    client.force_login(user)
    second = Client()
    second.force_login(user)
    assert client.get(reverse("accounts:settings")).context["user"].verified_at
    response = client.post(
        reverse("accounts:settings"),
        {"first_name": "Buyer", "last_name": "Testing", "email": "other@example.invalid"},
    )
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.first_name == "Buyer" and user.email == EMAIL
    with django_capture_on_commit_callbacks(execute=True):
        response = client.post(
            reverse("accounts:password_change"),
            {
                "old_password": PASSWORD,
                "new_password1": NEXT_PASSWORD,
                "new_password2": NEXT_PASSWORD,
            },
        )
    assert response.url == reverse("accounts:password_change_done")
    assert SESSION_KEY in client.session
    assert second.get(reverse("workspaces:home")).status_code == 302
    assert client.post(reverse("accounts:close"), {"password": PASSWORD}).status_code == 200
    with django_capture_on_commit_callbacks(execute=True):
        assert client.post(reverse("accounts:close"), {"password": NEXT_PASSWORD}).url == reverse(
            "accounts:closed"
        )
    user.refresh_from_db()
    assert not user.is_active and user.closure_requested_at
    assert Workspace.objects.filter(pk=workspace.pk, owner=user).exists()
    assert SESSION_KEY not in client.session
    assert len(mailoutbox) == 2
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.filter(pk=user.pk).update(is_active=True)


def test_ip_and_identity_rate_limits(client, monkeypatch):
    monkeypatch.setitem(IdentityRateLimitMiddleware.limits, "accounts:login", 2)
    url = reverse("accounts:login")
    for _ in range(2):
        assert client.post(url, {"username": EMAIL, "password": "wrong"}).status_code == 200
    denied = client.post(
        url, {"username": EMAIL, "password": "wrong"}, HTTP_X_FORWARDED_FOR="192.0.2.5"
    )
    assert denied.status_code == 429 and denied.headers["Retry-After"] == "900"

    user = verified_customer()
    for i in range(13):
        assert (
            client.post(
                url, {"username": user.email, "password": "wrong"}, REMOTE_ADDR=f"192.0.2.{i + 10}"
            ).status_code
            == 200
        )
    denied = client.post(
        url, {"username": "BUYER@EXAMPLE.INVALID", "password": PASSWORD}, REMOTE_ADDR="192.0.2.40"
    )
    assert denied.status_code == 200 and SESSION_KEY not in client.session
