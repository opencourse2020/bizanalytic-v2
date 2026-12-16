import stripe
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse, JsonResponse
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_safe

from apps.optimization.services import source

from . import provider, services
from .models import Attempt, Offer, Purchase, Receipt


def summary(order):
    attempt = order.attempts.order_by("-created").first()
    payment = "verified" if order.paid_intent else attempt.state if attempt else "initiated"
    delivery = (
        "completed"
        if order.report_id
        else "failed"
        if order.fulfillment_failed
        else "pending"
        if order.paid_intent
        else "awaiting_payment"
    )
    return {
        "purchase": str(order.pk),
        "analysis": order.analysis_id,
        "version": order.version_id,
        "payment": payment,
        "entitled": bool(order.paid_intent),
        "fulfillment": delivery,
        "minor_units": order.minor_units,
        "currency": order.currency,
        "adjustment_events": list(
            Receipt.objects.filter(intent=order.paid_intent, kind__in=services.ADJUSTMENTS)
            .order_by("received")
            .values_list("kind", flat=True)
        )
        if order.paid_intent
        else [],
        "actions": ["view_report"]
        if order.report_id
        else ["fulfill"]
        if order.paid_intent
        else ["wait"]
        if payment == "pending"
        else ["checkout"],
        "report_url": reverse("reports:detail", args=[order.workspace_id, order.report_id])
        if order.report_id
        else None,
    }


@never_cache
@require_safe
def allowance(request, ws):
    return JsonResponse({"remaining_diagnostics": services.remaining(request.user, ws)})


@never_cache
@require_safe
def offer(request, ws, analysis):
    services.scope(request.user, ws)
    run = source(request.user, ws, analysis)
    config = Offer.objects.filter(active=True).values("currency", "minor_units").first()
    order = Purchase.objects.filter(workspace_id=ws, version=run.version).first()
    return JsonResponse(
        {
            "product": "advanced",
            "analysis": run.pk,
            "dataset_version": run.version_id,
            "accepted_shipments": run.context["accepted"],
            "unavailable_measures": sorted(
                name for name, metric in run.evidence["scalars"].items() if metric["value"] is None
            ),
            "refund_terms": "pending_owner_policy",
            "sandbox": True,
            "offer": {"currency": order.currency, "minor_units": order.minor_units}
            if order
            else config,
            "provisional": True,
            "remaining_diagnostics": services.remaining(request.user, ws),
            "purchase": summary(order) if order else None,
        }
    )


@never_cache
@require_POST
def action(request, ws, analysis, operation):
    services.scope(request.user, ws)
    if (
        request.GET
        or request.FILES
        or set(request.POST) - {"csrfmiddlewaretoken"}
        or (
            request.content_type not in {"multipart/form-data", "application/x-www-form-urlencoded"}
            and request.body
        )
    ):
        return JsonResponse({"error": "unexpected_fields"}, status=400)
    try:
        if operation == "checkout":
            order, url = services.checkout(request.user, ws, analysis)
            if url:
                return HttpResponse(status=303, headers={"Location": url})
            return JsonResponse(summary(order))
        report = (services.diagnostic if operation == "diagnostic" else services.fulfill)(
            request.user, ws, analysis
        )
        return JsonResponse({"report_url": reverse("reports:detail", args=[ws, report.pk])})
    except services.AllowanceUnavailable as exc:
        return JsonResponse({"error": str(exc)}, status=409)
    except (provider.Unavailable, stripe.StripeError):
        return JsonResponse({"error": "retry_or_reconcile"}, status=503)


@never_cache
@require_safe
def status(request, ws, pk):
    return JsonResponse(summary(services.purchase_for(request.user, ws, pk)))


@csrf_exempt
@require_POST
def webhook(request):
    if not services.enabled():
        raise Http404
    try:
        event = provider.verify(request.body, request.headers.get("Stripe-Signature", ""))
        services.process(event)
    except (ValueError, KeyError, TypeError, ValidationError, stripe.SignatureVerificationError):
        return HttpResponse(status=400)
    except (provider.Unavailable, stripe.StripeError, Attempt.DoesNotExist):
        return HttpResponse(status=503)
    return HttpResponse(status=200)
