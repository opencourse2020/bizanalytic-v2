"""Build the common, safe-to-render web and PDF document."""

from decimal import Decimal

from apps.analytics.evidence import encode, ratio
from apps.analytics.registry import REGISTRY
from apps.interpretation.policy import SECTIONS
from apps.opportunities.registry import RULES

from .numbers import amount
from .policy import ADVANCED, KINDS, PDF_VERSION, VERSION

HEADINGS = (
    "Executive Assessment",
    "Financial Intelligence",
    "Carrier Intelligence",
    "Lane Intelligence",
    "Service Intelligence",
    "Prescriptive Intelligence",
    "Opportunity Intelligence",
    "Management Action Plan",
)
CORE = (
    "gross_charges financial_coverage cost_per_shipment cost_per_mile cost_per_pound "
    "financial_count carrier_top_share carrier_hhi carrier_unidentified_count lane_unidentified_count "
    "completion_rate on_time_rate timeliness_coverage fuel_charges accessorial_charges"
).split()
ADVANCED_METRICS = (
    "base_charges other_charges median_cost min_cost max_cost cost_sd cost_per_pallet "
    "cost_per_cubic_foot completion_coverage mean_delay median_delay status_conflict_count "
    "contract_difference"
).split()
LABELS = {
    "gross_charges": "Gross observed freight charges",
    "carrier_hhi": "Carrier HHI · shipment basis",
    "carrier_top_share": "Top carrier share of identified shipments",
    "cost_per_shipment": "Observed cost per eligible shipment",
    "completion_rate": "Completion rate among recognized statuses",
    "on_time_rate": "On-time rate among compatible delivery pairs",
    "timeliness_coverage": "Delivery-pair coverage",
    "finding_count": "Detected opportunities",
    "signed_difference": "Signed modeled cost difference",
    "gross_change": "Change in gross observed charges",
    "screen-1": "Unusual charge method hits",
    "cost_per_mile": "Cost per mile",
}
STATUS = {
    "available": "Available",
    "partial": "Partial coverage",
    "not_applicable": "Not applicable",
    "unavailable": "Unavailable",
    "insufficient_data": "Insufficient evidence",
    "no_model": "No modeled allocation",
    "detected": "Detected",
}
ORIGINS = {
    "fallback": "Rule-based interpretation",
    "openai": "AI-assisted interpretation",
    "fake": "Development test output",
}
REASONS = {
    "disabled": "BizAnalytic’s rules prepared this interpretation. AI assistance is turned off for this request.",
    "input_limit": "The selected evidence exceeded the size limit for AI assistance. BizAnalytic’s rules prepared the interpretation.",
    "timeout": "AI assistance took too long. BizAnalytic’s rules prepared the interpretation.",
    "refused": "AI assistance could not be used for this request. BizAnalytic’s rules prepared the interpretation.",
    "invalid_output": "The AI response failed validation. BizAnalytic’s rules prepared the interpretation.",
    "provider_unavailable": "AI assistance was unavailable. BizAnalytic’s rules prepared the interpretation.",
}


def label(key):
    if key in RULES:
        return RULES[key].title
    return LABELS.get(key, key.replace("_", " ").capitalize())


def text(value):
    return "".join(c if c.isprintable() else " " for c in str(value)).strip()


def entity_label(source, dimension=None):
    dimension = source.get("dimension", dimension)
    value = source.get("label")
    if dimension == "carrier":
        return text(value) if value else "Carrier unavailable"
    if dimension == "lane":
        if value:
            return " to ".join(
                ", ".join(text(v) for v in (city, region or postal, country) if v)
                for country, region, postal, city in value
            )
        return "Lane unavailable"
    return None


def section(title, entries):
    return {"title": title, "entries": entries}


def entry(title, *lines, ref=None, citations=()):
    return {
        "title": title,
        "lines": [text(line) for line in lines if line],
        "ref": ref,
        "citations": list(citations),
    }


