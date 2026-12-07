from decimal import Decimal, localcontext

from .inputs import NA
from .solver import solve


def bounds(case):
    issues = []
    total = 0
    for g in case["cohorts"].values():
        demand = g["demand"]
        total += demand
        available = committed = 0
        best = 0
        for c, a in g["offers"].items():
            cap = min([demand] + [v for v in (case["totals"][c], a["capacity"]) if v != NA])
            if a["share"] != NA:
                cap = min(cap, demand * a["share"] // 10000)
            if not a["eligible"] or (
                g["qualification"] != NA and a["quality"] < g["qualification"]
            ):
                cap = 0
            minimum = 0 if a["minimum"] == NA else a["minimum"]
            if minimum > cap:
                issues.append("Commitment exceeds permitted allocation")
            committed += minimum
            available += cap
            if cap and a["quality"] != NA:
                best = max(best, a["quality"])
        if committed > demand or available < demand:
            issues.append("Cohort bounds cannot meet demand")
        if demand and g["target"] != NA and best < g["target"]:
            issues.append("Service target exceeds available quality")
    if NA not in case["totals"].values() and sum(case["totals"].values()) < total:
        issues.append("Insufficient network capacity")
    for c, cap in case["totals"].items():
        if (
            cap != NA
            and sum(
                a["minimum"]
                for g in case["cohorts"].values()
                if (a := g["offers"].get(c)) and a["minimum"] != NA
            )
            > cap
        ):
            issues.append("Shared commitments exceed carrier capacity")
    return sorted(set(issues))


def evaluate(case, allocation):
    # Check original restrictions independently of the MILP and its derived bounds.
    cost = Decimal(0)
    usage = dict.fromkeys(case["totals"], 0)
    cohorts = {}
    violations = set()

    def slack(name, value):
        if value < 0:
            violations.add(name)
        return value

    for key, g in case["cohorts"].items():
        demand = g["demand"]
        assigned = quality = 0
        details = {}
        for c, a in g["offers"].items():
            x = allocation[key, c]
            assigned += x
            usage[c] += x
            cost += Decimal(a["cost"]) * x
            if x < 0 or (x and not a["eligible"]):
                violations.add("eligibility")
            if x and g["qualification"] != NA and a["quality"] < g["qualification"]:
                violations.add("qualification")
            if a["quality"] != NA:
                quality += x * a["quality"]
            details[c] = {
                "shipments": x,
                "share": Decimal(x) / demand if demand else None,
                "capacity_slack": slack("capacity", a["capacity"] - x)
                if a["capacity"] != NA
                else None,
                "minimum_slack": slack("minimum", x - a["minimum"]) if a["minimum"] != NA else None,
                "share_slack": slack("share", a["share"] * demand // 10000 - x)
                if a["share"] != NA
                else None,
            }
        if assigned != demand:
            violations.add("demand")
        cohorts[key] = {
            "allocations": details,
            "demand_residual": demand - assigned,
            "modeled_bps": Decimal(quality) / demand if demand and g["service"] != NA else None,
            "service_slack_bps_shipments": slack("target", quality - g["target"] * demand)
            if g["target"] != NA
            else None,
        }
    network = {
        c: {
            "used": n,
            "slack": slack("total", case["totals"][c] - n) if case["totals"][c] != NA else None,
        }
        for c, n in usage.items()
    }
    return {
        "cost": cost,
        "cohorts": cohorts,
        "network": network,
        "feasible": not violations,
        "violations": sorted(violations),
    }


def optimize(case, seconds, backend=solve):
    with localcontext() as ctx:
        ctx.prec = 38
        baseline = {
            (key, c): a["baseline"]
            for key, g in case["cohorts"].items()
            for c, a in g["offers"].items()
        }
        before = evaluate(case, baseline)
        result = {
            "inputs": case,
            "baseline": before,
            "verified": False,
            "diagnostics": bounds(case),
        }
        if result["diagnostics"]:
            return dict(result, outcome="infeasible")
        status, raw, objective = backend(case, seconds)
        if status == "infeasible":
            result["diagnostics"] = [
                "Joint constraints are infeasible. Review service, capacity and commitments together."
            ]
        if status == "time_limit":
            result["diagnostics"] = ["Time limit reached without a validated integer allocation."]
        if status not in ("optimal", "feasible"):
            return dict(result, outcome=status)
        failed = dict(
            result, outcome="processing_failure", diagnostics=["Independent validation failed"]
        )
        if set(raw) != set(baseline):
            return failed
        allocation = {}
        for key, value in raw.items():
            if (
                not value.is_finite()
                or value < 0
                or value > 100000
                or abs(value - value.to_integral_value()) > Decimal("0.000001")
            ):
                return failed
            allocation[key] = int(value.to_integral_value())
        after = evaluate(case, allocation)
        if not after["feasible"] or after["cost"] * 10000 != objective:
            return failed
        diff = before["cost"] - after["cost"]
        if status == "optimal" and before["feasible"] and diff < 0:
            return failed
        return dict(
            result,
            outcome=status,
            verified=True,
            optimized=after,
            comparison="conditional" if before["feasible"] else "infeasible_baseline",
            difference=diff,
            percent=100 * diff / before["cost"] if before["cost"] > 0 else None,
            changes={
                k: {c: allocation[k, c] - baseline[k, c] for c in g["offers"]}
                for k, g in case["cohorts"].items()
            },
        )
