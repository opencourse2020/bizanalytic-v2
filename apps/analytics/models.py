from uuid import uuid4

from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models
from django.utils import timezone


class AnalyticalRun(models.Model):
    class State(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Processing"
        COMPLETE = "complete", "Complete"
        FAILED = "failed", "Failed"

    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    version = models.ForeignKey("ingestion.DatasetVersion", on_delete=models.PROTECT)
    signature = models.CharField(max_length=64, unique=True)
    context = models.JSONField()
    state = models.CharField(max_length=12, choices=State, default=State.QUEUED)
    attempt = models.UUIDField(default=uuid4)
    created_at = models.DateTimeField(auto_now_add=True)
    queued_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True)
    finished_at = models.DateTimeField(null=True)
    failure_code = models.CharField(max_length=32, blank=True)
    evidence = models.JSONField(encoder=DjangoJSONEncoder, default=dict)

    class Meta:
        indexes = [models.Index(fields=["workspace", "-id"], name="analytics_history")]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(state="complete", finished_at__isnull=False) & ~models.Q(evidence={})
                    | (~models.Q(state="complete") & models.Q(evidence={}))
                ),
                name="analytics_complete_evidence",
            ),
        ]

    def __str__(self):
        return f"Analytical run {self.pk}"
