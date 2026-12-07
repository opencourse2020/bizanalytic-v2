from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.accounts.views import private_page
from apps.workspaces.access import require_workspace
from apps.workspaces.files import download_private_file

from . import forms, services
from .models import Dataset
from .parsing import ERRORS, IntakeError

State = services.State


def _version_redirect(workspace_id, dataset_id, number):
    return redirect(
        "ingestion:version", workspace_id=workspace_id, dataset_id=dataset_id, number=number
    )


@private_page
@login_required
@require_safe
def history(request, workspace_id):
    workspace = require_workspace(request.user, workspace_id)
    datasets = (
        Dataset.objects.filter(workspace=workspace, versions__isnull=False)
        .distinct()
        .order_by("-pk")
    )
    return render(
        request,
        "p5a_ingestion/history.html",
        {
            "workspace": workspace,
            "datasets": Paginator(datasets, 25).get_page(request.GET.get("page")),
        },
    )


@private_page
@login_required
@require_http_methods(["GET", "POST"])
def upload(request, workspace_id, dataset_id=None):
    workspace = require_workspace(request.user, workspace_id)
    dataset = (
        services.dataset_for(request.user, workspace_id, dataset_id)
        if dataset_id is not None
        else None
    )
    form_class = forms.UploadForm if dataset is None else forms.ReplacementForm
    form = form_class(request.POST, request.FILES) if request.method == "POST" else form_class()
    if getattr(request, "ingestion_limit_reached", False):
        return HttpResponse("Upload one file within the configured limit.", status=413)
    if request.method == "POST" and form.is_valid():
        try:
            version = services.upload(
                request.user,
                workspace_id,
                form.cleaned_data["source"],
                dataset.name if dataset else form.cleaned_data["name"],
                dataset_id,
            )
            return _version_redirect(workspace_id, version.dataset_id, version.number)
        except IntakeError as exc:
            form.add_error("source", ValidationError(str(exc), code=exc.code))
    return render(
        request,
        "p5a_ingestion/upload.html",
        {"workspace": workspace, "dataset": dataset, "form": form},
        status=400 if request.method == "POST" else 200,
    )


@private_page
@login_required
@require_safe
def dataset_detail(request, workspace_id, dataset_id):
    dataset = services.dataset_for(request.user, workspace_id, dataset_id)
    return render(
        request,
        "p5a_ingestion/dataset.html",
        {
            "workspace": dataset.workspace,
            "dataset": dataset,
            "versions": Paginator(dataset.versions.order_by("-number"), 25).get_page(
                request.GET.get("page")
            ),
        },
    )


def _render_version(request, version, *, form=None, field="", error="", status=200):
    context = {
        "workspace": version.dataset.workspace,
        "dataset": version.dataset,
        "version": version,
        "inspection": version.inspection,
        "validation": version.validation,
        "capabilities": version.capabilities,
        "failure": ERRORS.get(version.failure_code, ""),
        "action_error": error,
    }
    if version.inspection.get("worksheets") and version.state in (
        State.SELECT_SHEET,
        State.MAPPING,
    ):
        context["worksheet_form"] = forms.WorksheetForm(
            worksheets=version.inspection["worksheets"],
            initial={"worksheet": version.inspection["worksheet"]},
        )
    if version.state in (State.MAPPING, State.REVIEW, State.FAILED) and version.inspection.get(
        "headers"
    ):
        context["mapping_form"] = forms.MappingForm(version=version)
    if version.state == State.REVIEW and not version.validation.get("blocked"):
        context["finalize_form"] = forms.FinalizeForm(initial={"review_token": version.job_id})
    if field:
        context[field] = form
    return render(request, "p5a_ingestion/version.html", context, status=status)


@private_page
@login_required
@require_safe
def version_detail(request, workspace_id, dataset_id, number):
    return _render_version(
        request, services.version_for(request.user, workspace_id, dataset_id, number)
    )


@private_page
@login_required
@require_POST
def worksheet(request, workspace_id, dataset_id, number):
    version = services.version_for(request.user, workspace_id, dataset_id, number)
    form = forms.WorksheetForm(request.POST, worksheets=version.inspection.get("worksheets", []))
    if form.is_valid():
        try:
            services.select_sheet(
                request.user, workspace_id, dataset_id, number, form.cleaned_data["worksheet"]
            )
            return _version_redirect(workspace_id, dataset_id, number)
        except IntakeError as exc:
            form.add_error(None, ValidationError(str(exc), code=exc.code))
        except services.TransitionError as exc:
            form.add_error(None, str(exc))
    return _render_version(request, version, form=form, field="worksheet_form", status=400)


@private_page
@login_required
@require_POST
def mapping(request, workspace_id, dataset_id, number):
    version = services.version_for(request.user, workspace_id, dataset_id, number)
    if version.state not in (State.MAPPING, State.REVIEW, State.FAILED):
        return _render_version(
            request, version, error="This version cannot be remapped.", status=409
        )
    form = forms.MappingForm(request.POST, version=version)
    if form.is_valid():
        try:
            services.submit_mapping(
                request.user,
                workspace_id,
                dataset_id,
                number,
                form.cleaned_data["columns"],
                form.cleaned_data["options"],
                revision=form.cleaned_data["revision"],
            )
            return _version_redirect(workspace_id, dataset_id, number)
        except services.TransitionError as exc:
            return _render_version(request, version, error=str(exc), status=409)
    return _render_version(request, version, form=form, field="mapping_form", status=400)


@private_page
@login_required
@require_POST
def finalize(request, workspace_id, dataset_id, number):
    version = services.version_for(request.user, workspace_id, dataset_id, number)
    form = forms.FinalizeForm(request.POST)
    if not form.is_valid():
        return _render_version(request, version, form=form, field="finalize_form", status=400)
    try:
        services.finalize(
            request.user,
            workspace_id,
            dataset_id,
            number,
            accept_exclusions=form.cleaned_data["accept_exclusions"],
            review_token=form.cleaned_data["review_token"],
        )
    except services.TransitionError as exc:
        return _render_version(request, version, error=str(exc), status=409)
    return _version_redirect(workspace_id, dataset_id, number)


@private_page
@login_required
@require_POST
def retry(request, workspace_id, dataset_id, number):
    try:
        services.retry_validation(request.user, workspace_id, dataset_id, number)
    except services.TransitionError as exc:
        version = services.version_for(request.user, workspace_id, dataset_id, number)
        return _render_version(request, version, error=str(exc), status=409)
    return _version_redirect(workspace_id, dataset_id, number)


@private_page
@login_required
@require_POST
def reprocess(request, workspace_id, dataset_id, number):
    try:
        version = services.reprocess(request.user, workspace_id, dataset_id, number)
    except services.TransitionError as exc:
        version = services.version_for(request.user, workspace_id, dataset_id, number)
        return _render_version(request, version, error=str(exc), status=409)
    return _version_redirect(workspace_id, dataset_id, version.number)


@login_required
@require_safe
def source_file(request, workspace_id, dataset_id, number):
    version = services.version_for(request.user, workspace_id, dataset_id, number)
    return download_private_file(
        request.user, workspace_id=workspace_id, area="upload", storage_id=version.source.storage_id
    )
