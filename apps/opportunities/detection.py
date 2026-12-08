from collections import Counter, defaultdict
from decimal import Decimal, localcontext

from apps.analytics.comparisons import compare, period
from apps.analytics.evidence import identity, ratio
from apps.analytics.metrics import calculate
from apps.analytics.observations import observe
from apps.analytics.registry import REGISTRY

from .evidence import Register
from .financial import allocations
from .registry import LIMITS, UnsupportedSize


def ids(rows):
    return {r.row["source_row"] for r in rows}


def enough(reg, n):
    return (
        n >= reg.policy["minimum"] and 10000 * n >= reg.ctx["accepted"] * reg.policy["coverage_bps"]
    )


def network(reg, rows, metrics):
    def value(key):
        item = metrics.get(key)
        if item and item["version"] == reg.ctx["definitions"] and item["value"] is not None:
            return Decimal(item["value"])
        return None

    reg.adjustments = {key: value(key) for key in REGISTRY if key.startswith("negative_")}
    charges = [r for r in rows if "accessorial" in r.components]
    total = value("accessorial_charges")
    if total is not None and charges and reg.options["components_disjoint"]:
        reg.assessed("OPP-04")
        if total > 0:
            reg.add(
                "OPP-04",
                "network",
                {"accessorial_charges": total},
                ids(charges),
                kind="observed_exposure",
                amount=total,
                strength="strong" if len(charges) == len(rows) else "limited",
            )
    identified = [r for r in rows if r.carrier]
    share, hhi = value("carrier_top_share"), value("carrier_hhi")
    cap = reg.policy["dependency"]
    if share is not None and hhi is not None and enough(reg, len(identified)):
        reg.assessed("OPP-06")
        triggered = share == 1 if cap is None else share * 10000 > cap
        if triggered:
            reg.add(
                "OPP-06",
                "identified shipments",
                {
                    "shipment_hhi": hhi,
                    "shipment_share": share,
                    "ceiling_bps": cap,
                    "unidentified": len(rows) - len(identified),
                },
                ids(identified),
                strength="strong" if len(identified) == len(rows) else "moderate",
                target=cap is not None,
            )
    pairs = [r for r in rows if r.difference is not None]
    target = reg.policy["service"]
    rate, late = value("on_time_rate"), value("late_count")
    if rate is not None and late is not None and enough(reg, len(pairs)):
        reg.assessed("OPP-07")
        triggered = late > 0 if target is None else rate * 10000 < target
        if triggered:
            reg.add(
                "OPP-07",
                "delivery pairs",
                {
                    "on_time_rate": rate,
                    "late_count": late,
                    "target_bps": target,
                    "clock": reg.options["delivery_clock"],
                    "completion_rate": value("completion_rate"),
                    "status_counts": dict(Counter(r.status or "unknown" for r in rows)),
                    "conflicts": sum(r.conflict for r in rows),
                },
                ids(pairs),
                strength="strong"
                if len(pairs) == len(rows) and not any(r.conflict for r in rows)
                else "moderate",
                target=target is not None,
            )
    coverage = {
        "inclusive_charges": sum(r.cost is not None for r in rows),
        "identified_carrier": len(identified),
        "delivery_pairs": len(pairs),
        "exact_peers": sum(r.peer(reg.options) is not None for r in rows),
    }
    gaps = {
        k: len(rows) - n
        for k, n in coverage.items()
        if 10000 * n < len(rows) * reg.policy["coverage_bps"]
    }
    reg.assessed("OPP-10")
    if gaps:
        reg.add(
            "OPP-10",
            "accepted shipments",
            {"missing": gaps, "observed": coverage, "charge_basis": reg.options["charge_basis"]},
            ids(rows),
            strength="strong",
        )


