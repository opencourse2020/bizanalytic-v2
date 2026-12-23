from functools import partial
from uuid import UUID, uuid4

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.db import transaction
from django.http import Http404
from django.utils import timezone

from apps.reports.services import report_for
from apps.workspaces.access import owned_workspaces

from .models import Lead, LeadEvent


def form_salt(request, service):
    binding = request.session.get("advisory_binding")
    if not binding:
        binding = uuid4().hex
        request.session["advisory_binding"] = binding
    return f"advisory.inquiry.1.{binding}.{request.user.pk}.{service}"


def new_submission(request, service):
    return signing.dumps(uuid4().hex, salt=form_salt(request, service))


def submission_id(request, service, token):
    return UUID(signing.loads(token, salt=form_salt(request, service), max_age=3600))


def note_event(lead, actor=None, note=""):
    LeadEvent.objects.create(
        lead=lead,
        actor=actor,
        status=lead.status,
        assignee_id=lead.assigned_to_id,
        follow_up_on=lead.follow_up_on,
        note=note,
    )


def notify(lead_id):
    lead = Lead.objects.get(pk=lead_id)
    recipient = getattr(settings, "ADVISORY_STAFF_EMAIL", "advisory-queue@example.invalid")
    messages = (
        (
            "acknowledgement",
            lead.email,
            "Advisory inquiry received",
            "Thank you for contacting BizAnalytic. Your inquiry has been received for human review.",
        ),
        (
            "staff_notice",
            recipient,
            "Advisory inquiry awaiting review",
            f"A {lead.get_service_display()} inquiry is awaiting review. Sign in to the authorized advisory queue.",
        ),
    )
    for field, address, subject, body in messages:
        pending = Lead.objects.filter(pk=lead.pk, **{field: "pending"})
        # Claim before sending. Ambiguous delivery must be reviewed, never automatically resent.
        if not pending.update(**{field: "sending"}):
            continue
        state = "disabled"
        if (
            settings.ENVIRONMENT in ("local", "test")
            and settings.EMAIL_BACKEND == "django.core.mail.backends.locmem.EmailBackend"
            and address
        ):
            try:
                state = (
                    "sent"
                    if send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [address]) == 1
                    else "failed"
                )
            except Exception:
                state = "failed"
        Lead.objects.filter(pk=lead.pk).update(**{field: state})


class SubmissionConflict(Exception):
    pass


@transaction.atomic
def submit(request, service, form, key):
    data = form.cleaned_data
    workspace = owned_workspaces(request.user).select_for_update(of=("self",)).first()
    report = None
    if data.get("share_report"):
        if workspace is None:
            raise Http404
        report = report_for(request.user, workspace.pk, data["report"])
    values = dict(
        service=service,
        name=data["name"],
        email=data["email"],
        company=data["company"],
        details=data["details"],
        qualification_inputs={field: data[field] for field in form.inputs},
        workspace=workspace,
        source="workspace" if workspace else "public",
        report=report,
        consent_scope="report-metadata-1" if report else "",
    )
    lead, created = Lead.objects.get_or_create(
        pk=key, defaults={**values, "consent_at": timezone.now() if report else None}
    )
    if created:
        note_event(lead)
        transaction.on_commit(partial(notify, lead.pk), robust=True)
    elif any(getattr(lead, field) != value for field, value in values.items()):
        raise SubmissionConflict
    return lead


def shared_context(lead):
    if not lead.report_id or not lead.consent_at or lead.consent_scope != "report-metadata-1":
        return ""
    try:
        report = report_for(lead.workspace.owner, lead.workspace_id, lead.report_id)
    except Http404:
        return "Unavailable under the current report access policy."
    return (
        f"Report {report.pk} · {report.get_kind_display()} · {report.created_at.date().isoformat()}"
    )
