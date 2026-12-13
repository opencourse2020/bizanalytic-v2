import os
import re
from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403


def required(key):
    value = os.getenv(key, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Missing {key}")
    return value


SECRET_KEY = required("DJANGO_SECRET_KEY")
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith("django-insecure-"):
    raise ImproperlyConfigured("Weak DJANGO_SECRET_KEY")
ALLOWED_HOSTS = [host.strip() for host in required("DJANGO_ALLOWED_HOSTS").split(",")]
if any(not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*", host) for host in ALLOWED_HOSTS):
    raise ImproperlyConfigured("Explicit hostnames required")
CSRF_TRUSTED_ORIGINS = [f"https://{host}" for host in ALLOWED_HOSTS]
IDENTITY_ORIGIN = CSRF_TRUSTED_ORIGINS[0]
for key in ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_HOST", "POSTGRES_PORT"):
    required(key)
for key in ("PRIVATE_ROOT", "STATIC_ROOT"):
    if not Path(required(key)).is_absolute():
        raise ImproperlyConfigured(f"Absolute {key} required")
broker = urlsplit(required("CELERY_BROKER_URL"))
if broker.scheme not in ("redis", "rediss") or not broker.hostname:
    raise ImproperlyConfigured("Redis broker required")

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600
if os.getenv("TRUST_PROXY_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
