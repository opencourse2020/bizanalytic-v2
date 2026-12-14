"""P7B review harness URLconf: the project's real routes plus fixture previews of each dashboard
state. Test and local review only; settings never reference it.

    /p7b-preview/dashboard/<state>/   p4_workspaces/home.html with tests/p7b_states.py context

Every preview value is synthetic. Real account, workspace and dataset pages are served by the
project's own URLconf below, unchanged.
"""

from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.urls import path
from django.views.decorators.http import require_safe

from config import urls as project_urls

from .p7b_states import STATES, context


@require_safe
def dashboard_preview(request, state):
    if settings.ENVIRONMENT not in ("local", "test") or state not in STATES:
        raise Http404
    return render(request, "p4_workspaces/home.html", context(state))


urlpatterns = [
    path("p7b-preview/dashboard/<slug:state>/", dashboard_preview, name="p7b_preview"),
    *project_urls.urlpatterns,
]
