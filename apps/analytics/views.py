from functools import wraps

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from apps.commerce.services import enabled as commercial_sandbox
from apps.ingestion.models import DatasetVersion
from apps.ingestion.services import version_for
from apps.workspaces.access import require_workspace

from . import services
from .forms import RunForm


def private(view):
    @never_cache
    @login_required
    @wraps(view)
    def authorized(request, workspace_id, **kwargs):
        if settings.ENVIRONMENT not in ("local", "test"):
            raise Http404
        workspace = require_workspace(request.user, workspace_id)
        return view(request, workspace, **kwargs)

    return authorized


@private
@require_safe
def history(request, workspace):
    runs = services.history(request.user, workspace.pk)
    ready = (
        DatasetVersion.objects.filter(dataset__workspace=workspace, state="ready")
        .order_by("-pk")
        .only("dataset_id", "number")
    )
    return render(
        request,
        "p5b/history.html",
        {
            "workspace": workspace,
            "runs": Paginator(runs, 25).get_page(request.GET.get("page")),
            "versions": Paginator(ready, 25).get_page(request.GET.get("versions")),
        },
    )


@private
@require_http_methods(["GET", "HEAD", "POST"])
def start(request, workspace, dataset_id, number):
    version = version_for(request.user, workspace.pk, dataset_id, number)
    services.snapshot(version)
    form = RunForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        run = services.start(request.user, workspace.pk, dataset_id, number)
        return redirect("analytics:detail", workspace.pk, run.pk)
    return render(
        request,
        "p5b/start.html",
        {"workspace": workspace, "version": version, "form": form},
        status=400 if request.method == "POST" else 200,
    )


@private
@require_safe
def detail(request, workspace, run_id):
    runs = services.history(request.user, workspace.pk)
    run = get_object_or_404(runs, pk=run_id)
    if commercial_sandbox():
        if run.state == services.State.COMPLETE:
            return redirect("commerce:offer", workspace.pk, run.pk)
        return JsonResponse({"analysis": run.pk, "state": run.state})
    result = {}
    if run.state == services.State.COMPLETE:
        result = runs.values("evidence__scalars", "evidence__limitations").get(pk=run_id)
    return render(
        request,
        "p5b/detail.html",
        {
            "workspace": workspace,
            "run": run,
            "metrics": result.get("evidence__scalars", {}),
            "limitations": result.get("evidence__limitations", []),
        },
    )