def ratio_operands(record):
    key, unit, currency = record["id"], record["unit"], record["currency"]
    numerator, denominator = record["numerator"], record["denominator"]
    if key == "cost_per_shipment" or unit.startswith("currency/"):
        basis = {
            "currency": "shipments",
            "currency/mile": "miles",
            "currency/pound": "lb",
            "currency/pallet": "pallets",
            "currency/cubic_foot": "ft³",
        }[unit]
        return amount(numerator, currency=currency), amount(denominator, basis)
    if key == "mean_delay" and unit in {"days", "hours"}:
        return amount(numerator, unit), amount(denominator, "shipments")
    return amount(numerator, "count"), amount(denominator, "count")


def metric(record, detail=False):
    key = record["id"]
    unit = record["unit"]
    if key == "cost_per_shipment":
        unit = "currency per shipment"
    lines = [
        amount(record["value"], unit, record["currency"], record["status"]),
        f"{record['eligible']:,} of {record['accepted']:,} eligible · {STATUS[record['status']]}",
    ]
    if detail:
        lines.extend([f"Method · {record['method']}", *record["limitations"]])
        if record["denominator"] is not None:
            num, den = ratio_operands(record)
            lines.append(f"Numerator {num} · Denominator {den}")
    elif record["limitations"]:
        lines.extend(record["limitations"])
    return entry(label(key), *lines, ref=f"analytics-{key}")


def coverage(fact):
    value = fact.get("coverage")
    if isinstance(value, list) and len(value) == 2:
        if fact.get("metric") == "gross_change":
            return f"Eligible shares · {amount(value[0], 'fraction')} to {amount(value[1], 'fraction')}"
        return f"Coverage · {value[0]:,} of {value[1]:,}"
    if isinstance(value, dict):
        return "Coverage · " + ", ".join(
            (
                f"eligible share {amount(v, 'fraction')}"
                if k == "fraction"
                else f"{k.replace('_', ' ')} {amount(v, 'count')}"
            )
            for k, v in sorted(value.items())
        )
    return None


def display_counts(counts):
    return ", ".join(f"{k.replace('_', ' ')} {n:,}" for k, n in sorted(counts.items())) or "none"


def detail_line(key, value, currency):
    if key.endswith("_bps"):
        return f"{label(key.removesuffix('_bps'))} · {amount(value, 'bps')}"
    units = {
        "shipment_hhi": "index 0–1",
        "shipment_share": "fraction",
        "on_time_rate": "fraction",
        "completion_rate": "fraction",
        "late_count": "count",
        "gap": "per_shipment",
        "cost_change": "currency",
        "net": "currency",
        "difference": "currency",
    }
    unit = units[key]
    formatted = amount(value, unit, currency if unit in {"per_shipment", "currency"} else None)
    return f"{label(key)} · {formatted}"


