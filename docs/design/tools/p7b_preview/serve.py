"""Serve the P7B customer pages for browser review.

Runs the real project with local settings and ROOT_URLCONF swapped for tests/p7b_urls.py, which
keeps every project route and adds /p7b-preview/dashboard/<state>/ fixture previews. Account,
workspace and dataset pages are the actual routes and need a database: point the POSTGRES_*
variables at an isolated, disposable PostgreSQL you created for review (never a shared or
another agent's database). Celery runs eagerly so uploads validate without Redis.

Run from the repository root (PowerShell):
    $env:POSTGRES_USER = "<review user>"; $env:POSTGRES_DB = "<review db>"
    $env:POSTGRES_PORT = "<review port>"; $env:POSTGRES_PASSWORD = ""
    uv run --locked python manage.py migrate
    uv run --locked python docs/design/tools/p7b_preview/serve.py 8850
Then open http://127.0.0.1:8850/account/register/ or /p7b-preview/dashboard/new/
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")
os.environ.setdefault("IDENTITY_EMAIL_CONSOLE", "1")
os.environ.setdefault("CELERY_TASK_ALWAYS_EAGER", "1")
os.environ.setdefault("DJANGO_DEBUG", "0")

import django  # noqa: E402
from django.conf import settings  # noqa: E402
from django.contrib.staticfiles.handlers import StaticFilesHandler  # noqa: E402
from django.core.servers.basehttp import run  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402

django.setup()
settings.ROOT_URLCONF = "tests.p7b_urls"

# Opt-in review workaround for P7B_BACKEND_HANDOFF.md H0, off by default. P4 sends
# `Referrer-Policy: no-referrer`, so browsers post `Origin: null` and Django's CSRF check returns 403
# on every identity and sign-out form. With P7B_HARNESS_REFERRER=same-origin the harness rewrites that
# response header, so the templates' POST flows can be reviewed. Results obtained this way must be
# reported as "actual routes and views, with a harness referrer-policy override".
OVERRIDE = os.environ.get("P7B_HARNESS_REFERRER", "")


def application():
    inner = StaticFilesHandler(get_wsgi_application())
    if not OVERRIDE:
        return inner

    def wrapped(environ, start_response):
        def start(status, headers, exc_info=None):
            headers = [
                (k, OVERRIDE if k.lower() == "referrer-policy" else v) for k, v in headers
            ]
            return start_response(status, headers, exc_info)

        return inner(environ, start)

    return wrapped


if __name__ == "__main__":
    port = sys.argv[1] if len(sys.argv) > 1 else "8850"
    print(f"P7B review harness on http://127.0.0.1:{port}/ (review only, not production routing)")
    if OVERRIDE:
        print(f"WARNING: Referrer-Policy rewritten to {OVERRIDE!r} (H0 review workaround)")
    run("127.0.0.1", int(port), application(), threading=True)