def periods(reg, rows, dimension, scope, code):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row.month].append(row)
    previous = None
    for month, subset in sorted(buckets.items()):
        if len(subset) < reg.policy["minimum"] or any(r.cost is None for r in subset):
            previous = None
            continue
        metrics = calculate(subset, reg.ctx, "month", month)
        current = period(month, subset, metrics, reg.options, 100)
        if previous and not current["partial"] and not previous["partial"]:
            delta = compare(previous, current)
            if delta["status"] == "available":
                reg.assessed(code)
                changes = delta["changes"]
                unit = changes["cost_per_shipment"]["absolute"]
                gross = changes["gross_charges"]["absolute"]
                if unit > 0 or (dimension == "network" and gross > 0):
                    key = "cost_per_shipment" if code == "OPP-02" or gross <= 0 else "gross_charges"
                    values = {
                        k: changes[k]
                        for k in ("cost_per_shipment", "gross_charges", "shipment_count")
                    }
                    values.update(bridge=delta["bridge"], days=delta["days"], amount_metric=key)
                    reg.add(
                        code,
                        scope,
                        values,
                        ids(subset) | ids(buckets[previous["key"]]),
                        kind="descriptive_difference",
                        amount=changes[key]["absolute"],
                        period=[previous["key"], month],
                        strength="moderate",
                        limitations=delta["limitations"],
                    )
        previous = current


def peers(reg, rows):
    if not reg.policy["terms"]:
        for code in ("OPP-01", "OPP-02"):
            reg.assessed(code, "not_applicable")
        return
    groups = defaultdict(list)
    for row in rows:
        peer = row.peer(reg.options)
        if peer:
            groups[peer].append(row)
    if not enough(reg, sum(map(len, groups.values()))):
        return
    minimum = reg.policy["minimum"]
    for key, members in groups.items():
        by_carrier = defaultdict(list)
        for row in members:
            by_carrier[row.carrier].append(row)
        means = {}
        counts = {}
        selected = []
        for label, subset in sorted(by_carrier.items()):
            if len(subset) < minimum:
                continue
            periods(reg, subset, "peer", {"peer": key, "carrier": label}, "OPP-02")
            means[label] = ratio(sum(r.cost for r in subset), len(subset))
            counts[label] = len(subset)
            selected.extend(subset)
        if len(means) < 2 or len(selected) * 10000 < len(members) * reg.policy["coverage_bps"]:
            continue
        reg.assessed("OPP-01")
        gap = max(means.values()) - min(means.values())
        if gap > 0:
            reg.add(
                "OPP-01",
                {"peer": key},
                {"means": means, "counts": counts, "gap": gap, "peer_rows": len(members)},
                ids(selected),
                kind="descriptive_difference",
                amount=gap,
                strength="moderate",
                assumptions=[
                    "Owner confirmed equivalent service and charge terms within exact peers"
                ],
            )


def anomalies(reg, screening):
    if screening.get("version") != "screen-1":
        return
    if any(v for k, v in screening["coverage"].items() if k.endswith("_screened")):
        reg.assessed("OPP-05")
    if screening.get("flag_count") != len(screening["findings"]):
        raise ValueError("Incomplete anomaly evidence")
    hits = defaultdict(dict)
    for hit in screening["findings"]:
        if (
            hit["version"] != "screen-1"
            or hit["currency"] != reg.options["currency"]
            or hit["method"] not in ("iqr", "mad")
            or hit["id"] != identity([reg.ctx["signature"], hit["method"], hit["source_row"]])
        ):
            raise ValueError("Incompatible anomaly evidence")
        hits[hit["source_row"]][hit["id"]] = hit
    for row, methods in hits.items():
        reg.add(
            "OPP-05",
            {"observation": identity([reg.ctx["signature"], row])},
            {"methods": list(methods.values()), "coverage": screening["coverage"]},
            [row],
        )


def generate(pins, records, metrics, screening, executions):
    with localcontext() as ctx:
        ctx.prec = 38
        reg = Register(pins)
        if reg.ctx["accepted"] > LIMITS["rows"] or len(executions) > LIMITS["executions"]:
            raise UnsupportedSize
        rows = [observe(row, reg.options) for row in records]
        if not rows or len(rows) != reg.ctx["accepted"] or len(ids(rows)) != len(rows):
            raise ValueError("Source count mismatch")
        network(reg, rows, metrics)
        peers(reg, rows)
        periods(reg, rows, "network", "network", "OPP-09")
        anomalies(reg, screening)
        allocations(reg, executions)
        return reg.finish()
