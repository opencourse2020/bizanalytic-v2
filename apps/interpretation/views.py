from django import forms
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from apps.analytics.views import private
from apps.opportunities.services import available
from apps.optimization.services import analyses, source

from . import services


class RequestForm(forms.Form):
    executions = forms.ModelMultipleChoiceField(queryset=None, required=False)
    generation = forms.ModelChoiceField(queryset=None, required=False)
    confirm = forms.BooleanField(
        label="I confirm these sources and their limitations for interpretation"
    )

    def __init__(self, data, user, ws, analysis):
        super().__init__(data)
        self.fields["executions"].queryset = available(user, ws, analysis)
        self.fields["generation"].queryset = services.generations(user, ws, analysis)

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        ids = sorted(j.pk for j in data["executions"])
        g = data["generation"]
        if len(ids) > 4 or (g and ids != [r["execution"] for r in g.pins["executions"]]):
            raise forms.ValidationError("Select up to four runs matching the generation exactly.")
        return dict(selected=ids, generation=g.pk if g else None)


@private
@require_safe
def history(request, workspace):
    def page(q, key):
        return Paginator(q, 20).get_page(request.GET.get(key))

    return render(
        request,
        "p6a/history.html",
        dict(
            workspace=workspace,
            jobs=page(services.history(request.user, workspace.pk), "page"),
            analyses=page(analyses(request.user, workspace.pk), "analyses"),
        ),
    )


@private
@require_http_methods(["GET", "POST"])
def start(request, workspace, analysis):
    args = request.user, workspace.pk, analysis
    run = source(*args)
    form = RequestForm(request.POST if request.method == "POST" else None, *args)
    if form.is_valid():
        job = services.submit(*args, **form.cleaned_data)
        return redirect("interpretation:detail", workspace.pk, job.pk)
    return render(
        request,
        "p6a/start.html",
        dict(workspace=workspace, run=run, form=form),
        status=400 if form.errors else 200,
    )


@private
@require_safe
def detail(request, workspace, pk):
    job = get_object_or_404(services.history(request.user, workspace.pk).defer(None), pk=pk)
    evidence = job.evidence
    summary = {}
    facts = []
    if evidence:
        projection = evidence["projection"]
        summary = {
            "origin": evidence["origin"],
            "reason": evidence["reason"],
            "projection": {
                key: projection[key] for key in ("selected", "omitted", "monthly_groups")
            },
            "output": {"sections": evidence["output"]["sections"]},
        }
        fields = (
            "ref",
            "metric",
            "status",
            "classification",
            "basis",
            "strength",
            "priority",
            "proof",
            "value",
            "currency",
            "unit",
            "period",
            "scope",
            "limitation",
        )
        facts = [{key: fact.get(key) for key in fields} for fact in projection["facts"]]
    public_job = {
        "label": str(job),
        "state": job.state,
        "analysis_id": job.analysis_id,
        "failure": job.failure,
        "evidence": summary,
    }
    return render(
        request, "p6a/detail.html", dict(workspace=workspace, job=public_job, facts=facts)
    )
