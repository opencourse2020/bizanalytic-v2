import stripe
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_safe

from apps.optimization.services import source

from . import delivery, provider, services
from .models import Attempt, Delivery, Offer, Purchase, Receipt, Reconciliation


def summary(order):
    attempt = order.attempts.order_by("-created").first()
    payment = "verified" if order.paid_intent else attempt.state if attempt else "initiated"
    adjustments = (
        list(
            Receipt.objects.filter(intent=order.paid_intent, kind__in=services.ADJUSTMENTS)
            .order_by("-received")
            .values_list("kind", flat=True)[:20]
        )
        if order.paid_intent
        else []
    )
    job = (
        Delivery.objects.filter(analysis_id=order.analysis_id, kind="advanced")
        .values("state")
        .first()
    )
    if order.report_id:
        state, action = "completed", "view_report"
    elif order.paid_intent and adjustments:
        state, action = "adjustment_review", "contact_support"
    elif order.paid_intent:
        state = job["state"] if job else "failed" if order.fulfillment_failed else "pending"
        action = "wait" if state in {"queued", "running"} else "fulfill"
    else:
        state, action = "awaiting_payment", "wait" if payment == "pending" else "checkout"
    return {
        "purchase": str(order.pk),
        "analysis": order.analysis_id,
        "version": order.version_id,
        "payment": payment,
        "entitled": bool(order.paid_intent),
        "fulfillment": state,
        "minor_units": order.minor_units,
        "currency": order.currency,
        "adjustment_events": adjustments,
        "actions": [action],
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
            "limitations": run.evidence.get("limitations", []),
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
        job = delivery.submit(
            request.user, ws, analysis, "diagnostic" if operation == "diagnostic" else "advanced"
        )
        return delivery_response(job)
    except services.AllowanceUnavailable as exc:
        return JsonResponse({"error": str(exc)}, status=409)
    except provider.Unavailable as exc:
        if str(exc) == "interpretation_pending":
            return JsonResponse(
                {"state": "preparing_interpretation", "action": "retry_checkout"}, status=202
            )
        return JsonResponse({"error": "retry_or_reconcile"}, status=503)
    except stripe.StripeError:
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
        declared = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return HttpResponse(status=400)
    if declared > 262144:
        return HttpResponse(status=413)
    try:
        raw = request.read(262145)
        if len(raw) > 262144:
            return HttpResponse(status=413)
        event = provider.verify(raw, request.headers.get("Stripe-Signature", ""))
    except (ValueError, TypeError, stripe.SignatureVerificationError):
        return HttpResponse(status=400)
    except provider.Unavailable:
        return HttpResponse(status=503)
    try:
        services.process(event)
    except (ValueError, KeyError, TypeError, ValidationError, Attempt.DoesNotExist) as exc:
        identifier = event.get("id")
        if isinstance(identifier, str) and 0 < len(identifier) <= 255:
            reason = str(exc)
            if reason not in {"wrong_mode", "purchase_mismatch", "payment_conflict"}:
                reason = (
                    "unknown_attempt" if isinstance(exc, Attempt.DoesNotExist) else "invalid_event"
                )
            Reconciliation.objects.get_or_create(event=identifier, defaults={"reason": reason})
        return HttpResponse(status=400)
    except (provider.Unavailable, stripe.StripeError):
        return HttpResponse(status=503)
    return HttpResponse(status=200)


def delivery_response(job):
    result = {"delivery": job.pk, "state": job.state, "error": job.failure or None}
    if job.report_id:
        result["report_url"] = reverse(
            "reports:detail", args=[job.analysis.workspace_id, job.report_id]
        )
    return JsonResponse(result, status={"failed": 503, "complete": 200}.get(job.state, 202))


@never_cache
@require_safe
def delivery_status(request, ws, analysis, kind):
    services.scope(request.user, ws)
    run = source(request.user, ws, analysis)

    return delivery_response(get_object_or_404(Delivery, analysis=run, kind=kind))
