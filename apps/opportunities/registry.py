from dataclasses import dataclass

from django.conf import settings

ENGINE = "opportunities-1"
RULES_VERSION = "rules-1"
POLICY = "thresholds-1"
SCHEMA = "opportunity-evidence-1"
LIMITS = dict(rows=20000, executions=4, findings=250, bytes=8000000, seconds=60)
DEFAULTS = dict(minimum=3, coverage_bps=8000)
PRIORITIES = ("high", "medium", "low", "investigate")


class UnsupportedSize(ValueError):
    pass


def policy(terms=False, service=None, dependency=None):
    values = {**DEFAULTS, **getattr(settings, "OPPORTUNITY_THRESHOLDS", {})}
    if (
        set(values) != set(DEFAULTS)
        or any(type(v) is not int for v in values.values())
        or not 2 <= values["minimum"] <= LIMITS["rows"]
        or not 1 <= values["coverage_bps"] <= 10000
    ):
        raise ValueError("Invalid threshold policy")
    if type(terms) is not bool or any(
        x is not None and (type(x) is not int or not 0 <= x <= 10000) for x in (service, dependency)
    ):
        raise ValueError("Invalid targets")
    return dict(version=POLICY, **values, terms=terms, service=service, dependency=dependency)


@dataclass(frozen=True)
class Rule:
    title: str
    category: str
    metrics: str
    condition: str
    significance: str
    action: str
    validation: str
    limitation: str
    effort: str
    version: str = "1"


RULES = {
    "OPP-01": Rule(
        "Carrier cost disparity",
        "procurement",
        "matched_cost_gap",
        "Positive spread across qualified peer means",
        "Comparable historical prices differ",
        "Compare equivalent quotes for these carriers",
        "Confirm terms, eligibility and available capacity",
        "Past means establish no achievable rate",
        "medium",
    ),
    "OPP-02": Rule(
        "Lane unit cost increase",
        "lane",
        "cost_per_shipment",
        "Higher mean in the next complete month for the same carrier and peer",
        "The matched shipment price increased",
        "Review invoices and contract changes across these months",
        "Confirm service, dates, volumes and accessorial mix",
        "Mix and unmeasured terms may differ",
        "medium",
    ),
    "OPP-03": Rule(
        "Carrier allocation review",
        "allocation",
        "allocation-1",
        "Selected allocation scenario requires review",
        "Allocation restrictions affect procurement choices",
        "Evaluate the specified scenario and its binding constraints",
        "Validate feasibility, commitments and transition costs before considering a change",
        "Conditional scenario only. Proof status concerns the mathematical model",
        "high",
    ),
    "OPP-04": Rule(
        "Accessorial exposure",
        "charges",
        "accessorial_charges",
        "Positive observed distinct accessorial charges",
        "Separate charges warrant reconciliation",
        "Investigate the fee categories on the covered invoices",
        "Check agreed services and applicable tariff",
        "Exposure alone establishes no avoidability or recovery",
        "unknown",
    ),
    "OPP-05": Rule(
        "Unusual freight charge",
        "screening",
        "gross_charges",
        "A shipment crossed an approved peer fence",
        "The observation differs from matched peers",
        "Investigate the flagged invoice against the shipment record",
        "Confirm charge details and peer comparability",
        "Skew and missing attributes may explain the flag",
        "unknown",
    ),
    "OPP-06": Rule(
        "Carrier dependency",
        "resilience",
        "carrier_hhi carrier_top_share",
        "Single observed carrier or declared share ceiling exceeded",
        "Traffic depends on a limited set of identified labels",
        "Review contingency plans and alternate coverage",
        "Confirm carrier identity and operational relevance",
        "Shipment-based HHI measures concentration only",
        "medium",
    ),
    "OPP-07": Rule(
        "Delivery promise review",
        "service",
        "on_time_rate late_count completion_rate",
        "Observed late deliveries or missed declared target",
        "Observed promises were missed",
        "Investigate promise and delivery records",
        "Confirm clock, exclusions and responsibility",
        "Completion includes status information and cannot assign fault",
        "unknown",
    ),
    "OPP-08": Rule(
        "Modeled cost and service trade-off",
        "service",
        "allocation-1",
        "Cost and expected service move in the same direction",
        "A modeled choice exchanges cost for service",
        "Compare the alternative with required service commitments",
        "Verify expected service and rates before changing allocation",
        "Expected service is conditional and carries no guarantee",
        "high",
    ),
    "OPP-09": Rule(
        "Observed freight increase",
        "spend",
        "gross_charges cost_per_shipment shipment_count",
        "Gross or unit charge increased across complete months",
        "Volume and unit changes warrant reconciliation",
        "Compare demand, mix and unit charges",
        "Confirm month completeness and seasonal context",
        "Volume growth alone establishes no inefficiency",
        "unknown",
    ),
    "OPP-10": Rule(
        "Improve evidence coverage",
        "quality",
        "financial_coverage timeliness_coverage carrier_unidentified_count",
        "Coverage gaps restrict analysis",
        "Incomplete inputs limit supported decisions",
        "Obtain the listed missing evidence and validate a new version",
        "Verify source fields and commercial definitions",
        "Financial impact remains unknown",
        "low",
    ),
}