def interpretation_sections(data, currency, report_fallback=False):
    origin = data["origin"]
    if origin not in ("fallback", "openai", "fake"):
        raise ValueError("Unsupported interpretation origin")
    if report_fallback:
        message = (
            "BizAnalytic’s rules prepared this interpretation from the selected report evidence."
        )
    elif origin == "fallback":
        message = REASONS.get(data["reason"], "BizAnalytic’s rules prepared this interpretation.")
    elif origin == "openai":
        message = "An AI model selected the evidence focus. The validated business figures and wording come from BizAnalytic’s rules."
    else:
        message = "Generated by the local test provider."
    projection = data["projection"]
    facts = {f["ref"]: f for f in projection["facts"]}
    prefix = "interpretation-evidence-"

    def cite(ref):
        if ref not in facts:
            raise ValueError("Unknown interpretation citation")
        return dict(label=ref, target=prefix + ref)

    sections = [
        section(
            "Interpretation scope",
            [
                entry(
                    ORIGINS[origin],
                    message,
                    "Selected facts · " + display_counts(projection["selected"]),
                    "Omitted facts · " + display_counts(projection["omitted"]),
                    "Known groups · " + display_counts(projection["group_totals"]),
                    "Monthly coverage · " + display_counts(projection["monthly_groups"]),
                )
            ],
        )
    ]
    for key, heading in zip(SECTIONS, HEADINGS, strict=True):
        result = data["output"]["sections"][key]
        if result["status"] == "no_selected_evidence":
            items = [entry("Evidence selection", *result["limitations"])]
        else:
            items = [
                entry("Evidence", citations=[cite(ref) for ref in result["references"]]),
                entry(
                    "Interpretation", result["interpretation"], citations=[cite(result["focus"])]
                ),
                entry("Hypothesis for validation", result["hypothesis"]),
                entry("Recommendation", result["recommendation"]),
                entry("Validation and responsibility", result["validation"], result["role"]),
            ]
            items.extend(
                entry("Investigation", i["message"], citations=[cite(i["reference"])])
                for i in result["investigations"]
            )
            items.append(entry("Limitations", *result["limitations"]))
        sections.append(section(heading, items))

    entries = []
    for ref, fact in facts.items():
        entity = entity_label(
            data["private"].get(ref, {}), fact["category"] if fact.get("entity") else None
        )
        lines = [
            entity,
            amount(fact["value"], fact["unit"], fact["currency"], fact["status"]),
            " to ".join(fact["period"]),
            coverage(fact),
            STATUS[fact["status"]],
            fact["scope"],
            fact.get("limitation"),
        ]
        if fact.get("classification"):
            lines.extend(
                (
                    f"Financial classification · {fact['classification'].replace('_', ' ')}",
                    f"Amount basis · {fact['basis'] or 'unquantified'}",
                    f"Priority {fact['priority']} · Evidence strength {fact['strength']} · Effort {fact['effort']}",
                    "Overlap · " + (", ".join(fact["overlap"]) or "none listed"),
                    fact["validation"],
                )
            )
        if fact.get("proof"):
            feasible = fact["baseline_feasible"]
            proof = f"Outcome {fact['proof']} · Readiness level {fact['level']} · Baseline feasible {amount(feasible)}"
            lines.append(proof)
        if fact["metric"] == "signed_difference":
            lines.extend(
                (
                    f"Case {fact['comparison']} · Baseline {amount(fact['baseline'], currency=fact['currency'])}",
                    f"Modeled cost {amount(fact['optimized'], currency=fact['currency'])} · Net {fact['net']}",
                )
            )
        if fact["metric"] == "finding_count":
            lines.append("Portfolio financial aggregate unavailable.")
        items = fact.get("details", {})
        if items:
            lines.extend(detail_line(k, v, currency) for k, v in sorted(items.items()))
        entries.append(entry(f"{ref} · {label(fact['metric'])}", *lines, ref=prefix + ref))
    sections.append(section("Authorized interpretation evidence", entries))
    return sections


def header(kind, ctx):
    options = ctx["options"]
    return {
        "version": VERSION,
        "pdf_version": PDF_VERSION if kind == ADVANCED else None,
        "kind": kind,
        "title": dict(KINDS)[kind],
        "subtitle": f"{options['period_start']} to {options['period_end']} · {options['currency']}",
        "scope": f"{ctx['accepted']:,} accepted of {ctx['raw']:,} source records · {ctx['excluded']:,} excluded",
    }


def charge_share(group, network):
    observed, total = group["value"], network["value"]
    value = (
        ratio(Decimal(observed), Decimal(total))
        if observed is not None and total is not None
        else None
    )
    return amount(value, "fraction")


