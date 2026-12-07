import json

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.analytics.views import private

from . import services
from .forms import ScenarioForm
from .inputs import Invalid


@private
@require_safe
def history(request, workspace):
    jobs = services.history(request.user, workspace.pk).select_related("scenario")
    runs = services.analyses(request.user, workspace.pk)
    return render(
        request,
        "p5c/history.html",
        {
            "workspace": workspace,
            "jobs": Paginator(jobs, 20).get_page(request.GET.get("page")),
            "analyses": Paginator(runs, 20).get_page(request.GET.get("analyses")),
        },
    )


@private
@require_POST
def readiness(request, workspace, analysis):
    job = services.submit(request.user, workspace.pk, analysis)
    return redirect("optimization:detail", workspace.pk, job.pk)


@private
@require_http_methods(["GET", "POST"])
def create(request, workspace, analysis):
    run = services.source(request.user, workspace.pk, analysis)
    form = ScenarioForm(request.POST if request.method == "POST" else None, analysis=run)
    review = False
    if form.is_valid():
        digest = form.digest()
        if request.POST.get("action") == "submit":
            if form.cleaned_data["revision"] != digest or not form.cleaned_data["confirm"]:
                form.add_error(None, "Review the current inputs and confirm before submission.")
            else:
                try:
                    job = services.submit(
                        request.user,
                        workspace.pk,
                        analysis,
                        form.cleaned_data["configuration"],
                        confirmed=True,
                    )
                except Invalid as exc:
                    form.add_error(None, str(exc))
                else:
                    return redirect("optimization:detail", workspace.pk, job.pk)
        else:
            review = True
            form = ScenarioForm(
                initial={"revision": digest, "configuration": request.POST["configuration"]},
                analysis=run,
            )
    return render(
        request,
        "p5c/create.html",
        {"workspace": workspace, "analysis": run, "form": form, "review": review},
        status=400 if form.errors else 200,
    )


@private
@require_safe
def detail(request, workspace, pk):
    job = get_object_or_404(
        services.history(request.user, workspace.pk).defer(None).select_related("scenario"), pk=pk
    )
    evidence = job.evidence
    groups = evidence.get("screening", {}).get("groups", {})
    return render(
        request,
        "p5c/detail.html",
        {
            "workspace": workspace,
            "job": job,
            "input_json": json.dumps(job.scenario.inputs, indent=2),
            "evidence": evidence,
            "groups": Paginator(sorted(groups.items()), 20).get_page(request.GET.get("page")),
        },
    )
