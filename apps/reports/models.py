from django.conf import settings
from django.db import models

from .policy import KINDS


class Report(models.Model):
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    analysis = models.ForeignKey("analytics.AnalyticalRun", on_delete=models.PROTECT)
    interpretation = models.ForeignKey(
        "interpretation.Interpretation", on_delete=models.PROTECT, null=True, blank=True
    )
    kind = models.CharField(max_length=12, choices=KINDS)
    signature = models.CharField(max_length=64, unique=True)
    pins = models.JSONField()
    document = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    (models.Q(kind="advanced") | models.Q(kind="diagnostic", interpretation=None))
                    & ~models.Q(document={})
                ),
                name="reports_valid_snapshot",
            )
        ]
        indexes = [models.Index(fields=["workspace", "actor", "-id"], name="reports_history")]

    def __str__(self):
        return self.get_kind_display()
