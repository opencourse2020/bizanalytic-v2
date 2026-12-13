from calendar import monthrange
from collections import Counter
from datetime import date

from .evidence import encode, ratio

MEASURES = (
    "shipment_count",
    "gross_charges",
    "cost_per_shipment",
    "cost_per_mile",
    "cost_per_pound",
    "cost_per_pallet",
    "cost_per_cubic_foot",
    "completion_rate",
    "on_time_rate",
    "late_rate",
)
SEMANTICS = (
    "currency",
    "charge_basis",
    "distance_basis",
    "delivery_clock",
    "components_disjoint",
    "contract_charge_basis",
)


def change(before, after):
    if before is None or after is None:
        return {
            "before": before,
            "after": after,
            "absolute": None,
            "percent": None,
            "reason": "Missing observation",
        }
    delta = after - before
    return {
        "before": before,
        "after": after,
        "absolute": delta,
        "percent": ratio(100 * delta, before),
        "reason": None if before else "Zero baseline",
    }


def period(key, rows, metrics, options, limit):
    year, month = map(int, key.split("-"))
    start = max(date(year, month, 1), date.fromisoformat(options["period_start"]))
    end = min(
        date(year, month, monthrange(year, month)[1]), date.fromisoformat(options["period_end"])
    )
    mixes = {}
    for dim in ("carrier", "lane", "mode"):
        counts = Counter(r.key(dim) or None for r in rows)
        mixes[dim] = counts if len(counts) <= limit else None
    return dict(
        key=key,
        days=(end - start).days + 1,
        partial=start.day != 1 or end.day != monthrange(year, month)[1],
        index=year * 12 + month,
        metrics=metrics,
        mixes=mixes,
        options=options,
    )


def compare(before, after):
    result = {
        "from": before["key"],
        "to": after["key"],
        "limitations": [
            "Observed shipment months. Completeness unverified. Mix shifts are descriptive."
        ],
    }
    if any(before["options"][k] != after["options"][k] for k in SEMANTICS):
        return {
            **result,
            "status": "incompatible",
            "reason": "Currency or confirmed semantics differ",
        }
    if after["index"] != before["index"] + 1:
        return {**result, "status": "insufficient_data", "reason": "Missing intervening months"}
    if before["partial"] or after["partial"]:
        result["limitations"].append("Partial declared month")
    if before["days"] != after["days"]:
        result["limitations"].append("Unequal days. No time normalization.")
    changes = {
        k: change(before["metrics"][k]["value"], after["metrics"][k]["value"]) for k in MEASURES
    }
    for key, delta in changes.items():
        left = before["metrics"][key]
        right = after["metrics"][key]
        delta.update(
            unit=left["unit"],
            currency=left["currency"],
            coverage=[left["coverage"], right["coverage"]],
        )
    mix = {}
    for dim, left in before["mixes"].items():
        right = after["mixes"][dim]
        if left is None or right is None:
            result["limitations"].append(dim + " mix exceeds detail budget")
            continue
        mix[dim] = [
            {"key": k, **change(ratio(left[k], left.total()), ratio(right[k], right.total()))}
            for k in sorted(left.keys() | right.keys(), key=encode)
        ]
    result.update(
        status="available",
        changes=changes,
        mix=mix,
        days=[before["days"], after["days"]],
        version="monthly-1",
    )
    a, b = before["metrics"], after["metrics"]
    if all(m["financial_count"]["value"] == m["shipment_count"]["value"] for m in (a, b)):
        volume = (b["shipment_count"]["value"] - a["shipment_count"]["value"]) * a[
            "cost_per_shipment"
        ]["value"]
        result["bridge"] = {
            "volume": volume,
            "unit_and_mix": changes["gross_charges"]["absolute"] - volume,
        }
    return result
