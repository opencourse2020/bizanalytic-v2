import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.validators import validate_email

BASE_DIR = Path(__file__).resolve().parents[2]
DEBUG = False
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
TIME_ZONE = "UTC"
USE_TZ = True
LANGUAGE_CODE = "en-us"

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.core",
    "apps.accounts",
    "apps.workspaces",
    "apps.ingestion",
    "apps.analytics",
    "apps.optimization",
    "apps.opportunities",
    "apps.interpretation",
    "apps.reports",
    "apps.commerce",
    "apps.advisory",
]
MIDDLEWARE = [
    "apps.core.public.indexing_headers",
    "apps.accounts.middleware.protect_identity_links",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "apps.ingestion.middleware.IngestionUploadMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.accounts.limits.IdentityRateLimitMiddleware",
    "apps.commerce.middleware.SandboxEvidenceBoundary",
]
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "apps.core.public.site_context",
                "apps.workspaces.dashboard.navigation",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{name}"}
    for name in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "workspaces:home"
LOGOUT_REDIRECT_URL = "accounts:login"
PASSWORD_RESET_TIMEOUT = 60 * 60
IDENTITY_ORIGIN = "http://127.0.0.1:8000"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "bizanalytic_v2"),
        "USER": os.getenv("POSTGRES_USER", "bizanalytic_v2"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
        "HOST": os.getenv("POSTGRES_HOST", "127.0.0.1"),
        "PORT": os.getenv("POSTGRES_PORT", "55432"),
        "OPTIONS": {"connect_timeout": 5},
    }
}
CELERY_BROKER_URL = os.getenv(
    "CELERY_BROKER_URL", f"redis://127.0.0.1:{os.getenv('REDIS_PORT', '56379')}/0"
)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_IGNORE_RESULT = True
CELERY_WORKER_HIJACK_ROOT_LOGGER = False

INGESTION_LIMITS = {
    field: int(os.environ[env])
    for field, env in {
        "bytes": "INGESTION_MAX_BYTES",
        "rows": "INGESTION_MAX_ROWS",
        "columns": "INGESTION_MAX_COLUMNS",
        "sheets": "INGESTION_MAX_SHEETS",
        "archive_bytes": "INGESTION_MAX_ARCHIVE_BYTES",
    }.items()
    if env in os.environ
}
if any(value < 1 for value in INGESTION_LIMITS.values()):
    raise ImproperlyConfigured("Ingestion limits must be positive")

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = (BASE_DIR / os.getenv("STATIC_ROOT", "staticfiles")).resolve()
PRIVATE_ROOT = (BASE_DIR / os.getenv("PRIVATE_ROOT", ".runtime/private")).resolve()
for public in (STATIC_ROOT, *STATICFILES_DIRS, *(BASE_DIR / "apps").glob("*/static")):
    public_path = public.resolve()
    if PRIVATE_ROOT.is_relative_to(public_path) or public_path.is_relative_to(PRIVATE_ROOT):
        raise ImproperlyConfigured("Separate private and static storage roots")
MEDIA_ROOT = PRIVATE_ROOT / "uploads"
REPORT_ROOT = PRIVATE_ROOT / "reports"
REPORTS_VERIFY_ADVANCED = os.getenv("REPORTS_VERIFY_ADVANCED") == "1"
PROCESSING_ROOT = PRIVATE_ROOT / "tmp"
STORAGES = {
    "default": {"BACKEND": "apps.core.storage.PrivateStorage"},
    "reports": {
        "BACKEND": "apps.core.storage.PrivateStorage",
        "OPTIONS": {"location": REPORT_ROOT},
    },
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"safe": {"()": "apps.core.logging.SafeFormatter"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "safe"}},
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        name: {"handlers": ["console"], "level": "INFO", "propagate": False}
        for name in ("django", "django.server", "celery")
    },
}

PUBLIC_CANONICAL_ORIGIN = os.getenv("PUBLIC_CANONICAL_ORIGIN", "")
PUBLIC_CONTACT_EMAIL = os.getenv("PUBLIC_CONTACT_EMAIL", "")
PUBLIC_INDEXING_ENABLED = os.getenv("PUBLIC_INDEXING_ENABLED") == "1"

if PUBLIC_CONTACT_EMAIL:
    try:
        validate_email(PUBLIC_CONTACT_EMAIL)
    except ValidationError as exc:
        raise ImproperlyConfigured("Invalid PUBLIC_CONTACT_EMAIL") from exc

COMMERCE_SANDBOX = os.getenv("COMMERCE_SANDBOX") == "1"
STRIPE_TEST_SECRET = os.getenv("STRIPE_TEST_SECRET", "")
STRIPE_TEST_WEBHOOK_SECRET = os.getenv("STRIPE_TEST_WEBHOOK_SECRET", "")
COMMERCE_RETURN_ORIGIN = os.getenv("COMMERCE_RETURN_ORIGIN", "http://127.0.0.1:8000")
DIAGNOSTIC_ALLOWANCE = (
    int(os.environ["DIAGNOSTIC_ALLOWANCE"]) if os.getenv("DIAGNOSTIC_ALLOWANCE") else None
)
if DIAGNOSTIC_ALLOWANCE is not None and DIAGNOSTIC_ALLOWANCE < 0:
    raise ImproperlyConfigured("Invalid diagnostic allowance")