def analytics_sections(kind, evidence, groups, exclusions, matches):
    scalars = evidence["scalars"]
    detail = kind == ADVANCED
    metrics = [metric(scalars[key], detail) for key in CORE]
    methods = [
        "Observed gross charges exclude negative adjustments. Net expenditure is unavailable.",
        "Fuel and accessorial values describe charge exposure. Components can overlap totals.",
        "Completion and on-time delivery measure different populations.",
        "Verify coverage, comparability and contractual terms before action.",
    ]
    sections = [
        section(
            "Report basis",
            [
                entry("Scope and qualifications", *methods),
                entry(
                    "Data quality",
                    f"Source exclusions · {display_counts(exclusions)}",
                    f"Financial coverage · {scalars['gross_charges']['eligible']:,} of {scalars['shipment_count']['accepted']:,} accepted shipments.",
                    "Optional inputs are assessed separately for each measure.",
                ),
            ],
        ),
        section("Freight measures", metrics),
    ]
    for axis, ranked, total in groups:
        rows = [
            entry(
                entity_label({"dimension": axis, "label": name}),
                *(
                    line
                    for key in ("gross_charges", "cost_per_shipment", "shipment_count")
                    for line in (
                        label(key) + " · " + metric(values[key])["lines"][0],
                        metric(values[key])["lines"][1],
                    )
                ),
                "Share of all accepted shipments · " + metric(values["shipment_share"])["lines"][0],
                "Share of network gross observed charges · "
                + charge_share(values["gross_charges"], scalars["gross_charges"]),
                ref=f"analytics-{axis}-{index}",
            )
            for index, (name, values) in enumerate(ranked, 1)
        ]
        sections.append(
            section(
                axis.capitalize() + " expenditure",
                [
                    entry(
                        "Selection",
                        f"{len(rows):,} of {total:,} identified groups by eligible gross. {total - len(rows):,} omitted.",
                        f"Identified shipments {evidence['group_coverage'][axis]['identified']:,} of {scalars['shipment_count']['accepted']:,}.",
                        "Labels and observed totals may reflect different volume, service and shipment mix.",
                    ),
                    *rows,
                ],
            )
        )
    screen = evidence["screening"]
    sections.append(
        section(
            "Unusual charges",
            [
                entry(
                    "Screening coverage",
                    f"{screen['peer_rows']:,} peer-eligible shipments · {screen['flag_count']:,} method hits",
                    "IQR and MAD can flag the same charge. Flags support investigation only.",
                )
            ],
        )
    )
    if not detail:
        if screen["flag_count"]:
            next_check = "Review the flagged invoices against equivalent shipment terms. Any recovery requires separate validation."
        elif not screen["peer_rows"]:
            next_check = "Supply comparable equipment, weight, carrier, directed geography and inclusive charges before screening invoices."
        else:
            next_check = "Check peer coverage and sample size before drawing conclusions from an empty screening result."
        sections.append(
            section("Opportunity preview", [entry("Next invoice review step", next_check)])
        )
    if detail:
        sections.extend(
            screening_details(screen, matches, evidence["context"]["options"]["currency"])
        )
        sections.append(
            section(
                "Further analytical measures", [metric(scalars[k], True) for k in ADVANCED_METRICS]
            )
        )
        sections.append(
            section(
                "Negative financial adjustments",
                [
                    entry("Treatment", "Summarize categories separately. Categories can overlap."),
                    *(
                        metric(record, True)
                        for key, record in sorted(scalars.items())
                        if key.startswith("negative_")
                    ),
                ],
            )
        )
        selected = evidence["comparisons"][-12:]
        months = evidence["group_coverage"]["month"]
        entries = [
            entry(
                "Scope",
                f"Showing {len(selected)} of {len(evidence['comparisons'])} stored comparisons.",
                f"Month evidence includes {months['shown']:,} of {months['groups']:,} observed months.",
                "Monthly comparisons use shipment date. Missing months and unverified completeness limit interpretation.",
            )
        ]
        for change in selected:
            lines = [
                change["status"].replace("_", " ").capitalize(),
                change.get("reason"),
                *change["limitations"],
            ]
            if change["status"] == "available":
                for key in ("gross_charges", "cost_per_shipment", "shipment_count", "on_time_rate"):
                    points = change["changes"][key]
                    currency = points["currency"]
                    unit = "currency per shipment" if key == "cost_per_shipment" else points["unit"]
                    before, after = (amount(points[k], unit, currency) for k in ("before", "after"))
                    delta_unit = "percentage points" if unit == "fraction" else unit
                    difference = amount(points["absolute"], delta_unit, currency)
                    lines.append(f"{label(key)} · {before} to {after} · change {difference}")
                    if points["coverage"] and all(v is not None for v in points["coverage"]):
                        a, b = points["coverage"]
                        lines.append(
                            f"Eligible shares · {amount(a, 'fraction')} to {amount(b, 'fraction')}"
                        )
            entries.append(entry(f"{change['from']} to {change['to']}", *lines))
        sections.append(section("Monthly comparisons", entries))
    return sections


