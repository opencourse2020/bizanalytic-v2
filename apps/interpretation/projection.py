from collections import defaultdict
from decimal import Decimal, localcontext

from apps.analytics.evidence import encode
from apps.analytics.metrics import calculate
from apps.analytics.observations import observe
from apps.analytics.registry import REGISTRY
from apps.opportunities.evidence import public_projection
from apps.opportunities.registry import RULES

from .policy import VERSIONS

CORE = {
    "executive": "gross_charges financial_coverage shipment_count excluded_count",
    "financial": "cost_per_shipment cost_per_mile accessorial_charges fuel_charges base_charges",
    "carrier": "carrier_hhi carrier_top_share carrier_unidentified_count",
    "lane": "lane_top_share lane_unidentified_count",
    "service": "completion_rate on_time_rate timeliness_coverage status_conflict_count",
}
QUALIFICATIONS = {
    "executive": "Coverage uses accepted shipments. Gross excludes negative adjustments and cannot establish net expenditure.",
    "financial": "Components can overlap totals. Keep adjustments separate by field. Exposure alone establishes no recovery.",
    "carrier": "Concentration uses identified shipment counts. Carrier labels and historical prices require commercial verification.",
    "lane": "Directional group totals depend on volume and mix. A shared lane alone cannot establish comparable terms.",
    "service": "Completion uses recognized statuses. On-time performance uses compatible delivery pairs. Neither assigns responsibility.",
    "prescriptive": "Conditional planning only. Require feasible baseline, capacity and comparable terms. Incumbents lack optimality proof. Transition costs remain separate.",
    "opportunity": "Maintain original priority and validation requirements. Findings may overlap. Portfolio benefit unavailable.",
}


def number(value):
    if value is None or type(value) is int:
        return value
    if not isinstance(value, (str, Decimal)) or len(str(value)) > 100:
        raise ValueError("Invalid scalar")
    n = Decimal(value)
    if not n.is_finite():
        raise ValueError("Invalid scalar")
    return str(n)


def ranked(records, ctx, limit):
    rows = [observe(r, ctx["options"]) for r in records]
    if len(rows) != ctx["accepted"] or len({r.row["source_row"] for r in rows}) != len(rows):
        raise ValueError("Incomplete population")
    for axis in ("carrier", "lane"):
        groups = defaultdict(list)
        for row in rows:
            if row.key(axis):
                groups[row.key(axis)].append(row)

        def order(k, groups=groups):
            costs = [r.cost for r in groups[k] if r.cost is not None]
            return (not costs, -sum(costs), encode(k))

        for label in sorted(groups, key=order)[:limit]:
            yield axis, label, calculate(groups[label], ctx, axis, label), len(groups)


def project(evidence, records, models, opportunity, limits):
    with localcontext() as precision:
        precision.prec = 38
        return build(evidence, records, models, opportunity, limits)


