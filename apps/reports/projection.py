"""Build presentation-1 only from the authorized assembly inputs, before sealing."""

from decimal import Decimal
from fractions import Fraction

from apps.interpretation.policy import SECTIONS
from apps.opportunities.registry import RULES

from .numbers import amount
from .policy import ADVANCED
from .presentation import STATUS, entity_label, label

VERSION = "presentation-1"
KPIS = {
    "shipment_count": "Accepted shipment count",
    "gross_charges": "Gross observed freight charges",
    "financial_coverage": "Financial data coverage",
    "cost_per_shipment": "Average eligible cost per shipment",
    "cost_per_mile": "Weighted cost per mile",
    "on_time_rate": "On-time delivery rate",
}
GROUP_METRICS = ("gross_charges", "cost_per_shipment", "shipment_count", "shipment_share")
MONTH_METRICS = ("gross_charges", "cost_per_shipment", "shipment_count", "on_time_rate")


def exact(value):
    return str(value) if isinstance(value, Decimal) else value


def quantity(key, value, unit, currency, status, ref):
    display_unit = "currency per shipment" if key == "cost_per_shipment" else unit
    return {
        "metric": key,
        "value": exact(value),
        "unit": unit,
        "currency": currency,
        "display": amount(value, display_unit, currency, status),
        "status": status,
        "status_label": STATUS.get(status, status.replace("_", " ").capitalize()),
        "ref": ref,
    }


def cell(record, ref):
    key = record["id"]
    item = quantity(key, record["value"], record["unit"], record["currency"], record["status"], ref)
    return item | {
        "label": KPIS.get(key, label(key)),
        "numerator": exact(record["numerator"]),
        "denominator": exact(record["denominator"]),
        "coverage": exact(record["coverage"]),
        "eligible": record["eligible"],
        "accepted": record["accepted"],
        "excluded": record["ineligible"],
        "coverage_display": f"{record['eligible']:,} of {record['accepted']:,} eligible",
        "limitations": list(record["limitations"]),
    }


def comparison(axis, ranked, total):
    rows = []
    for index, (name, metrics) in enumerate(ranked, 1):
        ref = f"analytics-{axis}-{index}"
        rows.append(
            {
                "label": entity_label({"dimension": axis, "label": name}),
                "ref": ref,
                "cells": [cell(metrics[key], ref) for key in GROUP_METRICS],
            }
        )
    return {
        "caption": axis.capitalize() + " groups by gross observed charges",
        "columns": [{"metric": key, "label": KPIS.get(key, label(key))} for key in GROUP_METRICS],
        "rows": rows,
        "shown": len(rows),
        "available": total,
        "omitted": total - len(rows),
        "note": "Observed gross charges exclude negative adjustments. Volume and service mix can differ.",
    }


def position(value, low, high):
    """Round a dimensionless coordinate; never use it to reconstruct evidence."""
    return round(100 * (value - low) / (high - low)) if high != low else 0


def monthly(changes):
    series = {}
    for metric in MONTH_METRICS:
        points = {}
        gaps = []
        for index, change in enumerate(changes, 1):
            ref = f"analytics-month-{index}"
            if change["status"] != "available":
                gaps.append(
                    {key: change[key] for key in ("from", "to", "status", "reason")} | {"ref": ref}
                )
                continue
            delta = change["changes"][metric]
            for side, month, coverage in zip(
                ("before", "after"), ("from", "to"), delta["coverage"], strict=True
            ):
                value = delta[side]
                existing = points.get(change[month])
                if existing is not None:
                    if existing["value"] != exact(value):
                        raise ValueError("Conflicting monthly evidence")
                    continue
                status = (
                    "missing"
                    if value is None
                    else "partial"
                    if coverage is not None and Decimal(coverage) < 1
                    else "available"
                )
                points[change[month]] = quantity(
                    metric, value, delta["unit"], delta["currency"], status, ref
                ) | {
                    "label": change[month],
                    "coverage": exact(coverage),
                    "limitations": change["limitations"],
                    "coverage_display": amount(coverage, "fraction"),
                }
        values = [Fraction(Decimal(p["value"])) for p in points.values() if p["value"] is not None]
        low, high = min([0, *values]), max([0, *values])

        for pt in points.values():
            if pt["value"] is not None:
                pt["scale"] = position(Fraction(Decimal(pt["value"])), low, high)
        key = "monthly_gross" if metric == "gross_charges" else "monthly_" + metric
        series[key] = {
            "metric": metric,
            "title": "Monthly " + label(metric).lower(),
            "points": list(points.values()),
            "zero_scale": position(0, low, high),
            "gaps": gaps,
            "note": "Shipment months only. Missing months are not zero. Completeness and mix can vary.",
        }
    return series


