from collections import defaultdict
from decimal import localcontext

from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404

from apps.analytics.evidence import encode, identity
from apps.analytics.registry import PARAMETERS
from apps.commerce import services as commerce
from apps.ingestion.services import ready_shipments
from apps.interpretation import services as interpretation
from apps.interpretation.claims import deterministic
from apps.interpretation.policy import DEFAULTS, VERSIONS
from apps.interpretation.projection import project, ranked
from apps.optimization import services as optimization
from apps.optimization.screening import screen as screen_all_peers
from apps.workspaces.access import require_workspace

from . import projection
from .models import Report
from .policy import ADVANCED, DIAGNOSTIC, PDF_VERSION, VERSION, require_access
from .presentation import (
    analytics_sections,
    header,
    interpretation_sections,
    opportunity_section,
    optimization_section,
)

PRESENTATION_REVISION = 4
MAX_BYTES = 1_000_000


def completed_interpretations(user, ws, analysis):
    return interpretation.history(user, ws).filter(analysis_id=analysis, state="complete")


def resolve(
    user,
    ws,
    analysis,
    kind,
    execution_ids=(),
    generation_id=None,
    interpretation_id=None,
    lock=False,
):
    require_access(kind)
    require_workspace(user, ws)
    run = optimization.source(user, ws, analysis, lock=lock and kind == DIAGNOSTIC)
    if kind == DIAGNOSTIC and (
        execution_ids or generation_id is not None or interpretation_id is not None
    ):
        raise Http404
    chosen = None
    if interpretation_id is not None:
        chosen = get_object_or_404(
            completed_interpretations(user, ws, analysis).defer(None), pk=interpretation_id
        )
        chosen_pins = chosen.pins
        chosen_executions = tuple(ref["execution"] for ref in chosen_pins["executions"])
        if (execution_ids and tuple(sorted(execution_ids)) != chosen_executions) or (
            generation_id is not None and generation_id != chosen_pins["generation"]
        ):
            raise Http404
        execution_ids, generation_id = chosen_executions, chosen_pins["generation"]
    if kind == ADVANCED:
        run, models, generation, sources = interpretation.resolve(
            user, ws, analysis, execution_ids, generation_id, lock
        )
        sources.pop("config")
    else:
        models = {}
        generation = None
        sources = dict(
            context=run.context,
            analysis=run.pk,
            executions=[],
            generation=None,
            opportunity_signature=None,
            opportunity_schema=None,
        )
    if chosen is not None:
        if (
            chosen.signature != identity(chosen.pins)
            or {k: chosen.pins[k] for k in sources} != sources
            or chosen.pins["config"]["versions"] != VERSIONS
            or chosen.evidence["output"]["version"] != VERSIONS["schema"]
            or chosen.evidence["projection"]["version"] != VERSIONS["projection"]
            or chosen.evidence["projection"]["registry"] != VERSIONS["registry"]
        ):
            raise Http404
    return (
        run,
        models,
        generation,
        chosen,
        dict(
            report=VERSION,
            presentation_revision=PRESENTATION_REVISION,
            pdf=("pdf-2" if PRESENTATION_REVISION == 4 else PDF_VERSION)
            if kind == ADVANCED
            else None,
            **({"projection": projection.VERSION} if PRESENTATION_REVISION == 4 else {}),
            kind=kind,
            **sources,
            interpretation=chosen.pk if chosen else None,
            interpretation_signature=chosen.signature if chosen else None,
            top_groups=10 if kind == ADVANCED else 3,
        ),
    )


