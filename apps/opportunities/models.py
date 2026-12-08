from uuid import uuid4

from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models
from django.utils import timezone


class Generation(models.Model):
    class State(models.TextChoices):
        QUEUED = "queued"
        RUNNING = "running"
        COMPLETE = "complete"
        FAILED = "failed"

    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    analysis = models.ForeignKey("analytics.AnalyticalRun", on_delete=models.PROTECT)
    signature = models.CharField(max_length=64, unique=True)
    pins = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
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
                name="opportunity_evidence_final",
            )
        ]

    def __str__(self):
        return f"Generation {self.pk}"


class Review(models.Model):
    class Status(models.TextChoices):
        NEW = "new"
        REVIEWED = "reviewed"
        DISMISSED = "dismissed"

    generation = models.ForeignKey(Generation, on_delete=models.PROTECT, related_name="reviews")
    finding = models.CharField(max_length=64)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    status = models.CharField(max_length=12, choices=Status)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["generation", "finding", "-id"], name="opportunity_reviews")
        ]

    def __str__(self):
        return f"Review {self.pk}"