def screening_details(screen, matches, currency):
    if len(screen["findings"]) != screen["flag_count"]:
        raise ValueError("Incomplete screening population")
    flags = sorted(
        screen["findings"],
        key=lambda f: (
            Decimal(f["deviation"]).copy_abs().copy_negate(),
            f["source_row"],
            f["method"],
        ),
    )[:10]
    anomalies = [
        entry(
            "Selection",
            f"{len(flags)} of {screen['flag_count']:,} method hits, ordered by absolute peer deviation. {screen['flag_count'] - len(flags):,} omitted.",
            "Each hit is a screening observation. Verify the invoice and cohort before action.",
        )
    ]
    for n, flag in enumerate(flags, 1):
        currency = flag["currency"]
        anomalies.append(
            entry(
                f"Investigation {n} · {flag['method'].upper()}",
                entity_label({"dimension": "lane", "label": flag["cohort"]["lane"]}),
                f"Peer observations {flag['sample']:,} · Observed {amount(flag['observed'], currency=currency)}",
                f"Signed deviation from median {amount(flag['deviation'], currency=currency)}",
                f"Screening threshold {amount(flag['threshold'], currency=currency)}",
                *flag["limitations"],
                ref=f"analytics-screen-{n}",
            )
        )
    shortlist = sorted(matches, key=lambda m: (Decimal(m[1]).copy_negate(), encode(m[0])))[:6]
    peers = [
        entry(
            "Coverage",
            f"{len(shortlist)} shown of {len(matches):,} computed cohorts. {len(screen['matched_carriers']):,} detailed cohorts stored in analytics.",
            f"{screen['matched_count'] - len(shortlist):,} omitted. Ranking requires complete cohort detail.",
            "Order by descending matched mean gap. Confirm equivalent terms before comparing offers.",
        )
    ]
    for key, gap, eligible, carriers in shortlist:
        peers.append(
            entry(
                entity_label({"dimension": "lane", "label": key["lane"]}),
                f"Matched mean gap {amount(gap, 'currency per shipment', currency)}",
                f"{eligible:,} eligible shipments · {carriers:,} carriers · Mode {key['mode']}",
                REGISTRY["matched_cost_gap"].limitation,
            )
        )
    return [
        section("Indexed charge investigations", anomalies),
        section("Matched carrier comparisons", peers),
    ]


