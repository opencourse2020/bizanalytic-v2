import os

from django.core.management.utils import get_random_secret_key

from .base import *  # noqa: F403

ENVIRONMENT = "local"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or get_random_secret_key()
DEBUG = os.getenv("DJANGO_DEBUG", "1") == "1"
if os.getenv("IDENTITY_EMAIL_CONSOLE") == "1":
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
CELERY_TASK_ALWAYS_EAGER = os.getenv("CELERY_TASK_ALWAYS_EAGER") == "1"
