import json
from decimal import Decimal

from apps.analytics.evidence import encode

from .policy import SECTIONS, VERSIONS
from .projection import QUALIFICATIONS

# Each lens selects a locally authored investigation. Numbers and qualifications never come from prose.
GUIDE = {
    "executive": (
        "Operations lead",
        "Coverage determines which freight decisions the evidence can support.",
        "Missing activity could skew the apparent mix.",
        "Reconcile accepted shipments with dispatch totals.",
        "Confirm period boundaries and exclusions.",
    ),
    "financial": (
        "Finance lead",
        "Gross and unit charges inform different budget decisions.",
        "Changes could reflect demand, shipment mix or fee composition.",
        "Reconcile material invoice components against the agreed tariff.",
        "Confirm currency, inclusive scope and adjustments separately.",
    ),
    "carrier": (
        "Procurement lead",
        "Shipment dependency can constrain negotiating flexibility.",
        "Different equipment or service commitments could explain price dispersion.",
        "Compare like-for-like offers and review contingency capacity.",
        "Verify carrier identities, service equivalence and current quotes.",
    ),
    "lane": (
        "Network planner",
        "Directional expenditure can guide which corridors to review first.",
        "Load characteristics and volume could drive differences.",
        "Inspect matched loads on the cited corridors.",
        "Validate direction, equipment, service and distance basis.",
    ),
    "service": (
        "Service manager",
        "Promise reliability and shipment completion answer different operational questions.",
        "Missing timestamps or differing promise clocks could affect coverage.",
        "Review delivery pairs and reconcile conflicting statuses.",
        "Confirm the promise clock and exclusions before assessing performance.",
    ),
    "prescriptive": (
        "Transport planner",
        "A modeled allocation can inform a feasibility review.",
        "Capacity or service assumptions could change the preferred allocation.",
        "Inspect baseline violations and compare each sensitivity with its base.",
        "Verify commitments, service and transition costs before considering a change.",
    ),
    "opportunity": (
        "Operations lead",
        "The register guides investigations in the approved order.",
        "Shared populations may explain related findings.",
        "Review the first applicable finding and its overlap links.",
        "Confirm operational evidence before implementation.",
    ),
    "actions": (
        "Operations lead",
        "Management decisions depend on verified scope.",
        "Outstanding evidence gaps could affect priorities.",
        "Assign evidence reconciliation to the relevant functional owners.",
        "Then evaluate commercially comparable alternatives with operations and finance.",
    ),
}


def choices(data):
    available = {}
    for section in SECTIONS:
        items = [f for f in data["facts"] if f["category"] == section]
        if section == "actions":
            items = [f for f in data["facts"] if "priority" in f][:1] or data["facts"][:1]
        if section == "opportunity" and len(items) > 1:
            items = items[1:2]
        available[section] = [f["ref"] for f in items] or ["absent"]
    return available


def obj(properties):
    return dict(
        type="object", properties=properties, required=list(properties), additionalProperties=False
    )


def schema(options):
    def enum(items):
        return dict(type="string", enum=items)

    return obj(
        {
            "version": enum([VERSIONS["schema"]]),
            **{
                s: obj(
                    dict(
                        focus=enum(refs),
                        lens=enum(["investigate", "validate"]),
                        retain_limits=enum(["all"]),
                    )
                )
                for s, refs in options.items()
            },
        }
    )


def fallback(options):
    return dict(
        version=VERSIONS["schema"],
        **{
            s: dict(focus=refs[0], lens="investigate", retain_limits="all")
            for s, refs in options.items()
        },
    )


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def validate(raw, options, limit):
    if type(raw) is not str or len(raw.encode()) > limit:
        raise ValueError
    plan = json.loads(raw, object_pairs_hook=unique)
    if (
        type(plan) is not dict
        or set(plan) != {"version", *SECTIONS}
        or plan["version"] != VERSIONS["schema"]
    ):
        raise ValueError
    for s in SECTIONS:
        item = plan[s]
        if (
            type(item) is not dict
            or set(item) != {"focus", "lens", "retain_limits"}
            or item["focus"] not in options[s]
            or item["lens"] not in ("investigate", "validate")
            or item["retain_limits"] != "all"
        ):
            raise ValueError
    return plan