def metadata(document):
    analytical = [
        ("basis", "scope"),
        ("freight-measures", "analysis"),
        ("carriers", "analysis"),
        ("lanes", "analysis"),
        ("unusual-charges", "analysis"),
    ]
    if document["kind"] == ADVANCED:
        detailed = [
            ("charge-investigations", "analysis"),
            ("matched-carriers", "analysis"),
            ("further-measures", "analysis"),
            ("negative-adjustments", "analysis"),
            ("monthly-comparisons", "analysis"),
            ("optimization", "analysis"),
            ("opportunities", "opportunities"),
        ]
        descriptors = [
            ("interpretation-scope", "scope"),
            (SECTIONS[0], "summary"),
            *analytical,
            *detailed,
            *(
                (key, "action_plan" if key == SECTIONS[-1] else "interpretation")
                for key in SECTIONS[1:]
            ),
            ("authorized-evidence", "appendix"),
        ]
    else:
        descriptors = [*analytical, ("opportunity-preview", "analysis")]
    for (identifier, kind), part in zip(descriptors, document["sections"], strict=True):
        part.update(id=f"section-{identifier}", type=kind)
        if identifier == "monthly-comparisons":
            for index, item in enumerate(part["entries"][1:], 1):
                item["ref"] = f"analytics-month-{index}"
        elif identifier == "basis":
            part["entries"][1]["ref"] = "analytics-shipment_count"
    entries = [e for part in document["sections"] for e in part["entries"]]
    titles = {e["ref"]: e["title"] for e in entries if e["ref"]}
    if len(titles) != sum(bool(e["ref"]) for e in entries):
        raise ValueError("Duplicate report evidence reference")
    for e in entries:
        for citation in e["citations"]:
            citation["title"] = titles[citation["target"]]
    return titles


def build(document, evidence, groups, generation):
    titles = metadata(document)
    advanced = document["kind"] == ADVANCED
    kpis = [cell(evidence["scalars"][k], f"analytics-{k}") for k in KPIS]
    comparisons = {axis: comparison(axis, rows, total) for axis, rows, total in groups}
    findings = []
    for index, finding in enumerate(
        generation["findings"][:12] if advanced and generation else [], 1
    ):
        ref = f"opportunity-finding-{index}"
        financial = finding["financial"]
        status = "unavailable" if financial["amount"] is None else "available"
        item = quantity(
            finding["rule"],
            financial["amount"],
            finding["amount_basis"],
            finding["currency"],
            status,
            ref,
        )
        findings.append(
            item
            | {
                "title": RULES[finding["rule"]].title,
                "priority_label": str(finding["priority"]),
                "classification": financial["classification"],
                "classification_label": financial["classification"].replace("_", " "),
                "coverage": finding["coverage"],
                "limitations": finding["limitations"],
                "assumptions": finding["assumptions"],
                "condition": finding["condition"],
                "overlap_counts": {key: len(ids) for key, ids in finding["overlap"].items()},
            }
        )
    return {
        "version": VERSION,
        "kpis": kpis,
        "comparisons": comparisons,
        "opportunities": findings,
        "series": monthly(evidence["comparisons"][-12:]) if advanced else {},
        "references": titles,
    }
