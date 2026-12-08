from collections import Counter
from itertools import combinations

from apps.analytics.evidence import encode, identity, ratio

from .registry import LIMITS, PRIORITIES, RULES, SCHEMA, UnsupportedSize


def priority(code, strength, kind, amount, target):
    if strength == "limited":
        return "investigate", "Limited evidence requires investigation first"
    if strength == "strong" and (target or (kind == "conditional_net" and amount > 0)):
        return (
            "high",
            "Strong evidence with a missed declared target or supported positive conditional net",
        )
    if target or kind in ("conditional_reduction", "conditional_net"):
        return "medium", "Validate the declared target gap or conditional model before acting"
    if code == "OPP-10":
        return "low", "Obtain missing evidence to expand coverage"
    return "investigate", "Business materiality or operational effect remains unconfirmed"


def relationship(a, b, left, right):
    if a["id"] == b["id"]:
        return "duplicate"
    if a["scenario"] or b["scenario"]:
        if a["scenario"] and b["scenario"]:
            if a["scenario"] == b["scenario"]:
                return "overlapping"
            if a["period"] == b["period"] and left & right:
                return "mutually_exclusive"
        return "unknown"
    if not left or not right:
        return "unknown"
    if left.isdisjoint(right):
        return "independent"
    if left < right or right < left:
        return "nested"
    return "overlapping"


class Register:
    def __init__(self, pins):
        self.pins = pins
        self.ctx = pins["context"]
        self.options = self.ctx["options"]
        self.policy = pins["policy"]
        self.findings = {}
        self.populations = {}
        self.outcomes = {k: "insufficient_evidence" for k in RULES}
        self.scenarios = []
        self.adjustments = {}

    def assessed(self, code, status="not_triggered"):
        if self.outcomes[code] != "detected":
            self.outcomes[code] = status

    def add(
        self,
        code,
        scope,
        values,
        population,
        *,
        kind="unquantified",
        amount=None,
        strength="limited",
        target=False,
        period=None,
        scenario=None,
        limitations=(),
        assumptions=(),
        coverage=None,
    ):
        rule = RULES[code]
        period = period or [self.options["period_start"], self.options["period_end"]]
        pop = frozenset(population)
        pop_id = identity(sorted(pop))
        uid = identity(
            [self.pins["signature"], code, rule.version, scope, period, scenario, pop_id]
        )
        if uid in self.findings:
            return
        if len(self.findings) >= LIMITS["findings"]:
            raise UnsupportedSize
        rank, reason = priority(code, strength, kind, amount, target)
        self.outcomes[code] = "detected"
        self.populations[uid] = pop
        self.findings[uid] = dict(
            id=uid,
            rule=code,
            version=rule.version,
            title=rule.title,
            category=rule.category,
            scope=scope,
            condition=rule.condition,
            significance=rule.significance,
            references={
                "analysis": self.pins["analysis"],
                "population": pop_id,
                "scenario": scenario,
            },
            scenario=scenario,
            metrics=rule.metrics.split(),
            values=values,
            currency=self.options["currency"],
            period=period,
            coverage=coverage
            if coverage is not None
            else {
                "eligible": len(pop),
                "accepted": self.ctx["accepted"],
                "fraction": ratio(len(pop), self.ctx["accepted"]),
            },
            strength=strength,
            amount_basis=(
                None
                if amount is None
                else "per_shipment"
                if code in ("OPP-01", "OPP-02")
                or values.get("amount_metric") == "cost_per_shipment"
                else "scenario_total"
                if scenario
                else "observed_total"
            ),
            financial={
                "classification": kind,
                "amount": amount,
                "net": amount if kind == "conditional_net" else None,
            },
            assumptions=["Pinned source definitions and applied policy", *assumptions],
            limitations=[rule.limitation, *limitations],
            validation_status="required",
            action=rule.action,
            validation=rule.validation,
            effort=rule.effort,
            impact={
                "financial": "unknown",
                "operational": "target_gap" if target else "unknown",
                "strategic": "unknown",
            },
            priority=rank,
            explanation=reason,
            overlap={},
            status="new",
        )

    def finish(self):
        items = sorted(
            self.findings.values(),
            key=lambda f: (PRIORITIES.index(f["priority"]), f["rule"], f["id"]),
        )
        for a, b in combinations(items, 2):
            relation = relationship(a, b, self.populations[a["id"]], self.populations[b["id"]])
            for item, other in ((a, b), (b, a)):
                item["overlap"].setdefault(relation, []).append(other["id"])
        result = dict(
            schema=SCHEMA,
            pins=self.pins,
            outcomes=self.outcomes,
            findings=items,
            count=len(items),
            by_priority=dict(Counter(f["priority"] for f in items)),
            scenario_assessments=self.scenarios,
            adjustments=self.adjustments,
            financial_basis="Observed gross charges exclude negative adjustments. Adjustment categories can overlap. Net expenditure is unavailable.",
            aggregate={
                "amount": None,
                "reason": "No independently reconciled additive financial portfolio. Never sum alternatives, exposures or overlapping amounts.",
            },
        )
        if len(encode(result)) > LIMITS["bytes"]:
            raise UnsupportedSize
        return result


def public_projection(evidence):
    """Allowlisted facts only. Internal identifiers and source labels stay private."""
    if evidence["schema"] != SCHEMA:
        raise ValueError("Unsupported opportunity evidence")
    allowed = (
        "proof",
        "level",
        "baseline_feasible",
        "difference",
        "net_status",
        "net",
        "before_bps",
        "after_bps",
        "cost_change",
        "shipment_hhi",
        "shipment_share",
        "ceiling_bps",
        "target_bps",
        "on_time_rate",
        "completion_rate",
        "late_count",
        "gap",
        "bridge",
        "amount_metric",
        "missing",
    )
    return {
        "schema": SCHEMA,
        "financial_basis": evidence["financial_basis"],
        "adjustments": evidence["adjustments"],
        "by_priority": evidence["by_priority"],
        "count": evidence["count"],
        "aggregate": evidence["aggregate"],
        "items": [
            {
                k: f[k]
                for k in (
                    "id",
                    "rule",
                    "version",
                    "title",
                    "financial",
                    "amount_basis",
                    "overlap",
                    "validation_status",
                    "metrics",
                    "condition",
                    "explanation",
                    "period",
                    "currency",
                    "strength",
                    "priority",
                    "action",
                    "validation",
                    "limitations",
                    "coverage",
                )
            }
            | {"facts": {k: f["values"][k] for k in allowed if k in f["values"]}}
            for f in evidence["findings"]
        ],
    }
