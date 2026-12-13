from django.contrib import admin

from .models import Workspace


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "status", "created_at")
    list_filter = ("status",)
    list_select_related = ("owner",)
    search_fields = ("name", "owner__email")
    fields = ("owner", "name", "status", "created_at", "updated_at")
    readonly_fields = ("owner", "name", "created_at", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.save(update_fields=["status", "updated_at"])
