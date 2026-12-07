from decimal import Decimal, localcontext

from apps.analytics.evidence import identity
from apps.analytics.observations import PEER_FIELDS, observe


def screen(records, context):
    groups = {}
    seen = eligible = financial = 0
    gross = Decimal(0)
    options = context["options"]
    for record in records:
        seen += 1
        row = observe(record, options)
        if row.cost is not None:
            financial += 1
            gross += row.cost
        peer = row.peer(options)
        if peer is None:
            continue
        eligible += 1
        key = identity([context["signature"], peer])
        if key not in groups:
            groups[key] = {
                "definition": dict(zip(("lane", "mode", *PEER_FIELDS), peer, strict=True)),
                "carriers": {},
                "rows": 0,
            }
        group = groups[key]
        group["rows"] += 1
        stats = group["carriers"].setdefault(row.carrier, {"rows": 0, "gross": Decimal(0)})
        stats["rows"] += 1
        stats["gross"] += row.cost
    if seen != context["accepted"]:
        raise ValueError("Input changed")
    with localcontext() as ctx:
        ctx.prec = 38
        for group in groups.values():
            means = []
            for stats in group["carriers"].values():
                stats["mean"] = stats["gross"] / stats["rows"]
                means.append(stats["mean"])
            group["historical_gap"] = max(means) - min(means) if len(means) > 1 else None
    return {
        "accepted": seen,
        "eligible": eligible,
        "excluded_rows": seen - eligible,
        "historical_gross": gross if financial else None,
        "financial_rows": financial,
        "groups": groups,
        "alternative_cohorts": sum(len(g["carriers"]) > 1 for g in groups.values()),
        "status": "screening"
        if any(len(g["carriers"]) > 1 for g in groups.values())
        else "insufficient_evidence",
    }
