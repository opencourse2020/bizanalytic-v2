import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class Service(models.TextChoices):
    FREIGHT = "freight", "Freight Advisory"
    ECOMMERCE = "ecommerce", "E-commerce Advisory"


class Status(models.TextChoices):
    NEW = "new", "New"
    QUALIFYING = "qualifying", "Qualification"
    DISCOVERY = "discovery", "Discovery"
    PROPOSAL = "proposal", "Proposal"
    ENGAGED = "engaged", "Engaged"
    CLOSED = "closed", "Closed without engagement"


class Lead(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.CharField(max_length=12, choices=Service)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    company = models.CharField(max_length=160, blank=True)
    details = models.TextField(blank=True)
    qualification_inputs = models.JSONField(default=dict)
    source = models.CharField(
        max_length=20, choices=[("public", "Public inquiry"), ("workspace", "Workspace inquiry")]
    )
    workspace = models.ForeignKey("workspaces.Workspace", null=True, on_delete=models.PROTECT)
    report = models.ForeignKey("reports.Report", null=True, on_delete=models.PROTECT)
    consent_at = models.DateTimeField(null=True)
    consent_scope = models.CharField(max_length=32, blank=True)
    status = models.CharField(max_length=16, choices=Status, default=Status.NEW)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT
    )
    follow_up_on = models.DateField(null=True, blank=True)
    revision = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    acknowledgement = models.CharField(max_length=12, default="pending")
    staff_notice = models.CharField(max_length=12, default="pending")

    class Meta:
        permissions = [("view_shared_context", "View consented advisory report metadata")]
        indexes = [models.Index(fields=["status", "follow_up_on"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(service__in=Service.values, status__in=Status.values),
                name="advisory_valid_classification",
            ),
            models.CheckConstraint(
                condition=Q(source="public", workspace__isnull=True)
                | Q(source="workspace", workspace__isnull=False),
                name="advisory_valid_source",
            ),
            models.CheckConstraint(
                condition=Q(report__isnull=True, consent_at__isnull=True, consent_scope="")
                | Q(
                    report__isnull=False,
                    workspace__isnull=False,
                    consent_at__isnull=False,
                    consent_scope="report-metadata-1",
                ),
                name="advisory_explicit_consent",
            ),
        ]

    def __str__(self):
        return f"{self.get_service_display()} inquiry {self.pk}"


class LeadEvent(models.Model):
    lead = models.ForeignKey(Lead, related_name="events", on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=16, choices=Status)
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, related_name="+", on_delete=models.PROTECT
    )
    follow_up_on = models.DateField(null=True)
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["created_at", "pk"]
        default_permissions = ()

    def __str__(self):
        return f"Advisory event {self.pk}"