def rows_for(user, ws, ctx):
    if not 0 < ctx["accepted"] <= PARAMETERS["row_limit"]:
        raise ValueError("Report row budget exceeded")
    rows = ready_shipments(user, ws, ctx["dataset"], ctx["number"]).filter(
        version_id=ctx["version"]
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
    fields = [f.name for f in rows.model._meta.fields if f.name not in excluded]
    return list(rows.order_by("source_row").values(*fields)[: ctx["accepted"] + 1])


def matched_groups(screen, rows, ctx):
    if len(screen["matched_carriers"]) == screen["matched_count"]:
        return [
            (m["gap"]["cohort"]["key"], m["gap"]["value"], m["gap"]["eligible"], len(m["means"]))
            for m in screen["matched_carriers"]
        ]
    # P5C uses the same exact peer key and eligible cost as P5B, with full group coverage.
    full = screen_all_peers(rows, ctx)
    if (
        full["alternative_cohorts"] != screen["matched_count"]
        or full["eligible"] != screen["peer_rows"]
    ):
        raise ValueError("Matched population mismatch")
    return [
        (g["definition"], g["historical_gap"], g["rows"], len(g["carriers"]))
        for g in full["groups"].values()
        if g["historical_gap"] is not None
    ]


def assemble(run, rows, models, generation, chosen, pins):
    ctx = run.context
    kind = pins["kind"]
    document = header(kind, ctx)
    document["dataset_version"] = ctx["number"]
    grouped = defaultdict(list)
    group_totals = {}
    with localcontext() as context:
        context.prec = 38
        matches = matched_groups(run.evidence["screening"], rows, ctx) if kind == ADVANCED else []
        for axis, name, metrics, total in ranked(rows, ctx, pins["top_groups"]):
            grouped[axis].append((name, metrics))
            group_totals[axis] = total
    groups = [(axis, grouped[axis], group_totals.get(axis, 0)) for axis in ("carrier", "lane")]
    document["sections"] = analytics_sections(
        kind, run.evidence, groups, run.version.validation["exclusions"], matches
    )
    if kind == ADVANCED:
        document["sections"].extend((optimization_section(models), opportunity_section(generation)))
        if chosen is None:
            data, private = project(run.evidence, rows, models, generation, DEFAULTS)
            snapshot = dict(
                origin="fallback",
                reason="disabled",
                output=deterministic(data),
                projection=data,
                private=private,
            )
        else:
            snapshot = chosen.evidence
        document["interpretation_origin"] = snapshot["origin"]
        document["interpretation_reason"] = snapshot["reason"]
        scope, summary, *interpretive_sections = interpretation_sections(
            snapshot, run.context["options"]["currency"], report_fallback=chosen is None
        )
        document["sections"] = [scope, summary, *document["sections"], *interpretive_sections]
    if pins["presentation_revision"] == 4:
        document["pdf_version"] = pins["pdf"]
        document["presentation_revision"] = 4
        document["presentation"] = projection.build(document, run.evidence, groups, generation)
    if len(encode(document)) > MAX_BYTES:
        raise ValueError("Report data exceeded the local presentation budget")
    return document


def generate(
    user, ws, analysis, kind, execution_ids=(), generation_id=None, interpretation_id=None
):
    if commerce.enabled():
        if execution_ids or generation_id is not None or interpretation_id is not None:
            raise Http404
        if kind == ADVANCED:
            return commerce.fulfill(user, ws, analysis)
        if kind == DIAGNOSTIC:
            return commerce.diagnostic(user, ws, analysis)
        raise Http404
    return _generate(user, ws, analysis, kind, execution_ids, generation_id, interpretation_id)


def _generate(
    user, ws, analysis, kind, execution_ids=(), generation_id=None, interpretation_id=None
):
    args = (user, ws, analysis, kind, execution_ids, generation_id, interpretation_id)
    run, models, generation, chosen, pins = resolve(*args)
    signature = identity(pins)
    existing = Report.objects.filter(
        signature=signature, actor=user, workspace_id=ws, analysis=run, kind=kind
    ).first()
    if existing is not None:
        return existing
    document = assemble(run, rows_for(user, ws, run.context), models, generation, chosen, pins)
    with transaction.atomic():
        *_, current = resolve(*args, lock=True)
        if current != pins:
            raise Http404
        report, _ = Report.objects.get_or_create(
            signature=signature,
            defaults=dict(
                actor=user,
                workspace_id=ws,
                analysis=run,
                kind=kind,
                interpretation=chosen,
                pins=pins,
                document=document,
            ),
        )
    return report


def history(user, ws):
    require_access(DIAGNOSTIC)
    require_workspace(user, ws)
    kinds = [DIAGNOSTIC]
    try:
        require_access(ADVANCED)
    except Http404:
        pass
    else:
        kinds.append(ADVANCED)
    reports = (
        Report.objects.filter(
            workspace_id=ws,
            actor=user,
            kind__in=kinds,
            analysis__in=optimization.analyses(user, ws),
        )
        .defer("pins", "document")
        .order_by("-pk")
    )

    return commerce.permitted_reports(user, ws, reports) if commerce.enabled() else reports


def report_for(user, ws, pk):
    report = get_object_or_404(history(user, ws).defer(None), pk=pk)
    pins = report.pins
    *_, current = resolve(
        user,
        ws,
        report.analysis_id,
        report.kind,
        [ref["execution"] for ref in pins["executions"]],
        pins["generation"],
        report.interpretation_id,
    )
    revision = pins.get("presentation_revision", 1)
    if type(revision) is not int or revision not in (1, 2, 3, 4):
        raise Http404
    if revision < 4:
        current.pop("projection", None)
        if revision == 1:
            current.pop("presentation_revision", None)
        else:
            current["presentation_revision"] = revision
        current["pdf"] = PDF_VERSION if report.kind == ADVANCED else None
        if "presentation" in report.document or "presentation_revision" in report.document:
            raise Http404
    elif (
        report.document.get("presentation_revision") != revision
        or report.document.get("presentation", {}).get("version") != projection.VERSION
    ):
        raise Http404
    if report.document.get("pdf_version") != current["pdf"]:
        raise Http404
    if (
        pins != current
        or report.signature != identity(pins)
        or report.document["version"] != VERSION
        or report.document.get("kind") != report.kind
    ):
        raise Http404
    return report
