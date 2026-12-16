"""Read-only ledger comparisons for authorized local support."""

from django.db.models import Exists, OuterRef

from .models import Attempt, Purchase, Receipt


def counts():
    settled = Receipt.objects.filter(
        kind__startswith="checkout.session.",
        intent=OuterRef("paid_intent"),
        reference__in=Attempt.objects.filter(state="paid").values("session"),
    )
    confirmed = Receipt.objects.filter(kind__startswith="checkout.session.").exclude(intent="")
    return {
        "grant_without_paid_event": Purchase.objects.exclude(paid_intent=None)
        .filter(~Exists(settled))
        .count(),
        "paid_event_without_grant": confirmed.filter(
            ~Exists(Purchase.objects.filter(paid_intent=OuterRef("intent")))
        ).count(),
        "paid_delivery_failure": Purchase.objects.exclude(paid_intent=None)
        .filter(fulfillment_failed=True)
        .count(),
    }
