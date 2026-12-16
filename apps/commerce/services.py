from datetime import timedelta
from time import monotonic, sleep

from django.conf import settings
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.optimization.services import source
from apps.workspaces.access import owned_workspaces, require_workspace

from . import provider
from .models import Attempt, DiagnosticUse, Offer, Purchase, Receipt


def enabled():
    return settings.COMMERCE_SANDBOX and settings.ENVIRONMENT in {"local", "test"}


def scope(user, ws):
    if not enabled():
        raise Http404
    return require_workspace(user, ws)


def purchase_for(user, ws, pk):
    scope(user, ws)
    return get_object_or_404(
        Purchase,
        pk=pk,
        workspace_id=ws,
        version__dataset__workspace_id=ws,
        analysis__workspace_id=ws,
        analysis__actor=user,
    )


def compatible_interpretation(user, ws, analysis):
    from apps.reports.services import completed_interpretations, resolve

    candidates = completed_interpretations(user, ws, analysis).values_list("pk", flat=True)
    for candidate in candidates.iterator():
        try:
            resolve(user, ws, analysis, "advanced", interpretation_id=candidate)
        except Http404:
            continue
        return candidate
    return None


def prepare(user, ws, analysis):
    scope(user, ws)
    run = source(user, ws, analysis)
    chosen = None
    if not Purchase.objects.filter(version=run.version, workspace_id=ws).exists():
        get_object_or_404(Offer, active=True)
        chosen = compatible_interpretation(user, ws, analysis)
        if chosen is None:
            from apps.interpretation import services as interpretation
            from apps.interpretation.policy import configuration

            policy = configuration()
            if policy["external"] or policy["provider"] != "disabled":
                raise provider.Unavailable("local_interpretation_required")
            generations = list(
                interpretation.generations(user, ws, analysis).values("pk", "pins")[:2]
            )
            selected = ()
            generation = None
            if len(generations) == 1:
                generation = generations[0]["pk"]
                selected = tuple(item["execution"] for item in generations[0]["pins"]["executions"])
            elif not generations:
                from apps.opportunities.services import available

                candidates = list(available(user, ws, analysis).values_list("pk", flat=True)[:2])
                if len(candidates) == 1:
                    selected = (candidates[0],)
            job = interpretation.submit(user, ws, analysis, selected, generation)
            job.refresh_from_db(fields=["state"])
            # Coalesce near-simultaneous checkout submissions without holding database locks.
            deadline = monotonic() + 2
            while job.state in {"queued", "running"} and monotonic() < deadline:
                sleep(0.1)
                job.refresh_from_db(fields=["state"])
            if job.state != "complete":
                raise provider.Unavailable(
                    "interpretation_pending"
                    if job.state in {"queued", "running"}
                    else "interpretation_retry"
                )
            chosen = job.pk
    with transaction.atomic():
        run = source(user, ws, analysis, lock=True)
        order = Purchase.objects.filter(version=run.version, workspace_id=ws).first()
        if order is None:
            offer = get_object_or_404(Offer, active=True)
            order = Purchase.objects.create(
                workspace_id=ws,
                version=run.version,
                analysis=run,
                interpretation_id=chosen,
                price=offer.price,
                currency=offer.currency,
                minor_units=offer.minor_units,
            )
        if order.paid_intent:
            return order, None
        attempt = order.attempts.exclude(state__in=["failed", "expired"]).first()
        if not attempt:
            attempt = order.attempts.create()
        return order, attempt


def checkout(user, ws, analysis):
    order, attempt = prepare(user, ws, analysis)
    if attempt is None:
        return order, None
    with transaction.atomic():
        source(user, ws, analysis, lock=True)
        order = Purchase.objects.select_for_update().get(pk=order.pk)
        attempt.refresh_from_db()
        if order.paid_intent or attempt.state not in {"initiated", "open"}:
            return order, None
        if timezone.now() - attempt.created >= timedelta(hours=23):
            raise provider.Unavailable("checkout_reconciliation_required")
        session, url = provider.create(attempt)
        if attempt.session and session != attempt.session:
            raise provider.Unavailable("session_conflict")
        attempt.session = session
        attempt.state = "open"
        attempt.save(update_fields=["session", "state"])
        return order, url


SESSION_EVENTS = {
    "checkout.session." + name
    for name in ("completed", "expired", "async_payment_succeeded", "async_payment_failed")
}
ADJUSTMENTS = {
    "charge.refunded",
    "charge.dispute.created",
    "charge.dispute.updated",
    "charge.dispute.closed",
}


