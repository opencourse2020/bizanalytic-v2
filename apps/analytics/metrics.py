from collections import Counter

from .evidence import Results, ratio
from .registry import COMPONENTS, EXPOSURES, TIME


def quantile(ordered, p):
    # Linear interpolation at (n - 1) * p / 100.
    index, remainder = divmod((len(ordered) - 1) * p, 100)
    if not remainder:
        return ordered[index]
    return ordered[index] + (ordered[index + 1] - ordered[index]) * remainder / 100


def dispersion(values):
    if len(values) < 2:
        return None
    mean = ratio(sum(values), len(values))
    return (sum((x - mean) ** 2 for x in values) / len(values)).sqrt()


def concentration(out, rows, dimension):
    counts = Counter(r.key(dimension) for r in rows if r.key(dimension))
    n = counts.total()
    unknown = [r for r in rows if not r.key(dimension)]
    costs = [r.cost for r in unknown if r.cost is not None]
    prefix = dimension + "_"
    out.add(prefix + "unidentified_count", len(rows), len(unknown))
    out.add(prefix + "unidentified_gross", len(costs), sum(costs) if costs else None)
    out.add(prefix + "active_count", n, len(counts) if n else None)
    out.fraction(prefix + "top_share", n, max(counts.values(), default=0), n)
    out.fraction(prefix + "hhi", n, sum(x * x for x in counts.values()), n * n)


def service(out, rows):
    statuses = [r.status for r in rows if r.status]
    completed = statuses.count("delivered")
    n = len(statuses)
    out.add("completed_count", n, completed if n else None)
    out.fraction("completion_rate", n, completed, n)
    out.fraction("completion_coverage", n, n, len(rows))
    out.add("status_conflict_count", n, sum(r.conflict for r in rows) if n else None)
    differences = [r.difference for r in rows if r.difference is not None]
    late = sorted(x for x in differences if x > 0)
    m = len(differences)
    out.add("timeliness_count", m, m)
    out.fraction("timeliness_coverage", m, m, len(rows))
    for name, count in (("late", len(late)), ("on_time", m - len(late))):
        out.add(name + "_count", m, count if m else None)
        out.fraction(name + "_rate", m, count, m)
    out.fraction("mean_delay", len(late), sum(late), len(late))
    out.add("median_delay", len(late), quantile(late, 50) if late else None)
    durations = [r.duration for r in rows if r.duration is not None]
    out.add("duration_sd", len(durations), dispersion(durations))


def charges(out, rows, network):
    if network:
        for name, field in {"reported": "reported_freight_cost", **COMPONENTS}.items():
            observed = [r.row[field] for r in rows if r.row.get(field) is not None]
            negative = [v for v in observed if v < 0]
            out.add(f"negative_{name}_count", len(observed), len(negative) if observed else None)
            out.add(f"negative_{name}_value", len(negative), sum(negative) if negative else None)
    for name in COMPONENTS:
        amounts = [r.components[name] for r in rows if name in r.components]
        out.add(name + "_charges", len(amounts), sum(amounts) if amounts else None)
        if name in ("fuel", "accessorial"):
            paired = [r for r in rows if r.cost is not None and name in r.components]
            out.fraction(
                name + "_exposure",
                len(paired),
                sum(r.components[name] for r in paired),
                sum(r.cost for r in paired),
            )
        if name == "accessorial":
            out.fraction(
                "accessorial_incidence", len(amounts), sum(x > 0 for x in amounts), len(amounts)
            )


def efficiency(out, rows, network):
    for unit in EXPOSURES:
        paired = [r for r in rows if unit in r.exposures]
        n = len(paired)
        out.fraction(
            "cost_per_" + unit,
            n,
            sum(r.cost for r in paired),
            sum(r.exposures[unit] for r in paired),
        )
        if network:
            values = sorted(r.cost / r.exposures[unit] for r in paired)
            out.fraction(f"shipment_{unit}_mean", n, sum(values), n)
            for method, p in (("p25", 25), ("median", 50), ("p75", 75)):
                out.add(f"shipment_{unit}_{method}", n, quantile(values, p) if n else None)


def calculate(rows, context, dimension="network", key=None, network_gross=None):
    size = len(rows)
    network = dimension == "network"
    out = Results(context, {"dimension": dimension, "key": key}, size)
    out.add("shipment_count", size, size)
    if network:
        for field in ("raw", "excluded"):
            out.add(field + "_count", size, context[field])
        candidates = sum(r.candidate for r in rows)
        out.add("contract_candidates", size, candidates)
        out.add("contract_difference", 0, None, reason="Commercial equivalence unverified")
    else:
        out.fraction("shipment_share", size, size, context["accepted"])
    costs = sorted(r.cost for r in rows if r.cost is not None)
    n = len(costs)
    gross = sum(costs) if n else None
    out.add("financial_count", n, n)
    out.fraction("financial_coverage", n, n, size)
    out.add("gross_charges", n, gross)
    if dimension == "date":
        return out.metrics
    if dimension not in TIME and not network:
        out.fraction("gross_share", n, gross, network_gross)
    out.fraction("cost_per_shipment", n, gross, n)
    efficiency(out, rows, network)
    service(out, rows)
    if dimension == "month":
        return out.metrics
    for stat, val in (
        ("median_cost", quantile(costs, 50) if n else None),
        ("min_cost", costs[0] if n else None),
        ("max_cost", costs[-1] if n else None),
        ("cost_sd", dispersion(costs)),
    ):
        out.add(stat, n, val)
    charges(out, rows, network)
    if network or dimension == "lane":
        concentration(out, rows, "carrier")
    if network:
        concentration(out, rows, "lane")
    return out.metrics
