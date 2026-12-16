from uuid import uuid4

from django.db import models
from django.db.models import Q

PROTECT = models.PROTECT


class Offer(models.Model):
    """Only sandbox offers are configurable in P8A."""

    price = models.CharField(max_length=100, unique=True)
    currency = models.CharField(max_length=3)
    minor_units = models.PositiveBigIntegerField()
    active = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["active"], condition=Q(active=True), name="one_active_offer"
            ),
            models.CheckConstraint(condition=Q(minor_units__gt=0), name="positive_offer_amount"),
            models.CheckConstraint(
                condition=Q(currency__regex=r"^[a-z]{3}$"), name="offer_iso_code_shape"
            ),
        ]

    def __str__(self):
        return self.price


class Purchase(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=PROTECT)
    version = models.OneToOneField("ingestion.DatasetVersion", on_delete=PROTECT)
    analysis = models.ForeignKey("analytics.AnalyticalRun", on_delete=PROTECT)
    interpretation = models.ForeignKey(
        "interpretation.Interpretation", null=True, on_delete=PROTECT
    )
    price = models.CharField(max_length=100)
    currency = models.CharField(max_length=3)
    minor_units = models.PositiveBigIntegerField()
    # A verified intent is the single advanced-report grant for this purchase.
    paid_intent = models.CharField(max_length=255, unique=True, null=True, blank=True)
    report = models.OneToOneField("reports.Report", null=True, on_delete=PROTECT)
    fulfillment_failed = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(minor_units__gt=0), name="positive_purchase_amount"),
            models.CheckConstraint(
                condition=Q(report=None) | Q(paid_intent__isnull=False), name="paid_before_delivery"
            ),
        ]

    def __str__(self):
        return f"Purchase {self.pk}"


class Attempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    purchase = models.ForeignKey(Purchase, on_delete=PROTECT, related_name="attempts")
    created = models.DateTimeField(auto_now_add=True)
    session = models.CharField(max_length=255, null=True, unique=True, blank=True)
    state = models.CharField(max_length=12, default="initiated")

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    state__in=["initiated", "open", "pending", "failed", "expired", "paid"]
                ),
                name="valid_attempt_state",
            ),
            models.UniqueConstraint(
                fields=["purchase"],
                condition=Q(state__in=["initiated", "open", "pending"]),
                name="one_open_checkout",
            ),
        ]

    def __str__(self):
        return f"Attempt {self.pk}"


class Receipt(models.Model):
    event = models.CharField(max_length=255, primary_key=True)
    kind = models.CharField(max_length=80)
    reference = models.CharField(max_length=255)
    intent = models.CharField(max_length=255, blank=True, db_index=True)
    provider_status = models.CharField(max_length=80, blank=True)
    received = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.kind


class DiagnosticUse(models.Model):
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=PROTECT)
    version = models.OneToOneField("ingestion.DatasetVersion", on_delete=PROTECT)
    report = models.OneToOneField("reports.Report", on_delete=PROTECT)

    def __str__(self):
        return f"Diagnostic {self.report_id}"


class Delivery(models.Model):
    """Analysis pins its actor, workspace and immutable source version."""

    analysis = models.ForeignKey("analytics.AnalyticalRun", on_delete=PROTECT)
    kind = models.CharField(max_length=12)
    state = models.CharField(max_length=12, default="queued")
    attempt = models.UUIDField(default=uuid4)
    updated = models.DateTimeField(auto_now=True)
    failure = models.CharField(max_length=40, blank=True)
    report = models.ForeignKey("reports.Report", null=True, on_delete=PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["analysis", "kind"], name="one_delivery_per_product"),
            models.CheckConstraint(
                condition=Q(kind__in=["advanced", "diagnostic"]), name="delivery_product"
            ),
            models.CheckConstraint(
                condition=(
                    Q(state="complete", report__isnull=False)
                    | Q(state__in=["queued", "running", "failed"], report__isnull=True)
                ),
                name="delivery_result_state",
            ),
        ]

    def __str__(self):
        return f"Delivery {self.pk}"


class Reconciliation(models.Model):
    """Authenticated provider exceptions with bounded metadata for support."""

    event = models.CharField(max_length=255, primary_key=True)
    reason = models.CharField(max_length=48)
    received = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.event
