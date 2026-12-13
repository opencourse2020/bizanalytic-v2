from django.core.exceptions import ImproperlyConfigured

from .base import DATABASES
from .local import *  # noqa: F403

if DATABASES["default"]["HOST"] not in ("127.0.0.1", "localhost", "::1"):
    raise ImproperlyConfigured("Use an isolated loopback PostgreSQL server for tests")

ENVIRONMENT = "test"
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
DEBUG = False
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = "memory://"
