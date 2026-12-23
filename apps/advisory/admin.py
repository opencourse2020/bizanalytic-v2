from django import forms
from django.conf import settings
from django.contrib import admin
from django.contrib.auth.backends import ModelBackend
from django.utils import timezone
from django.utils.html import format_html_join

from .models import Lead, Status
from .services import note_event, shared_context

NEXT = {
    Status.NEW: {Status.QUALIFYING, Status.CLOSED},
    Status.QUALIFYING: {Status.DISCOVERY, Status.CLOSED},
    Status.DISCOVERY: {Status.PROPOSAL, Status.CLOSED},
    Status.PROPOSAL: {Status.ENGAGED, Status.CLOSED},
    Status.ENGAGED: set(),
    Status.CLOSED: set(),
}


class WorkflowForm(forms.ModelForm):
    expected_revision = forms.IntegerField(widget=forms.HiddenInput)
    note = forms.CharField(
        required=False,
        max_length=2000,
        widget=forms.Textarea,
        label="Qualification, discovery or outcome note",
    )

    class Meta:
        model = Lead
        fields = ("assigned_to", "status", "follow_up_on")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial["expected_revision"] = self.instance.revision
        if "assigned_to" in self.fields:
            self.fields["assigned_to"].queryset = (
                ModelBackend()
                .with_perm("advisory.change_lead")
                .filter(is_active=True, is_staff=True)
            )

    def clean(self):
        data = super().clean()
        if data.get("expected_revision") != self.instance.revision:
            raise forms.ValidationError("This inquiry has changed. Reload before saving.")
        target = data.get("status")
        if target and target != self.instance.status:
            if target not in NEXT[self.instance.status]:
                self.add_error("status", "Choose the next stage or close this inquiry.")
            if not data.get("note"):
                self.add_error("note", "Record the reason for this stage change.")
        return data


class ActionFilter(admin.SimpleListFilter):
    title = "action queue"
    parameter_name = "queue"

    def lookups(self, request, model_admin):
        return (
            ("open", "Awaiting action"),
            ("due", "Follow-up due"),
            ("unassigned", "Unassigned and open"),
        )

    def queryset(self, request, qs):
        if self.value() not in ("open", "due", "unassigned"):
            return qs
        qs = qs.exclude(status__in=[Status.CLOSED, Status.ENGAGED])
        if self.value() == "due":
            return qs.filter(follow_up_on__lte=timezone.localdate())
        return qs.filter(assigned_to__isnull=True) if self.value() == "unassigned" else qs


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    form = WorkflowForm
    actions = None
    list_display = ("id", "service", "status", "assigned_to", "follow_up_on", "created_at")
    list_filter = (
        "service",
        "status",
        "created_at",
        ("assigned_to", admin.RelatedOnlyFieldListFilter),
        ActionFilter,
    )
    list_select_related = ("assigned_to",)
    readonly_fields = (
        "id",
        "service",
        "source",
        "name",
        "email",
        "company",
        "details",
        "qualification_inputs",
        "acknowledgement",
        "staff_notice",
        "created_at",
        "updated_at",
        "history_log",
        "consented_metadata",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return settings.ENVIRONMENT in ("local", "test") and super().has_view_permission(
            request, obj
        )

    def has_change_permission(self, request, obj=None):
        return settings.ENVIRONMENT in ("local", "test") and super().has_change_permission(
            request, obj
        )

    def get_fields(self, request, obj=None):
        fields = list(self.readonly_fields)
        if not request.user.has_perm("advisory.view_shared_context"):
            fields.remove("consented_metadata")
        fields.extend(["assigned_to", "status", "follow_up_on"])
        if self.has_change_permission(request, obj):
            fields.extend(["expected_revision", "note"])
        return fields

    def lookup_allowed(self, lookup, value, request=None):
        if lookup.split("__", 1)[0] in {
            "report",
            "report_id",
            "workspace",
            "workspace_id",
            "consent_at",
            "consent_scope",
        }:
            return False
        return super().lookup_allowed(lookup, value, request)

    def get_object(self, request, object_id, from_field=None):
        # Django wraps the change-form POST in an atomic transaction.
        obj = super().get_object(request, object_id, from_field)
        if obj and request.method == "POST":
            return Lead.objects.select_for_update().get(pk=obj.pk)
        return obj

    def save_model(self, request, obj, form, change):
        obj.revision += 1
        super().save_model(request, obj, form, change)
        note_event(obj, request.user, form.cleaned_data["note"])

    @admin.display(description="Shared report context")
    def consented_metadata(self, obj):
        return shared_context(obj) or "No report context shared."

    @admin.display(description="Lead history")
    def history_log(self, obj):
        return format_html_join(
            "",
            "<p>{} · {} · {} · Owner {} · Follow-up {} · {}</p>",
            (
                (
                    event.created_at,
                    event.actor_id or "Intake",
                    event.get_status_display(),
                    event.assignee_id or "Unassigned",
                    event.follow_up_on or "Unscheduled",
                    event.note,
                )
                for event in obj.events.all()
            ),
        )
