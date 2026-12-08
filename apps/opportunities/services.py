from time import monotonic

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.analytics.evidence import identity
from apps.ingestion.services import ready_shipments
from apps.optimization import services as optimization
from apps.optimization.inputs import INPUT, MODEL, OUTPUT, cases

from .detection import generate
from .lifecycle import State, attempt_query, queue
from .models import Generation, Review
from .registry import ENGINE, LIMITS, RULES_VERSION, UnsupportedSize, policy


def history(user, ws):
    return (
        Generation.objects.filter(
            workspace_id=ws, actor=user, analysis__in=optimization.analyses(user, ws)
        )
        .defer("evidence")
        .order_by("-pk")
    )


def available(user, ws, analysis):
    return optimization.history(user, ws).filter(
        state="complete",
        scenario__analysis_id=analysis,
        scenario__pins__model=MODEL,
        scenario__pins__input_version=INPUT,
        scenario__pins__schema=OUTPUT,
        evidence__pins=F("scenario__pins"),
        evidence__constraint_version=MODEL,
    )


def resolve(user, ws, analysis, selected, options, lock=False):
    run = optimization.source(user, ws, analysis, lock)
    if len(selected) > LIMITS["executions"] or run.context["accepted"] > LIMITS["rows"]:
        raise UnsupportedSize
    jobs = list(
        available(user, ws, analysis)
        .filter(pk__in=selected)
        .select_related("scenario")
        .order_by("pk")
    )
    if len(jobs) != len(set(selected)):
        raise Http404
    refs = []
    costs = {}
    for job in jobs:
        s = job.scenario
        if (
            s.pins["context"] != run.context
            or s.pins["analysis"] != analysis
            or s.signature != identity([s.pins, s.inputs])
        ):
            raise Http404
        refs.append(
            {
                "execution": job.pk,
                "signature": s.signature,
                "model": MODEL,
                "input": INPUT,
                "schema": OUTPUT,
            }
        )
        for index in range(1 + len(s.inputs.get("variations", []))):
            key = f"{s.signature}:{index}"
            supplied = getattr(settings, "OPPORTUNITY_COSTS", {}).get(key)
            if supplied is not None:
                costs[key] = supplied
    pins = dict(
        engine=ENGINE,
        registry=RULES_VERSION,
        policy=options,
        context=run.context,
        analysis=analysis,
        executions=refs,
        costs=costs,
        limits=LIMITS,
    )
    return run, jobs, dict(pins, signature=identity(pins))


@transaction.atomic
def submit(user, ws, analysis, selected=(), *, terms=False, service=None, dependency=None):
    run, _, pins = resolve(user, ws, analysis, selected, policy(terms, service, dependency))
    job, created = (
        Generation.objects.select_for_update()
        .defer("evidence")
        .get_or_create(
            workspace_id=ws,
            actor=user,
            analysis=run,
            signature=pins["signature"],
            defaults={"pins": pins},
        )
    )
    return queue(job, created)


def check(job, lock=False):
    pins = job.pins
    options = pins["policy"]
    run, jobs, current = resolve(
        job.actor,
        job.workspace_id,
        job.analysis_id,
        [ref["execution"] for ref in pins["executions"]],
        policy(options["terms"], options["service"], options["dependency"]),
        lock,
    )
    if pins != current or job.signature != current["signature"]:
        raise Http404
    return run, jobs


def compute(job, run, jobs):
    ctx = run.context
    data = ready_shipments(job.actor, job.workspace_id, ctx["dataset"], ctx["number"]).filter(
        version_id=run.version_id
    )
    fields = [
        f.name
        for f in data.model._meta.fields
        if f.name
        not in {
            "id",
            "version",
            "shipment_id",
            "source_labels",
            "customer_reference",
            "payment_date",
            "invoice_date",
            "carrier_fuel_expense",
        }
    ]
    rows = data.order_by("source_row").values(*fields)[: ctx["accepted"] + 1]
    evidence = (
        optimization.analyses(job.actor, job.workspace_id)
        .values("evidence__scalars", "evidence__screening")
        .get(pk=run.pk)
    )
    executions = {}
    for selected in jobs:
        s = selected.scenario
        result = selected.evidence
        if (
            result["signature"] != s.signature
            or result.get("input_reference") != s.signature
            or result.get("constraint_version") != MODEL
            or result["pins"] != s.pins
        ):
            raise Http404
        if result.get("results"):
            expected = cases(s.inputs, ctx["options"]["currency"], s.pins["limits"])
            if [r["inputs"] for r in result["results"]] != expected:
                raise Http404
        executions[selected.pk] = result
    return generate(
        job.pins,
        rows.iterator(chunk_size=500),
        evidence["evidence__scalars"],
        evidence["evidence__screening"],
        executions,
    )


def execute(args):
    start = monotonic()
    pending = (
        attempt_query(*args)
        .select_for_update(of=("self",))
        .select_related("actor")
        .defer("evidence")
    )
    with transaction.atomic():
        job = pending.filter(state=State.QUEUED).first()
        if job is None:
            return "stale"
        run, jobs = check(job)
        job.started_at = timezone.now()
        job.state = State.RUNNING
        job.save(update_fields=["started_at", "state"])
    evidence = compute(job, run, jobs)
    with transaction.atomic():
        current = pending.filter(state=State.RUNNING).first()
        if current is None:
            return "stale"
        check(current, True)
        if monotonic() - start > LIMITS["seconds"]:
            raise TimeoutError
        current.state = State.COMPLETE
        current.finished_at = timezone.now()
        current.evidence = evidence
        current.save(update_fields=["state", "finished_at", "evidence"])
    return "complete"


def completed(user, ws, pk, finding):
    job = get_object_or_404(history(user, ws).defer(None), pk=pk, state=State.COMPLETE)
    item = next((f for f in job.evidence["findings"] if f["id"] == finding), None)
    if item is None:
        raise Http404
    return job, item


@transaction.atomic
def review(user, ws, pk, finding, status):
    if status not in Review.Status.values:
        raise Http404
    job, _ = completed(user, ws, pk, finding)
    optimization.source(user, ws, job.analysis_id, lock=True)
    return Review.objects.create(generation=job, actor=user, finding=finding, status=status)