def decision_points(facts):
    """Use observed signs and explicit eligibility only, without inferring materiality."""
    points = []
    for f in facts:
        metric = f["metric"]
        value = f["value"]
        if metric == "financial_coverage" and (value is None or Decimal(value) < 1):
            message = "Resolve missing inclusive charges before using gross as a budget baseline."
        elif metric == "timeliness_coverage" and (value is None or Decimal(value) < 1):
            message = "Check missing promise pairs before generalizing service performance."
        elif metric == "screen-1" and value:
            message = "Check flagged invoices against matched shipments. Multiple methods can flag the same charge."
        elif metric == "gross_change" and value is not None:
            message = "Reconcile the monthly difference against demand and mix before changing rate assumptions."
        elif metric == "carrier_unidentified_count" and value:
            message = "Resolve unidentified carrier labels before reviewing concentration."
        elif metric == "signed_difference":
            if f["proof"] == "infeasible":
                message = (
                    "Review joint restrictions before comparing costs. The scenario is infeasible."
                )
            elif f["baseline_feasible"] is False:
                message = "Correct the infeasible baseline before treating either plan as a commercial alternative."
            elif value is None:
                message = "Obtain a verified allocation before using this comparison."
            elif Decimal(value) <= 0:
                message = "The modeled comparison shows no positive cost reduction. Review service trade-offs independently."
            else:
                message = "Validate transition costs and service capacity before acting on the conditional difference."
        elif "priority" in f:
            message = f["action"] + ". " + f["validation"] + "."
        else:
            continue
        points.append({"reference": f["ref"], "message": message})
    return points


def render(data, plan):
    sections = {}
    registry = {f["ref"]: f for f in data["facts"]}
    points = decision_points(data["facts"])
    for section in SECTIONS:
        choice = plan[section]
        focus = registry.get(choice["focus"])
        refs = [k for k, f in registry.items() if f["category"] == section]
        if section == "actions":
            refs = [choice["focus"]]
        relevant = [p for p in points if p["reference"] in refs]
        if section in ("executive", "actions"):
            first_by_category = {}
            for point in points:
                first_by_category.setdefault(registry[point["reference"]]["category"], point)
            relevant = list(first_by_category.values())
            refs = list(dict.fromkeys([*refs, *(p["reference"] for p in relevant)]))
        if not focus:
            sections[section] = dict(
                status="no_selected_evidence",
                references=[],
                limitations=["No supporting case selected for interpretation."],
            )
            continue
        role, meaning, alternative, action, check = GUIDE[section]
        if focus.get("action"):
            action, check = focus["action"], focus["validation"]
        if focus["value"] is None and focus["status"] != "detected":
            meaning = "The selected measure cannot support a quantified comparison."
            action = "Establish the missing inputs or eligibility before comparison."
        if focus["metric"] == "finding_count" and focus["value"] == 0:
            action = "Review coverage and suppressed checks before drawing conclusions from an empty register."
        if section == "prescriptive":
            if focus.get("baseline_feasible") is False:
                meaning = "The baseline violates constraints. Its cost cannot establish a feasible benefit."
                action = "Resolve the baseline violations and recheck demand before comparing allocations."
            elif focus.get("proof") == "feasible":
                meaning = "The verified incumbent supports a conditional comparison. Optimality remains open."
            elif focus.get("proof") == "optimal":
                meaning = "The verified optimum applies to the selected scenario. Assess the cost direction before changing assignments."
            elif focus.get("proof") == "infeasible":
                action = "Review the joint capacity, service and commitment restrictions."
        if section == "financial" and focus["metric"] == "accessorial_charges":
            action = (
                "Sample invoices against fee schedules and confirm which services were requested."
            )
        if section == "service" and focus["metric"] == "on_time_rate":
            action = (
                "Check matched promise and delivery records before evaluating service remedies."
            )
        if choice["lens"] == "validate":
            action = "Start with the prerequisite review. " + action
        sections[section] = dict(
            status="supported",
            investigations=relevant,
            references=refs,
            focus=choice["focus"],
            interpretation=meaning,
            hypothesis=alternative,
            recommendation=action,
            validation=check,
            role=role,
            limitations=[
                QUALIFICATIONS.get(section, QUALIFICATIONS["executive"]),
                focus.get("limitation", focus["scope"]),
            ],
        )
    return dict(version=plan["version"], sections=sections)


def deterministic(data):
    options = choices(data)
    return render(data, validate(encode(fallback(options)), options, 12000))
