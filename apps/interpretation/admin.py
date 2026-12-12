from django.contrib import admin

from .models import Interpretation


@admin.register(Interpretation)
class InterpretationAdmin(admin.ModelAdmin):
    fields = ("id", "state", "created_at", "finished_at", "failure")
    readonly_fields = fields
    list_display = fields

    def get_queryset(self, request):
        return super().get_queryset(request).only(*self.fields)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
