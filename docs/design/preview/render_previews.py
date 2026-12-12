"""Render the P3 prototype templates to static HTML for design review.

Standalone: configures a minimal template engine and never imports the project's
settings, models, URLs or database. Synthetic prototype pages stay out of
production routing (CLAUDE.md, contract v1).

P7A: the public marketing pages are production templates now (templates/public/) and are
browsed through the routed harness instead: docs/design/tools/p7a_preview/serve.py.
The empty URLconf below lets shared components resolve {% url ... as %} to nothing here.

Run from the repository root with any Python that has Django installed, for example:
    uv run python docs/design/preview/render_previews.py
Then serve the repository root and open the previews:
    python -m http.server 8842 --bind 127.0.0.1
    http://127.0.0.1:8842/docs/design/preview/homepage.html
"""
import shutil
from pathlib import Path

import django
from django.conf import settings

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[2]

settings.configure(
    TEMPLATES=[{
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [str(PROJECT / "templates")],
        "APP_DIRS": False,
        # No "builtins": each template must {% load static %} itself, exactly as in the real app.
    }],
    # Relative so the rendered pages load the copy of static/ made below.
    STATIC_URL="static/",
    ROOT_URLCONF=__name__,
    INSTALLED_APPS=[],
)
django.setup()

from django.template.loader import get_template  # noqa: E402  (needs settings first)

urlpatterns = []  # no routes: named links in shared components render as absent

PAGES = {
    "dashboard.html": "dashboard/dashboard_prototype.html",
    "report.html": "reports/report_prototype.html",
    "allocation.html": "optimization/allocation_prototype.html",
    "ingestion.html": "ingestion/upload_wizard_prototype.html",
    "opportunities.html": "opportunities/opportunity_list_prototype.html",
    "advisory.html": "advisory/advisory_inquiry_prototype.html",
    "auth.html": "prototypes/auth_pattern_prototype.html",
    "account-settings.html": "prototypes/account_settings_prototype.html",
    "error-400.html": "400.html",
    "error-403.html": "403.html",
    "error-404.html": "404.html",
    "error-500.html": "500.html",
    "home.html": "core/home.html",
}


def main():
    static_copy = OUT / "static"
    if static_copy.exists():
        shutil.rmtree(static_copy)
    shutil.copytree(PROJECT / "static", static_copy)
    for out_name, template_name in PAGES.items():
        # Empty context on purpose: the root error pages must not need any (contract v1).
        html = get_template(template_name).render({})
        (OUT / out_name).write_text(html, encoding="utf-8")
        print("wrote", out_name)


if __name__ == "__main__":
    main()