@transaction.atomic
def process(event):
    if not enabled() or event["livemode"] is not False:
        raise ValueError("wrong_mode")
    kind = event["type"]
    if kind not in SESSION_EVENTS | ADJUSTMENTS:
        return
    obj = event["data"]["object"]
    receipt, created = Receipt.objects.get_or_create(
        event=event["id"], defaults={"kind": kind, "reference": obj["id"]}
    )
    if not created:
        return
    if kind in ADJUSTMENTS:
        receipt.intent = obj.get("payment_intent") or ""
        if receipt.intent:
            Purchase.objects.select_for_update().filter(paid_intent=receipt.intent).first()
        receipt.provider_status = (
            ("full_refund" if obj.get("refunded") else "partial_refund")
            if kind == "charge.refunded"
            else obj.get("status", "")
        )
        receipt.save()
        return
    attempt_id = obj.get("metadata", {}).get("attempt")
    if not attempt_id:
        return  # Other applications may share a Stripe sandbox.
    attempt = Attempt.objects.get(pk=attempt_id)
    order = (
        Purchase.objects.select_for_update(of=("self",))
        .select_related("analysis__version__dataset")
        .get(pk=attempt.purchase_id)
    )
    attempt.refresh_from_db()
    session_id = obj["id"]
    if not isinstance(session_id, str) or not session_id.startswith("cs_test_"):
        raise ValueError("purchase_mismatch")
    session = provider.retrieve(session_id)
    lines = session["line_items"]
    if (
        session["id"] != obj["id"]
        or attempt.session not in (None, session["id"])
        or session["mode"] != "payment"
        or session["livemode"] is not False
        or session["client_reference_id"] != str(order.pk)
        or session["metadata"].get("attempt") != str(attempt.pk)
        or order.analysis.workspace_id != order.workspace_id
        or order.analysis.version_id != order.version_id
        or order.analysis.version.dataset.workspace_id != order.workspace_id
        or type(session["amount_total"]) is not int
        or session["amount_total"] != order.minor_units
        or session["currency"] != order.currency
        or lines["has_more"]
        or len(lines["data"]) != 1
        or lines["data"][0]["price"]["id"] != order.price
        or type(lines["data"][0]["quantity"]) is not int
        or lines["data"][0]["quantity"] != 1
    ):
        raise ValueError("purchase_mismatch")
    attempt.session = session["id"]
    if session["payment_status"] == "paid" and session["status"] == "complete":
        intent = session["payment_intent"]
        if (
            not isinstance(intent, str)
            or not intent.startswith("pi_")
            or len(intent) > 255
            or attempt.state in {"failed", "expired"}
            or order.paid_intent not in (None, intent)
        ):
            raise ValueError("payment_conflict")
        order.paid_intent = intent
        order.save(update_fields=["paid_intent"])
        attempt.state = "paid"
        receipt.intent = intent
        receipt.save(update_fields=["intent"])
    elif attempt.state not in {"failed", "expired", "paid"}:
        if session["status"] == "expired":
            attempt.state = "expired"
        elif kind == "checkout.session.async_payment_failed":
            attempt.state = "failed"
        elif session["status"] == "complete":
            attempt.state = "pending"
    attempt.save(update_fields=["state", "session"])


class AllowanceUnavailable(Exception):
    pass


def remaining(user, ws):
    scope(user, ws)
    limit = settings.DIAGNOSTIC_ALLOWANCE
    return (
        None
        if limit is None
        else max(0, limit - DiagnosticUse.objects.filter(workspace_id=ws).count())
    )


@transaction.atomic
def diagnostic(user, ws, analysis):
    from apps.reports.services import _generate

    scope(user, ws)
    run = source(user, ws, analysis, lock=True)
    prior = DiagnosticUse.objects.filter(workspace_id=ws, version=run.version).first()
    if prior:
        return prior.report
    available = remaining(user, ws)
    if not available:
        raise AllowanceUnavailable(
            "allowance_unconfigured" if available is None else "allowance_exhausted"
        )
    try:
        report = _generate(user, ws, analysis, "diagnostic")
    except (ValueError, RuntimeError) as exc:
        raise provider.Unavailable("diagnostic_retry") from exc
    DiagnosticUse.objects.create(workspace_id=ws, version=run.version, report=report)
    return report


def fulfill(user, ws, analysis):
    from apps.reports.services import _generate

    scope(user, ws)
    with transaction.atomic():
        run = source(user, ws, analysis, lock=True)
        order = get_object_or_404(
            Purchase.objects.select_for_update(),
            workspace_id=ws,
            analysis=run,
            version_id=run.version_id,
            paid_intent__isnull=False,
        )
        if order.report_id:
            return order.report
        if Receipt.objects.filter(intent=order.paid_intent, kind__in=ADJUSTMENTS).exists():
            raise provider.Unavailable("adjustment_review_required")
        try:
            with transaction.atomic():
                report = _generate(
                    user, ws, analysis, "advanced", interpretation_id=order.interpretation_id
                )
        except (ValueError, RuntimeError) as exc:
            order.fulfillment_failed = True
            error = exc
        else:
            order.report = report
            order.fulfillment_failed = False
            error = None
        order.save(update_fields=["report", "fulfillment_failed"])
    if error:
        raise provider.Unavailable("fulfillment_retry") from error
    return report


def permitted_reports(user, ws, reports):
    orders = Purchase.objects.filter(
        workspace__in=owned_workspaces(user), workspace_id=ws, paid_intent__isnull=False
    )
    uses = DiagnosticUse.objects.filter(workspace_id=ws)
    return reports.filter(pk__in=orders.values("report")) | reports.filter(
        pk__in=uses.values("report")
    )