def optimization_section(executions):
    entries = [
        entry(
            "Model boundaries",
            "Planning cases use supplied rates, demand and service assumptions.",
            "Validate capacity, commitments, service and transition costs. Portfolio benefit unavailable.",
        )
    ]
    if not executions:
        entries.append(entry("Evidence selection", "No optimization evidence selected."))
    for number, batch in enumerate(executions.values(), 1):
        results = batch.get("results", [])
        if not results:
            entries.append(
                entry(
                    f"Execution {number}",
                    batch["outcome"].replace("_", " ").capitalize(),
                    "No verified allocation comparison is available.",
                )
            )
        for index, result in enumerate(results):
            scope = result["inputs"]
            baseline = result["baseline"]
            optimized = result.get("optimized", {})
            currency = scope["currency"]
            lines = [
                f"Scenario assumptions · {scope['assumptions']}",
                "Transition and implementation costs are unknown unless separately evidenced.",
                f"{scope['start']} to {scope['end']} · {currency}",
                f"Outcome {result['outcome']} · Readiness level {result['level']} · Verified {amount(result['verified'])}",
                f"Baseline feasible {amount(baseline['feasible'])} · Baseline {amount(baseline['cost'], currency=currency)}",
                f"Modeled cost {amount(optimized.get('cost'), currency=currency)}",
                f"Signed difference {amount(result.get('difference'), currency=currency)}",
                "Net benefit unestablished for this raw model comparison.",
            ]
            selected = batch["screening"].get("selected", {})
            for key, group in scope["cohorts"].items():
                lane = selected.get(key, {}).get("definition", {}).get("lane")
                lines.append(
                    f"{entity_label({'dimension': 'lane', 'label': lane})} · Demand {group['demand']:,} shipments · {group['terms']}"
                )
                lines.append(
                    f"Service target {amount(group['target'], 'bps')} · Qualification {amount(group['qualification'], 'bps')}"
                    if group["service"] != "na"
                    else "Service target not applicable"
                )
                for carrier, offer in sorted(group["offers"].items()):
                    assigned = (
                        optimized["cohorts"][key]["allocations"][carrier]["shipments"]
                        if result["verified"]
                        else None
                    )
                    lines.append(
                        f"{carrier} · Offer {amount(offer['cost'], 'contract rate', currency)} per shipment · Capacity {amount(offer['capacity'], 'count')} · Baseline {offer['baseline']:,} shipments · Modeled allocation {amount(assigned, 'shipments')}"
                    )
            if not baseline["feasible"]:
                lines.append("The infeasible baseline cannot establish a benefit.")
            if result["outcome"] == "feasible":
                lines.append("Verified incumbent. Optimality remains unproven.")
            if baseline["violations"]:
                lines.append("Baseline violations · " + ", ".join(baseline["violations"]))
            entries.append(
                entry(
                    f"Execution {number} · " + (f"Variation {index}" if index else "Base"),
                    *lines,
                    *result["diagnostics"],
                    *batch["limitations"],
                    ref=f"optimization-case-{number}-{index + 1}",
                )
            )
    return section("Optimization evidence", entries)


def opportunity_section(generation):
    if generation is None:
        return section(
            "Opportunity evidence",
            [entry("Evidence selection", "No opportunity evidence selected.")],
        )
    findings = generation["findings"]
    entries = [
        entry(
            "Coverage",
            f"{generation['count']:,} findings · {min(12, len(findings))} displayed in approved order · {max(0, len(findings) - 12):,} omitted",
            "Portfolio financial aggregate unavailable. Related findings may overlap.",
            "Rule outcomes · "
            + (
                ", ".join(
                    f"{k.replace('_', ' ')} {v}" for k, v in sorted(generation["outcomes"].items())
                )
                or "none"
            ),
        )
    ]
    if len(findings) != generation["count"]:
        raise ValueError("Incomplete opportunity population")
    for index, finding in enumerate(findings[:12], 1):
        financial = finding["financial"]
        title = RULES[finding["rule"]].title
        lines = [
            f"Priority {finding['priority']} · Evidence strength {finding['strength']} · Effort {finding['effort']}",
            " to ".join(finding["period"]),
            "Financial classification · " + financial["classification"].replace("_", " "),
            amount(financial["amount"], finding["amount_basis"], finding["currency"]),
            "Overlap · " + (display_counts({k: len(v) for k, v in finding["overlap"].items()})),
            coverage(finding),
            *dict.fromkeys(finding["assumptions"]),
            finding["condition"],
            finding["action"],
            finding["validation"],
            *finding["limitations"],
        ]
        entries.append(entry(title, *lines, ref=f"opportunity-finding-{index}"))
    return section("Opportunity evidence", entries)
