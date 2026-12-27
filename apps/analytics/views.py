from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe
from django.views.decorators.vary import vary_on_headers

from apps.commerce import services as commerce
from apps.ingestion.models import DatasetVersion
from apps.ingestion.services import version_for
from apps.workspaces.access import private_tools_available, require_workspace

from . import services
from .forms import RunForm


def private(view):
    @never_cache
    @login_required
    @wraps(view)
    def authorized(request, workspace_id, **kwargs):
        if not private_tools_available():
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
    commercial = commerce.enabled()
    access = {}
    if commercial:
        from apps.reports.services import history as reports_for

        visible = reports_for(request.user, workspace.pk).filter(analysis__version=version)
        access = {
            "remaining_diagnostics": commerce.remaining(request.user, workspace.pk),
            "reports": [
                {"kind": kind, "url": reverse("reports:detail", args=[workspace.pk, pk])}
                for pk, kind in visible.values_list("pk", "kind")
            ],
        }
    return render(
        request,
        "p5b/start.html",
        {
            "workspace": workspace,
            "version": version,
            "form": form,
            "commercial_mode": commercial,
            "commercial_access": access,
        },
        status=400 if request.method == "POST" else 200,
    )


@private
@require_safe
@vary_on_headers("Accept")
def detail(request, workspace, run_id):
    runs = services.history(request.user, workspace.pk)
    run = get_object_or_404(runs, pk=run_id)
    commercial = commerce.enabled()
    if commercial and request.get_preferred_type(["application/json", "text/html"]) != "text/html":
        if run.state == services.State.COMPLETE:
            return redirect("commerce:offer", workspace.pk, run.pk)
        return JsonResponse({"analysis": run.pk, "state": run.state})
    result = {}
    if not commercial and run.state == services.State.COMPLETE:
        result = runs.values("evidence__scalars", "evidence__limitations").get(pk=run_id)
    return render(
        request,
        "p5b/detail.html",
        {
            "workspace": workspace,
            "run": run,
            "commercial_mode": commercial,
            "retry_available": services.retry_available(run),
            "next_url": reverse("commerce:offer", args=[workspace.pk, run.pk])
            if commercial and run.state == services.State.COMPLETE
            else None,
            "metrics": result.get("evidence__scalars", {}),
            "limitations": result.get("evidence__limitations", []),
        },
    )
