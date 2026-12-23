from django.core import signing
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from apps.accounts.limits import WINDOW_SECONDS, allow_attempt
from apps.workspaces.access import owned_workspaces

from . import services
from .forms import EcommerceForm, FreightForm
from .models import Service

FORMS = {Service.FREIGHT: FreightForm, Service.ECOMMERCE: EcommerceForm}


def limited(request):
    response = render(request, "429.html", status=429)
    response["Retry-After"] = str(WINDOW_SECONDS)
    return response


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def inquiry(request):
    service = request.GET.get("service")
    if len(request.GET.getlist("service")) != 1 or service not in FORMS:
        raise Http404
    post = request.method == "POST"
    if post and not allow_attempt(
        "advisory-peer", request.META.get("REMOTE_ADDR") or "unknown", 20
    ):
        return limited(request)
    workspace = owned_workspaces(request.user).first()
    initial = (
        {}
        if post
        else {
            "submission": services.new_submission(request, service),
            "report": request.GET.get("report") if workspace else None,
        }
    )
    form = FORMS[service](
        request.POST if post else None,
        files=request.FILES if post else None,
        workspace=workspace,
        initial=initial,
    )
    status = 400 if post else 200
    if post and form.is_valid():
        try:
            key = services.submission_id(request, service, form.cleaned_data["submission"])
        except signing.BadSignature:
            form.add_error(None, "This form has expired or changed. Open a new inquiry form.")
        else:
            if form.cleaned_data["email"] and not allow_attempt(
                "advisory-email", form.cleaned_data["email"].casefold(), 6
            ):
                return limited(request)
            try:
                services.submit(request, service, form, key)
            except services.SubmissionConflict:
                form.add_error(
                    None,
                    "This form was already submitted. Open a new inquiry for different details.",
                )
                status = 409
            except Http404:
                form.add_error(
                    "report",
                    "This report is unavailable for sharing. Choose another report or submit without sharing.",
                )
            else:
                return redirect("advisory:received")
    return render(
        request,
        "p8b_advisory/inquiry.html",
        {"form": form, "service": service, "service_label": Service(service).label},
        status=status,
    )


@never_cache
@require_safe
def received(request):
    return render(request, "p8b_advisory/received.html")
