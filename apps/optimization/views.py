import json

from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.analytics.views import private
from apps.reports.numbers import amount

from . import services, wizard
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
    currency = job.scenario.pins["context"]["options"]["currency"]
    try:
        page, group_rows = wizard.group_page(groups, request.GET, currency)
    except Invalid:
        return render(
            request,
            "p5c/guided.html",
            {"workspace": workspace, "error": "Invalid group page or size."},
            status=400,
        )
    navigation = None
    if "generation" in request.GET or "finding" in request.GET:
        from apps.opportunities.display import exact_case
        from apps.opportunities.services import completed

        try:
            generation_pk = int(request.GET.get("generation", ""))
        except ValueError as exc:
            raise Http404 from exc
        generation, finding = completed(
            request.user, workspace.pk, generation_pk, request.GET.get("finding", "")
        )
        navigation = exact_case(request.user, workspace.pk, generation, finding)
        if not navigation or navigation["execution"] != pk:
            raise Http404
    case_rows = [
        dict(
            index=index,
            percent_display=amount(r["percent"], "percent")
            if r.get("percent") is not None
            else "Undefined",
            baseline_display=amount(r["baseline"].get("cost"), currency=currency),
            modeled_display=amount((r.get("optimized") or {}).get("cost"), currency=currency),
            difference_display=amount(r.get("difference"), currency=currency),
        )
        for index, r in enumerate(evidence.get("results", []))
    ]
    return render(
        request,
        "p5c/detail.html",
        {
            "workspace": workspace,
            "job": job,
            "input_json": json.dumps(job.scenario.inputs, indent=2),
            "evidence": evidence,
            "groups": page,
            "group_rows": group_rows,
            "guided_url": reverse("optimization:guided", args=[workspace.pk, job.pk])
            if job.state == "complete" and not job.scenario.inputs
            else None,
            "case_rows": case_rows,
            "historical_gross_display": amount(
                evidence.get("screening", {}).get("historical_gross"), currency=currency
            ),
            "case_navigation": navigation,
        },
    )
