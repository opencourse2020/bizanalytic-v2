from datetime import timedelta
from functools import partial
from uuid import uuid4

from django.conf import settings
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from kombu.exceptions import OperationalError

from apps.analytics import services as analytics
from apps.analytics.evidence import identity
from apps.analytics.registry import SCHEMA, VERSION
from apps.ingestion.services import ready_shipments

from .engine import optimize
from .inputs import INPUT, MODEL, OUTPUT, cases, limits, require
from .models import Execution, Scenario
from .screening import screen
from .solver import SOLVER

State = Execution.State


def analyses(user, ws):
    return analytics.history(user, ws).filter(
        state="complete",
        evidence__schema=SCHEMA,
        context__schema="shipment-v1",
        context__definitions=VERSION,
    )


def history(user, ws):
    return (
        Execution.objects.filter(
            scenario__workspace_id=ws,
            scenario__actor=user,
            scenario__analysis__in=analyses(user, ws),
        )
        .defer("evidence")
        .order_by("-pk")
    )


def source(user, ws, pk, lock=False):
    run = get_object_or_404(analyses(user, ws).select_related("version"), pk=pk)
    analytics.authority(run, lock=lock)
    if not analyses(user, ws).filter(pk=pk, evidence__context=run.context).exists():
        raise Http404
    return run


def pin(run, payload):
    review_key = identity([MODEL, INPUT, run.pk, run.signature, payload])
    review = getattr(settings, "OPTIMIZATION_REVIEWS", {}).get(review_key) if payload else None
    if review:
        required = {"reviewer", "rates", "eligibility", "capacity", "service", "commitments"}
        require(
            set(review) == required
            and all(isinstance(v, str) and v.strip() for v in review.values()),
            "Incomplete independent review",
        )
        require(
            all(
                a["source"] != "hypothesis"
                for g in payload["base"]["cohorts"].values()
                for a in g["offers"].values()
            ),
            "Hypothetical costs cannot be validated",
        )
    return dict(
        context=run.context,
        analysis=run.pk,
        actor=run.actor_id,
        model=MODEL,
        input_version=INPUT,
        schema=OUTPUT,
        solver=SOLVER,
        limits=limits(),
        review_key=review_key,
        review=review,
        confirmed=bool(payload),
    )


def attempt_query(ws, pk, actor, token):
    return Execution.objects.filter(
        pk=pk,
        attempt=token,
        scenario__workspace_id=ws,
        scenario__actor_id=actor,
        scenario__analysis__workspace_id=ws,
        scenario__analysis__actor_id=actor,
    )


def fail(args, reason, states=(State.QUEUED, State.RUNNING)):
    attempt_query(*args).filter(state__in=states).update(
        state=State.FAILED, failure=reason, finished_at=timezone.now()
    )


def enqueue(args):
    from .tasks import allocate

    try:
        allocate.apply_async(args=args, retry=False)
    except (OperationalError, TimeoutError, OSError):
        fail(args, "queue_unavailable", (State.QUEUED,))


@transaction.atomic
def submit(user, ws, analysis, payload=None, *, confirmed=False):
    run = source(user, ws, analysis)
    if payload is not None:
        require(confirmed is True and isinstance(payload, dict), "Explicit confirmation required")
        cases(payload, run.context["options"]["currency"], limits())
    inputs = payload if payload is not None else {}
    pins = pin(run, inputs)
    scenario, _ = Scenario.objects.get_or_create(
        signature=identity([pins, inputs]),
        defaults=dict(workspace_id=ws, actor=user, analysis=run, pins=pins, inputs=inputs),
    )
    job, created = (
        Execution.objects.select_for_update().defer("evidence").get_or_create(scenario=scenario)
    )
    if not created:
        if job.state == State.COMPLETE or (
            job.state != State.FAILED
            and (job.started_at or job.queued_at) > timezone.now() - timedelta(minutes=5)
        ):
            return job
        job.attempt = uuid4()
        job.queued_at = timezone.now()
        job.started_at = job.finished_at = None
        job.failure = ""
        job.state = State.QUEUED
        job.save(
            update_fields=["attempt", "queued_at", "started_at", "finished_at", "failure", "state"]
        )
    transaction.on_commit(partial(enqueue, (ws, job.pk, user.pk, str(job.attempt))))
    return job


