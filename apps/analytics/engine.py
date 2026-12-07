from collections import defaultdict
from decimal import Context, localcontext

from .comparisons import compare, period
from .evidence import encode
from .metrics import calculate
from .observations import observe
from .registry import GROUPS, PARAMETERS, SCHEMA, TIME
from .screening import screen


def analyze(records, context):
    with localcontext(Context(prec=38)):
        rows = [observe(record, context["options"]) for record in records]
        if (
            not rows
            or len(rows) != context["accepted"]
            or context["raw"] != len(rows) + context["excluded"]
        ):
            raise ValueError("Unreconciled input")
        scalars = calculate(rows, context)
        gross = scalars["gross_charges"]["value"]
        limitations = [
            "Gross observed charges exclude adjustments. Net expenditure is unavailable.",
            "Label groups describe mix. Service requirements and commercial equivalence are unverified.",
            "Sparse or constant peer sets can prevent screening. Missing months are not zero.",
        ]
        if context["excluded"]:
            limitations.append("Source exclusions accepted. Coverage uses accepted shipments.")
        if scalars["status_conflict_count"]["value"]:
            limitations.append(
                "Status conflicts with actual evidence. These pairs are excluded from timeliness."
            )
        groups = {}
        series = {}
        coverage = {}
        comparisons = []
        for dimension in (*GROUPS, *TIME):
            buckets = defaultdict(list)
            for row in rows:
                key = row.key(dimension)
                if key:
                    buckets[key].append(row)
            limit = PARAMETERS[
                {"date": "date_limit", "month": "period_limit"}.get(dimension, "detail_limit")
            ]
            keys = sorted(buckets, key=encode)
            coverage[dimension] = {
                "identified": sum(map(len, buckets.values())),
                "groups": len(keys),
                "shown": min(limit, len(keys)),
            }
            if len(keys) > limit:
                limitations.append(
                    f"{dimension} detail truncated to first {limit} ordered keys. Aggregates retain all rows."
                )
            target = series if dimension in TIME else groups
            target[dimension] = []
            previous = None
            for key in keys[:limit]:
                subset = buckets[key]
                metrics = calculate(subset, context, dimension, key, gross)
                target[dimension].append({"key": key, "metrics": metrics})
                if dimension == "month":
                    current = period(
                        key, subset, metrics, context["options"], PARAMETERS["detail_limit"]
                    )
                    if previous:
                        comparisons.append(compare(previous, current))
                    previous = current
        screening = screen(rows, context)
        if not screening["peer_rows"]:
            limitations.append(
                "No eligible matched peers. Require inclusive cost, carrier, directed geography, equipment and positive weight."
            )
        if screening["matched_count"] > len(screening["matched_carriers"]):
            limitations.append(
                "Peer detail bounded. See full method-hit and matched cohort counts."
            )
        return dict(
            schema=SCHEMA,
            context=context,
            scalars=scalars,
            groups=groups,
            series=series,
            comparisons=comparisons,
            group_coverage=coverage,
            screening=screening,
            limitations=limitations,
        )
