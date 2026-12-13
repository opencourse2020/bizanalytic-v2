"""Serve the P7A public pages through the routed harness, for browser review only.

Runs the real project (test settings, real accounts routes and views) with ROOT_URLCONF swapped
for tests/p7a_urls.py, which adds the proposed public routes from
docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md. It is a review harness, not routing: settings never
point at it, and production routes come from Codex's adapter.

Anonymous public pages need no database. Pages that query it (sign-in, registration) will fail
here unless a local test database is configured; that is expected.

Run from the repository root:
    $env:DJANGO_SETTINGS_MODULE = "config.settings.test"
    uv run --locked python docs/design/tools/p7a_preview/serve.py 8843
Then open http://127.0.0.1:8843/
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")

import django  # noqa: E402
from django.conf import settings  # noqa: E402
from django.contrib.staticfiles.handlers import StaticFilesHandler  # noqa: E402
from django.core.servers.basehttp import run  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402

django.setup()
settings.ROOT_URLCONF = "tests.p7a_urls"

if __name__ == "__main__":
    port = sys.argv[1] if len(sys.argv) > 1 else "8843"
    # Plain WSGI server: no migration check, so anonymous pages need no database. The static
    # handler serves /static/ with DEBUG off, like runserver --insecure.
    print(f"P7A harness on http://127.0.0.1:{port}/ (review only, not production routing)")
    run("127.0.0.1", int(port), StaticFilesHandler(get_wsgi_application()), threading=True)