def check(s, lock=False):
    run = source(s.actor, s.workspace_id, s.analysis_id, lock)
    if s.pins != pin(run, s.inputs) or s.signature != identity([s.pins, s.inputs]):
        raise Http404
    return run


def compute(s, run):
    ctx = run.context
    rows = ready_shipments(s.actor, s.workspace_id, ctx["dataset"], ctx["number"]).filter(
        version_id=run.version_id
    )
    fields = [
        f.name
        for f in rows.model._meta.fields
        if f.name
        not in {
            "id",
            "version",
            "shipment_id",
            "source_labels",
            "customer_reference",
            "carrier_fuel_expense",
            "payment_date",
            "invoice_date",
        }
    ]
    data = rows.order_by("source_row").values(*fields)[: ctx["accepted"] + 1]
    summary = screen(data.iterator(chunk_size=500), ctx)
    evidence = {
        "signature": s.signature,
        "pins": s.pins,
        "constraint_version": MODEL,
        "input_reference": s.signature,
        "screening": summary,
        "level": 1 if summary["alternative_cohorts"] else None,
        "outcome": summary["status"],
        "limitations": [
            "Observed carrier costs establish no current availability.",
            "Conditional modeled amounts only. No annualization, realized savings or service guarantee.",
        ],
    }
    if not s.inputs:
        return evidence
    variants = cases(s.inputs, ctx["options"]["currency"], s.pins["limits"])
    scope = set(variants[0]["cohorts"])
    groups = summary.pop("groups")
    if not scope <= groups.keys():
        return dict(
            evidence,
            outcome="insufficient_evidence",
            reason="Selected cohorts absent from exact eligible observations",
        )
    summary["selected"] = {k: groups[k] for k in sorted(scope)}
    summary["excluded_cohorts"] = sorted(groups.keys() - scope)
    summary["selected_rows"] = sum(groups[k]["rows"] for k in scope)
    results = []
    for i, case in enumerate(variants):
        result = optimize(case, s.pins["limits"]["seconds"])
        if i:
            result["variation"] = s.inputs["variations"][i - 1]
            result["base_assumptions"] = variants[0]["assumptions"]
        result["level"] = 3 if i == 0 and s.pins["review"] else 2
        result["observed_labels"] = {
            k: {c: c in groups[k]["carriers"] for c in g["offers"]}
            for k, g in case["cohorts"].items()
        }
        results.append(result)
    return dict(evidence, level=results[0]["level"], outcome=results[0]["outcome"], results=results)


def execute(args):
    jobs = (
        attempt_query(*args)
        .select_related("scenario__actor")
        .select_for_update(of=("self",))
        .defer("evidence")
    )
    with transaction.atomic():
        job = jobs.filter(state=State.QUEUED).first()
        if not job:
            return "stale"
        run = check(job.scenario)
        job.state = State.RUNNING
        job.started_at = timezone.now()
        job.save(update_fields=["started_at", "state"])
    evidence = compute(job.scenario, run)
    with transaction.atomic():
        current = jobs.filter(state=State.RUNNING).first()
        if not current:
            return "stale"
        check(current.scenario, True)
        if any(
            r["outcome"] in ("solver_unavailable", "processing_failure")
            for r in evidence.get("results", [])
        ):
            failure = next(
                r["outcome"]
                for r in evidence["results"]
                if r["outcome"] in ("solver_unavailable", "processing_failure")
            )
            fail(args, failure)
            return "failed"
        current.state = State.COMPLETE
        current.finished_at = timezone.now()
        current.evidence = evidence
        current.save(update_fields=["state", "finished_at", "evidence"])
    return "complete"
