from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.http import require_safe

from apps.accounts.views import private_page

from .access import require_workspace
from .dashboard import dashboard


@private_page
@login_required
@require_safe
def home(request, workspace_id=None):
    workspace = require_workspace(request.user, workspace_id)
    request.dashboard_workspace = workspace
    return render(
        request,
        "p4_workspaces/home.html",
        {"workspace": workspace, "dashboard": dashboard(request.user, workspace)},
    )
