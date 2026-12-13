from collections import Counter, defaultdict
from decimal import Decimal

from .evidence import Results, encode, identity, ratio
from .metrics import quantile
from .observations import PEER_FIELDS
from .registry import PARAMETERS


def fences(values, method):
    n = len(values)
    if n < PARAMETERS[method + "_min"]:
        return "small_sample", None
    median = quantile(values, 50)
    if method == "iqr":
        q1, q3 = quantile(values, 25), quantile(values, 75)
        spread = q3 - q1
        width = Decimal(PARAMETERS["iqr_factor"]) * spread
        low, high = q1 - width, q3 + width
    else:
        spread = quantile(sorted(abs(x - median) for x in values), 50)
        width = Decimal(PARAMETERS["mad_factor"]) * spread / Decimal("0.67448975")
        low, high = median - width, median + width
    if not spread:
        return "zero_spread", None
    return "screened", dict(median=median, spread=spread, lower=low, upper=high)


def screen(rows, context):
    peers = defaultdict(list)
    for r in rows:
        key = r.peer(context["options"])
        if key:
            peers[key].append(r)
    coverage = Counter()
    findings = []
    matches = []
    total_matches = 0
    total_flags = 0
    for key in sorted(peers, key=encode):
        group = peers[key]
        values = sorted(r.cost for r in group)
        cohort = dict(zip(("lane", "mode", *PEER_FIELDS), key, strict=True))
        by_label = defaultdict(list)
        for r in group:
            by_label[r.carrier].append(r.cost)
        if len(by_label) > 1:
            total_matches += 1
            if (
                len(matches) < PARAMETERS["detail_limit"]
                and len(by_label) <= PARAMETERS["detail_limit"]
            ):
                means = {label: ratio(sum(v), len(v)) for label, v in sorted(by_label.items())}
                out = Results(context, {"dimension": "peer", "key": cohort}, len(group))
                out.add("matched_cost_gap", len(group), max(means.values()) - min(means.values()))
                matches.append(
                    {
                        "gap": out.metrics["matched_cost_gap"],
                        "means": means,
                        "counts": {k: len(v) for k, v in by_label.items()},
                    }
                )
        for method in ("iqr", "mad"):
            status, ref = fences(values, method)
            coverage[method + "_" + status] += len(group)
            if not ref:
                continue
            for r in group:
                if ref["lower"] <= r.cost <= ref["upper"]:
                    continue
                total_flags += 1
                source = r.row["source_row"]
                findings.append(
                    dict(
                        id=identity([context["signature"], method, source]),
                        method=method,
                        version="screen-1",
                        cohort=cohort,
                        sample=len(group),
                        observed=r.cost,
                        reference=ref,
                        threshold=ref["upper" if r.cost > ref["upper"] else "lower"],
                        deviation=r.cost - ref["median"],
                        source_row=source,
                        currency=context["options"]["currency"],
                        limitations=[
                            "Investigate only. Skew, missing attributes and service terms may explain variation."
                        ],
                    )
                )
    return dict(
        version="screen-1",
        peer_rows=sum(map(len, peers.values())),
        excluded_from_peers=len(rows) - sum(map(len, peers.values())),
        coverage=dict(coverage),
        findings=findings,
        flag_count=total_flags,
        matched_carriers=matches,
        matched_count=total_matches,
    )
