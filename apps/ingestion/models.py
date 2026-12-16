from django.db import models

from .schema import SCHEMA_VERSION


class Dataset(models.Model):
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dataset {self.pk}"

    @property
    def latest_version(self):
        prefetched = getattr(self, "recent_versions", ())
        return prefetched[0] if prefetched else None


class SourceFile(models.Model):
    dataset = models.ForeignKey(Dataset, on_delete=models.PROTECT)
    storage_id = models.UUIDField(unique=True, editable=False)
    filename = models.CharField(max_length=120)
    format = models.CharField(max_length=4)
    bytes_count = models.PositiveIntegerField()
    sha256 = models.CharField(max_length=64, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("id", "dataset"), name="ingestion_source_dataset_key"),
        ]

    def __str__(self):
        return f"Source file {self.pk}"


class DatasetVersion(models.Model):
    class State(models.TextChoices):
        SELECT_SHEET = "select_sheet", "Select worksheet"
        MAPPING = "mapping", "Confirm mapping"
        PENDING = "pending", "Validation pending"
        REVIEW = "review", "Review validation"
        FAILED = "failed", "Processing failed"
        READY = "ready", "Ready"

    dataset = models.ForeignKey(Dataset, on_delete=models.PROTECT, related_name="versions")
    source = models.ForeignKey(SourceFile, on_delete=models.PROTECT, related_name="versions")
    number = models.PositiveIntegerField()
    state = models.CharField(max_length=16, choices=State)
    schema_version = models.CharField(max_length=24, default=SCHEMA_VERSION, editable=False)
    inspection = models.JSONField(default=dict)
    mapping = models.JSONField(default=dict)
    validation = models.JSONField(default=dict)
    capabilities = models.JSONField(default=dict)
    raw_count = models.PositiveIntegerField(default=0)
    accepted_count = models.PositiveIntegerField(default=0)
    excluded_count = models.PositiveIntegerField(default=0)
    job_id = models.UUIDField(null=True, editable=False)
    failure_code = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    queued_at = models.DateTimeField(null=True)
    validated_at = models.DateTimeField(null=True)
    ready_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("dataset", "number"), name="ingestion_dataset_version"),
            models.CheckConstraint(
                condition=models.Q(
                    raw_count=models.F("accepted_count") + models.F("excluded_count")
                ),
                name="ingestion_reconciled_counts",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        state="ready",
                        ready_at__isnull=False,
                        validated_at__isnull=False,
                        accepted_count__gt=0,
                    )
                    | (~models.Q(state="ready") & models.Q(ready_at__isnull=True))
                ),
                name="ingestion_ready_has_validation",
            ),
        ]

    def __str__(self):
        return f"Dataset {self.dataset_id} version {self.number}"


def amount():
    return models.DecimalField(max_digits=20, decimal_places=6, null=True)


def label():
    return models.CharField(max_length=160, blank=True)


class Shipment(models.Model):
    version = models.ForeignKey(DatasetVersion, on_delete=models.PROTECT, related_name="shipments")
    source_row = models.PositiveIntegerField()
    shipment_id = models.CharField(max_length=160)
    shipment_date = models.DateField()
    customer_reference = label()
    origin_city = label()
    origin_region = label()
    origin_postal = label()
    origin_country = label()
    destination_city = label()
    destination_region = label()
    destination_postal = label()
    destination_country = label()
    carrier = label()
    mode = models.CharField(max_length=20)
    distance_mi = amount()
    weight_lb = amount()
    volume_ft3 = amount()
    pallet_count = models.PositiveIntegerField(null=True)
    load_type = label()
    commodity = label()
    reported_freight_cost = amount()
    total_freight_cost = amount()
    base_freight_cost = amount()
    fuel_surcharge = amount()
    carrier_fuel_expense = amount()
    accessorial_cost = amount()
    other_surcharge = amount()
    currency = models.CharField(max_length=3)
    rate_type = label()
    contract_rate = amount()
    contract_rate_basis = label()
    planned_delivery_date = models.DateField(null=True)
    actual_delivery_date = models.DateField(null=True)
    planned_delivery_at = models.DateTimeField(null=True)
    actual_delivery_at = models.DateTimeField(null=True)
    planned_delivery_hours = amount()
    actual_delivery_hours = amount()
    delivery_status = label()
    invoice_date = models.DateField(null=True)
    payment_date = models.DateField(null=True)
    source_labels = models.JSONField(default=dict)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("version", "shipment_id"), name="ingestion_shipment_id"
            ),
            models.UniqueConstraint(
                fields=("version", "source_row"), name="ingestion_shipment_row"
            ),
        ]
        indexes = [
            models.Index(fields=("version", "shipment_date"), name="ingestion_version_date"),
            models.Index(fields=("version", "carrier"), name="ingestion_version_carrier"),
        ]

    def __str__(self):
        return f"Shipment record {self.pk}"
