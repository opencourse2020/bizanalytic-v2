from datetime import timedelta
from time import monotonic

from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.analytics.evidence import identity
from apps.ingestion.services import ready_shipments
from apps.opportunities import services as opportunities
from apps.opportunities.registry import ENGINE, POLICY, RULES_VERSION, SCHEMA
from apps.optimization import services as optimization
from apps.optimization.inputs import MODEL, cases

from .lifecycle import State, attempt_query, queue
from .models import Interpretation
from .policy import configuration
from .projection import project
from .providers import interpret


def history(user, ws):
    return (
        Interpretation.objects.filter(
            actor=user, workspace_id=ws, analysis__in=optimization.analyses(user, ws)
        )
        .defer("evidence")
        .order_by("-pk")
    )


def generations(user, ws, analysis):
    return opportunities.history(user, ws).filter(
        analysis_id=analysis,
        state="complete",
        evidence__schema=SCHEMA,
        pins__engine=ENGINE,
        pins__registry=RULES_VERSION,
        pins__policy__version=POLICY,
    )


def resolve(user, ws, analysis, selected=(), generation=None, lock=False):
    run, jobs, source = opportunities.resolve(user, ws, analysis, selected, {}, lock)
    refs = source["executions"]
    opp = None
    if generation is not None:
        g = get_object_or_404(generations(user, ws, analysis).defer(None), pk=generation)
        if (
            g.pins["context"] != run.context
            or g.pins["analysis"] != analysis
            or g.pins["executions"] != refs
            or g.evidence["pins"] != g.pins
            or g.signature != g.pins["signature"]
            or g.signature != identity({k: v for k, v in g.pins.items() if k != "signature"})
        ):
            raise Http404
        opp = g.evidence
    models = {}
    for job in jobs:
        s = job.scenario
        data = job.evidence
        if (
            data["signature"] != s.signature
            or data["input_reference"] != s.signature
            or data["constraint_version"] != MODEL
            or s.pins["actor"] != user.pk
            or data["pins"] != s.pins
        ):
            raise Http404
        if data.get("results"):
            expected = cases(s.inputs, run.context["options"]["currency"], s.pins["limits"])
            if [r["inputs"] for r in data["results"]] != expected:
                raise Http404
        models[job.pk] = data
    pins = dict(
        context=run.context,
        analysis=analysis,
        executions=refs,
        generation=generation,
        opportunity_signature=opp["pins"]["signature"] if opp else None,
        opportunity_schema=SCHEMA if opp else None,
        config=configuration(),
    )
    return run, models, opp, pins


@transaction.atomic
def submit(user, ws, analysis, selected=(), generation=None):
    # Match worker lock order. Acquire the request row before locking workspace authority.
    run, _, _, pins = resolve(user, ws, analysis, selected, generation)
    job, created = (
        Interpretation.objects.select_for_update()
        .defer("evidence")
        .get_or_create(
            workspace_id=ws,
            actor=user,
            analysis=run,
            signature=identity(pins),
            defaults={"pins": pins},
        )
    )
    optimization.source(user, ws, analysis, lock=True)
    return queue(job, created)


def check(job):
    p = job.pins
    run, models, opp, pins = resolve(
        job.actor,
        job.workspace_id,
        job.analysis_id,
        [r["execution"] for r in p["executions"]],
        p["generation"],
        True,
    )
    if pins != p or job.signature != identity(p):
        raise Http404
    return run, models, opp


def compute(job, run, models, opp):
    ctx = run.context
    records = ready_shipments(job.actor, job.workspace_id, ctx["dataset"], ctx["number"]).filter(
        version_id=run.version_id
    )
    excluded = {
        "id",
        "version",
        "shipment_id",
        "source_labels",
        "customer_reference",
        "payment_date",
        "invoice_date",
        "carrier_fuel_expense",
    }
    fields = [f.name for f in records.model._meta.fields if f.name not in excluded]
    rows = records.order_by("source_row").values(*fields)[: ctx["accepted"] + 1]
    config = job.pins["config"]
    data, private = project(
        run.evidence, rows.iterator(chunk_size=500), models, opp, config["limits"]
    )
    result = interpret(data, config)
    return dict(result, projection=data, private=private)


def execute(args):
    start = monotonic()
    pending = (
        attempt_query(*args)
        .select_related("actor")
        .select_for_update(of=("self",))
        .defer("evidence")
    )
    with transaction.atomic():
        job = pending.filter(state=State.QUEUED).first()
        if job is None:
            return "stale"
        run, models, opp = check(job)
        now = timezone.now()
        limits = job.pins["config"]["limits"]
        running = Interpretation.objects.filter(
            workspace_id=job.workspace_id,
            state=State.RUNNING,
            started_at__gt=now - timedelta(minutes=5),
        )
        if running.count() >= limits["concurrent"]:
            job.state = State.FAILED
            job.failure = "workspace_busy"
            job.finished_at = now
            job.save(update_fields=["state", "failure", "finished_at"])
            return "failed"
        job.state = State.RUNNING
        job.started_at = now
        job.save(update_fields=["state", "started_at"])
    evidence = compute(job, run, models, opp)
    with transaction.atomic():
        current = pending.filter(state=State.RUNNING).first()
        if current is None:
            return "stale"
        check(current)
        if monotonic() - start > limits["seconds"]:
            raise TimeoutError
        current.state = State.COMPLETE
        current.finished_at = timezone.now()
        current.evidence = evidence
        current.save(update_fields=["state", "finished_at", "evidence"])
    return "complete"
