from datetime import timedelta
from functools import partial
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core import signing
from django.core.mail import send_mail
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.workspaces.models import Workspace

from .models import User

VERIFICATION_MAX_AGE = 24 * 60 * 60
RESEND_COOLDOWN = timedelta(minutes=5)
VERIFICATION_SALT = "bizanalytic.identity.verify.v1"
# Revoked SECRET_KEY values must not validate outstanding verification links.
SIGNER = signing.TimestampSigner(salt=VERIFICATION_SALT, fallback_keys=[])
CUSTOMER_FIELDS = {
    "is_active": True,
    "is_staff": False,
    "is_superuser": False,
    "closure_requested_at__isnull": True,
}


def schedule_email(subject, body, recipient):
    # Support can issue a replacement after the cooldown if local delivery fails.
    transaction.on_commit(
        partial(send_mail, subject, body, settings.DEFAULT_FROM_EMAIL, [recipient]),
        robust=True,
    )


def send_verification(user):
    """Called with the account row locked or newly inserted inside an atomic block."""
    now = timezone.now()
    if user.verification_sent_at and now - user.verification_sent_at < RESEND_COOLDOWN:
        return
    user.verification_nonce = uuid4()
    user.verification_sent_at = now
    user.save(update_fields=["verification_nonce", "verification_sent_at"])
    token = SIGNER.sign_object({"id": user.pk, "nonce": user.verification_nonce.hex})
    path = reverse("accounts:verify", kwargs={"token": token})
    schedule_email(
        "Verify your BizAnalytic account",
        f"Open this link to verify your email. It expires in 24 hours.\n\n"
        f"{settings.IDENTITY_ORIGIN}{path}",
        user.email,
    )


@transaction.atomic
def register(email, password):
    # The unique canonical email and an insert savepoint resolve concurrent signups.
    # Hash both new and duplicate submissions to avoid an obvious timing signal.
    password_hash = make_password(password)
    user, created = User.objects.get_or_create(email=email, defaults={"password": password_hash})
    if created:
        send_verification(user)


@transaction.atomic
def resend(email):
    user = (
        User.objects.select_for_update()
        .filter(email=email, verified_at__isnull=True, **CUSTOMER_FIELDS)
        .first()
    )
    if user:
        send_verification(user)


def provision_workspace(owner):
    """Called inside the same transaction that verifies the account."""
    if not owner.verified_at or not owner.is_active or owner.is_staff or owner.is_superuser:
        raise ValueError("Workspace requires an active, verified customer")
    return Workspace.objects.get_or_create(owner=owner)[0]


def verification_claims(token):
    if len(token) > 1024:
        return None
    try:
        return SIGNER.unsign_object(token, max_age=VERIFICATION_MAX_AGE)
    except signing.BadSignature:
        return None


@transaction.atomic
def verify(token, password):
    claims = verification_claims(token)
    if claims is None:
        return False
    user = (
        User.objects.select_for_update()
        .filter(pk=claims["id"], verified_at__isnull=True, **CUSTOMER_FIELDS)
        .first()
    )
    if user is None or user.verification_nonce is None:
        return False
    if user.verification_nonce.hex != claims["nonce"] or not user.check_password(password):
        return False
    user.verified_at = timezone.now()
    user.verification_nonce = None
    user.save(update_fields=["verified_at", "verification_nonce"])
    provision_workspace(user)
    return True


@transaction.atomic
def request_closure(user_id, password):
    user = User.objects.select_for_update().filter(pk=user_id, **CUSTOMER_FIELDS).first()
    if user is None or not user.check_password(password):
        return False
    user.closure_requested_at = timezone.now()
    user.is_active = False
    user.verification_nonce = None
    user.save(update_fields=["closure_requested_at", "is_active", "verification_nonce"])
    schedule_email(
        "BizAnalytic account closure requested",
        "Sign-in has been disabled. Your request will be reviewed under the retention policy.",
        user.email,
    )
    return True
