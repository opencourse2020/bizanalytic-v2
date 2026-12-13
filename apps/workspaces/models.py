from django.conf import settings
from django.db import models


class Workspace(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="workspace"
    )
    name = models.CharField(max_length=120, default="My workspace")
    status = models.CharField(max_length=12, choices=Status, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=("active", "suspended")),
                name="workspaces_valid_status",
            ),
        ]

    def __str__(self):
        return self.name
