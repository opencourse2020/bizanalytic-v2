from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.analytics.views import private
from apps.optimization.services import analyses, source
from apps.reports.numbers import amount

from . import services
from .display import exact_case, finding_labels
from .forms import GenerateForm, ReviewForm


@private
@require_safe
def history(request, workspace):
    return render(
        request,
        "p5d/history.html",
        dict(
            workspace=workspace,
            jobs=Paginator(services.history(request.user, workspace.pk), 20).get_page(
                request.GET.get("page")
            ),
            analyses=Paginator(analyses(request.user, workspace.pk), 20).get_page(
                request.GET.get("analyses")
            ),
        ),
    )


@private
@require_http_methods(["GET", "POST"])
def start(request, workspace, analysis):
    run = source(request.user, workspace.pk, analysis)
    form = GenerateForm(
        request.POST if request.method == "POST" else None,
        executions=services.available(request.user, workspace.pk, analysis),
    )
    if form.is_valid():
        data = form.cleaned_data
        job = services.submit(
            request.user,
            workspace.pk,
            analysis,
            data["executions"],
            terms=data["terms"],
            service=data["service"],
            dependency=data["dependency"],
        )
        return redirect("opportunities:detail", workspace.pk, job.pk)
    return render(
        request,
        "p5d/start.html",
        dict(workspace=workspace, analysis=run, form=form),
        status=400 if form.errors else 200,
    )


@private
@require_safe
def detail(request, workspace, pk):
    job = get_object_or_404(services.history(request.user, workspace.pk).defer(None), pk=pk)
    page = Paginator(job.evidence.get("findings", []), 20).get_page(request.GET.get("page"))
    statuses = dict(
        job.reviews.order_by("finding", "-pk").distinct("finding").values_list("finding", "status")
    )
    page.object_list = [
        dict(
            f,
            status=statuses.get(f["id"], "new"),
            amount_display=amount(f["financial"]["amount"], f["amount_basis"], f["currency"]),
        )
        for f in page
    ]
    return render(request, "p5d/detail.html", dict(workspace=workspace, job=job, items=page))


def display(request, workspace, job, item, form=None):
    events = job.reviews.filter(finding=item["id"]).order_by("-pk")
    last = events.first()
    status = last.status if last else "new"
    return render(
        request,
        "p5d/finding.html",
        dict(
            workspace=workspace,
            job=job,
            item=item,
            presentation=finding_labels(job, item),
            case_navigation=exact_case(request.user, workspace.pk, job, item),
            status=status,
            events=events[:20],
            form=form or ReviewForm(initial={"status": status}),
        ),
        status=400 if form else 200,
    )


@private
@require_safe
def finding(request, workspace, pk, finding):
    return display(request, workspace, *services.completed(request.user, workspace.pk, pk, finding))


@private
@require_POST
def review(request, workspace, pk, finding):
    form = ReviewForm(request.POST)
    if form.is_valid():
        services.review(request.user, workspace.pk, pk, finding, form.cleaned_data["status"])
        return redirect("opportunities:finding", workspace.pk, pk, finding)
    return display(
        request, workspace, *services.completed(request.user, workspace.pk, pk, finding), form
    )