def build(evidence, records, models, opportunity, limits):
    ctx = evidence["context"]
    if (
        evidence["schema"] != "evidence-1"
        or ctx["definitions"] != "metrics-1"
        or ctx["schema"] != "shipment-v1"
    ):
        raise ValueError("Unsupported source")
    opts = ctx["options"]
    period = [opts["period_start"], opts["period_end"]]
    facts = []
    private = {}
    counts = defaultdict(int)

    def add(
        section,
        key,
        value,
        unit,
        source,
        *,
        status=None,
        coverage=None,
        dates=None,
        entity=None,
        **extra,
    ):
        counts[section] += 1
        if len(facts) >= limits["facts"]:
            return
        ref = f"F{len(facts) + 1}"
        private[ref] = source
        facts.append(
            dict(
                ref=ref,
                category=section,
                metric=key,
                value=number(value),
                unit=unit,
                currency=opts["currency"] if unit.startswith("currency") else None,
                period=dates or period,
                coverage=coverage,
                status=status or ("unavailable" if value is None else "available"),
                entity=entity,
                scope=QUALIFICATIONS[section],
                **extra,
            )
        )

    def metric(section, key, m, source, alias=None):
        if (
            m["version"] != "metrics-1"
            or m["id"] != key
            or m["unit"] != REGISTRY[key].unit
            or m["currency"]
            != (opts["currency"] if REGISTRY[key].unit.startswith("currency") else None)
            or (m["value"] is None) != (m["status"] in ("insufficient_data", "not_applicable"))
            or m["status"] not in ("available", "partial", "insufficient_data", "not_applicable")
        ):
            raise ValueError("Invalid metric")
        add(
            section,
            key,
            m["value"],
            REGISTRY[key].unit,
            source,
            status=m["status"],
            entity=alias,
            coverage=[m["eligible"], m["accepted"]],
            limitation=REGISTRY[key].limitation,
        )

    for section, keys in CORE.items():
        for key in keys.split():
            metric(section, key, evidence["scalars"][key], {"scalar": key})
    for key in REGISTRY:
        if key.startswith("negative_") and key.endswith("_value"):
            metric("financial", key, evidence["scalars"][key], {"scalar": key})
    screen = evidence["screening"]
    if screen["version"] != "screen-1":
        raise ValueError("Unknown screening")
    add(
        "financial",
        "screen-1",
        screen["flag_count"],
        "method hits",
        {"screening": "flag_count"},
        coverage=[screen["peer_rows"], ctx["accepted"]],
        limitation="IQR and MAD can flag the same charge. Verify invoices and peers before attribution.",
    )
    if opportunity is not None:
        projected = public_projection(opportunity)
        add(
            "opportunity",
            "finding_count",
            projected["count"],
            "findings",
            {"generation": True},
            portfolio=None,
        )
    # Reserve representation for each selected source before subsequent detail.
    for pk, batch in models.items():
        if batch["pins"]["schema"] != "optimization-1":
            raise ValueError("Unknown optimization")
        if not batch.get("results"):
            add("prescriptive", "screening", None, "currency", {"execution": pk}, status="no_model")
        for i, r in enumerate(batch.get("results", [])):
            case = r["inputs"]
            proof = r["outcome"]
            if (
                case["currency"] != opts["currency"]
                or case["basis"] != "inclusive"
                or case["unit"] != "shipments"
            ):
                raise ValueError("Incompatible planning scope")
            if proof not in ("optimal", "feasible", "infeasible", "time_limit") or r[
                "level"
            ] not in (2, 3):
                raise ValueError("Unknown case")
            if proof in ("optimal", "feasible") and not r["verified"]:
                raise ValueError("Unverified case")
            add(
                "prescriptive",
                "signed_difference",
                r.get("difference"),
                "currency",
                {"execution": pk, "case": i},
                dates=[case["start"], case["end"]],
                proof=proof,
                level=r["level"],
                baseline_feasible=r["baseline"]["feasible"],
                comparison="variation" if i else "base",
                baseline=number(r["baseline"]["cost"]),
                optimized=number(r.get("optimized", {}).get("cost")),
                net="unestablished",
                coverage={
                    "selected_historical": batch["screening"]["selected_rows"],
                    "accepted": ctx["accepted"],
                },
                verified=r["verified"],
                limitation="Baseline minus modeled cost. Infeasible baseline prevents a benefit claim. Validate service and capacity for each case.",
            )
    # Keep room for large groups even when many opportunities qualify.
    reserved = 4 * limits["groups"] + 1
    if opportunity is not None:
        for index, f in enumerate(projected["items"]):
            if index and len(facts) >= limits["facts"] - reserved:
                counts["opportunity"] += len(projected["items"]) - index
                break
            rule = RULES[f["rule"]]
            if (
                f["financial"]["classification"]
                not in (
                    "observed_exposure",
                    "descriptive_difference",
                    "conditional_reduction",
                    "conditional_net",
                    "unquantified",
                )
                or f["priority"] not in ("high", "medium", "low", "investigate")
                or f["strength"] not in ("limited", "moderate", "strong")
                or f["amount_basis"]
                not in (None, "per_shipment", "scenario_total", "observed_total")
                or f["currency"] != opts["currency"]
            ):
                raise ValueError("Unsupported finding")
            if (
                f["facts"].get("proof") not in (None, "optimal", "feasible", "infeasible")
                or f["facts"].get("level") not in (None, 2, 3)
                or f["facts"].get("baseline_feasible") not in (None, True, False)
            ):
                raise ValueError("Invalid model qualification")
            add(
                "opportunity",
                f["rule"],
                f["financial"]["amount"],
                "currency" if f["amount_basis"] else "unquantified",
                {"finding": f["id"]},
                dates=f["period"],
                status="detected",
                classification=f["financial"]["classification"],
                basis=f["amount_basis"],
                priority=f["priority"],
                strength=f["strength"],
                effort=rule.effort,
                coverage={
                    k: int(v)
                    for k, v in f["coverage"].items()
                    if k
                    in (
                        "eligible",
                        "accepted",
                        "modeled_shipments",
                        "cohorts",
                        "selected_historical",
                        "cohort_demand",
                    )
                },
                overlap=[
                    k
                    for k in (
                        "overlapping",
                        "mutually_exclusive",
                        "independent",
                        "nested",
                        "unknown",
                    )
                    if k in f["overlap"]
                ],
                action=rule.action,
                validation=rule.validation,
                limitation=rule.limitation,
                proof=f["facts"].get("proof"),
                details={
                    k: number(f["facts"][k])
                    for k in (
                        "before_bps",
                        "after_bps",
                        "cost_change",
                        "shipment_hhi",
                        "shipment_share",
                        "target_bps",
                        "ceiling_bps",
                        "on_time_rate",
                        "late_count",
                        "completion_rate",
                        "gap",
                        "net",
                        "difference",
                    )
                    if k in f["facts"]
                },
                level=f["facts"].get("level"),
                baseline_feasible=f["facts"].get("baseline_feasible"),
            )
    totals = {}
    aliases = defaultdict(int)
    for axis, label, metrics, total in ranked(records, ctx, limits["groups"]):
        totals[axis] = total
        aliases[axis] += 1
        alias = axis + str(aliases[axis])
        for key in ("gross_charges", "cost_per_shipment"):
            metric(
                axis, key, metrics[key], {"dimension": axis, "label": label, "metric": key}, alias
            )
    for change in reversed(evidence["comparisons"]):
        if change["status"] == "available":
            d = change["changes"]["gross_charges"]
            add(
                "financial",
                "gross_change",
                d["absolute"],
                "currency",
                {"months": [change["from"], change["to"]]},
                dates=[change["from"], change["to"]],
                coverage=[number(x) for x in d["coverage"]],
                limitation="Shipment months may be incomplete or unequal. Check volume and mix.",
            )
    selected = {key: sum(f["category"] == key for f in facts) for key in QUALIFICATIONS}
    for key, total in totals.items():
        counts[key] += 2 * (total - aliases[key])
    omitted = {key: n - selected[key] for key, n in counts.items() if n > selected[key]}
    return dict(
        version=VERSIONS["projection"],
        registry=VERSIONS["registry"],
        facts=facts,
        selected=selected,
        omitted=omitted,
        group_totals=totals,
        monthly_groups={
            key: int(evidence["group_coverage"]["month"][key])
            for key in ("groups", "shown", "identified")
        },
        optimization_selected=bool(models),
        opportunity_selected=opportunity is not None,
    ), private
