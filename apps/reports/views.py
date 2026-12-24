from django import forms
from django.core.paginator import Paginator
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.views.decorators.http import require_http_methods, require_safe
from django.views.decorators.vary import vary_on_headers
from reportlab.platypus.doctemplate import LayoutError

from apps.analytics.views import private
from apps.commerce.services import enabled as commercial_sandbox
from apps.interpretation.services import generations
from apps.opportunities.services import available
from apps.optimization.services import analyses, source

from . import services
from .pdf import make_pdf
from .policy import ADVANCED, DIAGNOSTIC, KINDS, require_access


class GenerateForm(forms.Form):
    kind = forms.ChoiceField(choices=KINDS)
    executions = forms.ModelMultipleChoiceField(queryset=None, required=False)
    generation = forms.ModelChoiceField(queryset=None, required=False)
    interpretation = forms.ModelChoiceField(queryset=None, required=False)

    def __init__(self, data, user, ws, analysis):
        super().__init__(data)
        try:
            require_access(ADVANCED)
        except Http404:
            self.fields["kind"].choices = [KINDS[0]]
            for field in ("executions", "generation", "interpretation"):
                del self.fields[field]
        else:
            self.fields["executions"].queryset = available(user, ws, analysis)
            self.fields["generation"].queryset = generations(user, ws, analysis)
            self.fields["interpretation"].queryset = services.completed_interpretations(
                user, ws, analysis
            )

    def clean(self):
        data = super().clean()
        chosen = data.get("interpretation")
        generation = data.get("generation")
        executions = sorted(job.pk for job in data.get("executions", ()))
        if len(executions) > 4:
            raise forms.ValidationError("Select at most four optimization executions.")
        if data.get("kind") == DIAGNOSTIC and (chosen or generation or executions):
            raise forms.ValidationError("Select the advanced report to include optional evidence.")
        expected = chosen or generation
        if chosen and generation and chosen.pins["generation"] != generation.pk:
            raise forms.ValidationError(
                "Use the opportunity evidence pinned to the interpretation."
            )
        if expected:
            pinned = [ref["execution"] for ref in expected.pins["executions"]]
            if executions and executions != pinned:
                raise forms.ValidationError(
                    "Use the optimization executions pinned to the selected evidence."
                )
            executions = pinned
        return data | dict(
            execution_ids=executions,
            generation_id=generation.pk if generation else None,
            interpretation_id=chosen.pk if chosen else None,
        )


@private
@require_safe
def history(request, workspace):
    runs = analyses(request.user, workspace.pk)
    if commercial_sandbox():
        runs = runs.none()
    return render(
        request,
        "p6b/history.html",
        dict(
            workspace=workspace,
            reports=Paginator(services.history(request.user, workspace.pk), 20).get_page(
                request.GET.get("page")
            ),
            analyses=Paginator(runs, 20).get_page(request.GET.get("analyses")),
        ),
    )


@private
@require_http_methods(["GET", "POST"])
def generate(request, workspace, analysis):
    args = request.user, workspace.pk, analysis
    run = source(*args)
    form = GenerateForm(request.POST if request.method == "POST" else None, *args)
    if form.is_valid():
        fields = ("kind", "execution_ids", "generation_id", "interpretation_id")
        try:
            report = services.generate(*args, **{key: form.cleaned_data[key] for key in fields})
        except ValueError:
            form.add_error(None, "The selected evidence could not be assembled into a report.")
        else:
            return redirect("reports:detail", workspace.pk, report.pk)
    return render(
        request,
        "p6b/generate.html",
        dict(workspace=workspace, analysis=run, form=form),
        status=400 if form.errors else 200,
    )


@private
@require_safe
def detail(request, workspace, pk):
    report = services.report_for(request.user, workspace.pk, pk)
    try:
        advisory_url = reverse(
            "advisory:inquiry", query={"service": "freight", "report": report.pk}
        )
    except NoReverseMatch:
        advisory_url = None
    return render(
        request,
        "p6b/detail.html",
        dict(
            workspace=workspace,
            document=report.document,
            presentation=report.document.get("presentation"),
            advisory_url=advisory_url,
            report_id=report.pk,
            download=report.kind == ADVANCED,
        ),
    )


@private
@require_safe
@vary_on_headers("Accept")
def download(request, workspace, pk):
    require_access(ADVANCED)
    report = services.report_for(request.user, workspace.pk, pk)
    if report.kind != ADVANCED:
        raise Http404
    try:
        stream = make_pdf(report.document)
    except (LayoutError, OSError, ValueError):
        message = "PDF temporarily unavailable. The web report remains available."
        url = reverse("reports:detail", args=[workspace.pk, report.pk])
        preferred = request.get_preferred_type(["text/plain", "text/html", "application/json"])
        if preferred == "text/html":
            return render(request, "p6b/pdf_unavailable.html", {"report_url": url}, status=503)
        if preferred == "application/json":
            return JsonResponse({"error": "pdf_unavailable", "report_url": url}, status=503)
        return HttpResponse(message, content_type="text/plain", status=503)
    response = FileResponse(
        stream,
        as_attachment=True,
        filename="logiflex-freight-report.pdf",
        content_type="application/pdf",
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response
