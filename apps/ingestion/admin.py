from django.contrib import admin

from .models import Dataset, DatasetVersion, SourceFile


class MetadataAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Dataset)
class DatasetAdmin(MetadataAdmin):
    list_display = fields = ("id", "workspace", "created_at")
    list_select_related = ("workspace",)


@admin.register(SourceFile)
class SourceAdmin(MetadataAdmin):
    list_display = fields = ("id", "dataset", "format", "bytes_count", "created_at")
    list_select_related = ("dataset",)


@admin.register(DatasetVersion)
class VersionAdmin(MetadataAdmin):
    list_display = (
        "id",
        "dataset",
        "number",
        "state",
        "raw_count",
        "accepted_count",
        "excluded_count",
        "failure_code",
        "created_at",
        "ready_at",
    )
    fields = (*list_display, "schema_version", "queued_at", "validated_at", "issue_counts")
    readonly_fields = ("issue_counts",)
    list_filter = ("state", "schema_version")
    list_select_related = ("dataset",)

    @admin.display(description="Validation issue counts")
    def issue_counts(self, obj):
        return (
            ", ".join(
                f"{issue['rule_id']}: {issue['count']}"
                for issue in obj.validation.get("issues", [])
            )
            or "None recorded"
        )
