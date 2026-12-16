from django.contrib import admin

from .models import Attempt, Delivery, DiagnosticUse, Offer, Purchase, Receipt, Reconciliation


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ("price", "currency", "minor_units", "active")


class Inspection(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    exclude = ("session", "paid_intent", "reference", "intent")


@admin.register(Purchase)
class PurchaseInspection(Inspection):
    list_display = (
        "id",
        "workspace_id",
        "version_id",
        "currency",
        "minor_units",
        "entitled",
        "report_id",
        "fulfillment_failed",
    )
    list_filter = ("fulfillment_failed",)
    search_fields = ("=id",)

    @admin.display(boolean=True)
    def entitled(self, obj):
        return bool(obj.paid_intent)


@admin.register(Attempt)
class AttemptInspection(Inspection):
    list_display = ("id", "purchase_id", "state", "created")
    list_filter = ("state",)


@admin.register(Receipt)
class ReceiptInspection(Inspection):
    list_display = ("kind", "provider_status", "received", "purchase_id")
    list_filter = ("kind",)

    @admin.display(description="Purchase")
    def purchase_id(self, obj):
        if obj.intent:
            return (
                Purchase.objects.filter(paid_intent=obj.intent).values_list("pk", flat=True).first()
            )
        return None


admin.site.register(DiagnosticUse, Inspection)

admin.site.register(Delivery, Inspection)

admin.site.register(Reconciliation, Inspection)
