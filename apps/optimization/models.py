from uuid import uuid4

from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models
from django.utils import timezone


class Scenario(models.Model):
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    analysis = models.ForeignKey("analytics.AnalyticalRun", on_delete=models.PROTECT)
    signature = models.CharField(max_length=64, unique=True)
    pins = models.JSONField()
    inputs = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Scenario version {self.pk}"


class Execution(models.Model):
    class State(models.TextChoices):
        QUEUED = "queued"
        RUNNING = "running"
        COMPLETE = "complete"
        FAILED = "failed"

    scenario = models.OneToOneField(Scenario, on_delete=models.PROTECT)
    state = models.CharField(max_length=12, choices=State, default=State.QUEUED)
    attempt = models.UUIDField(default=uuid4)
    queued_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True)
    finished_at = models.DateTimeField(null=True)
    failure = models.CharField(max_length=40, blank=True)
    evidence = models.JSONField(default=dict, encoder=DjangoJSONEncoder)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(state="complete", finished_at__isnull=False) & ~models.Q(evidence={})
                )
                | (~models.Q(state="complete") & models.Q(evidence={})),
                name="optimization_evidence_final",
            )
        ]

    def __str__(self):
        return f"Execution {self.pk}"


class ScenarioDraft(models.Model):
    """Mutable customer inputs for one owner's immutable screening execution."""

    screening = models.OneToOneField(Execution, on_delete=models.CASCADE)
    revision = models.PositiveIntegerField(default=0)
    cohorts = models.JSONField(default=dict)
    reviewed = models.JSONField(default=dict)

    def __str__(self):
        return f"Scenario draft for screening {self.screening_id}"
