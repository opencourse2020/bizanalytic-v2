import re
from copy import deepcopy
from datetime import date
from decimal import Decimal

from django.conf import settings

from apps.analytics.evidence import encode

SOURCE_CHOICES = (("quote", "Quote"), ("contract", "Contract"), ("hypothesis", "Hypothesis"))
SOURCE_VALUES = tuple(value for value, _ in SOURCE_CHOICES)
NA = "na"
MODEL = "allocation-1"
INPUT = "scenario-1"
OUTPUT = "optimization-1"
DEFAULTS = {"cohorts": 30, "alternatives": 200, "variables": 200, "variations": 4, "seconds": 5}


class Invalid(ValueError):
    pass


class Size(Invalid):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def limits():
    values = {**DEFAULTS, **getattr(settings, "OPTIMIZATION_LIMITS", {})}
    for key, maximum in DEFAULTS.items():
        require(
            type(values[key]) is int and 1 <= values[key] <= maximum, "Invalid processing limit"
        )
    return values


def keys(obj, fields):
    require(isinstance(obj, dict) and set(obj) == set(fields.split()), "Expected fields: " + fields)


def label(value):
    require(
        isinstance(value, str)
        and 0 < len(value) <= 240
        and value.strip() == value
        and value.isprintable(),
        "Supply a nonempty label or evidence reference",
    )


def number(value, maximum=100000, optional=False):
    if optional and value == NA:
        return
    require(
        type(value) is int and 0 <= value <= maximum, "Use bounded whole shipments or basis points"
    )


def price(value):
    require(
        isinstance(value, str) and re.fullmatch(r"[0-9]{1,6}(?:[.][0-9]{1,4})?", value),
        "Supply nonnegative decimal cost text with up to four places",
    )
    return int(Decimal(value) * 10000)


def day(value):
    require(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), "Use ISO dates")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise Invalid("Invalid calendar date") from None


def validate_case(s, currency, budget):
    keys(s, "currency basis unit start end assumptions provenance totals cohorts")
    require(
        s["currency"] == currency and s["basis"] == "inclusive" and s["unit"] == "shipments",
        "Use the analytical currency, inclusive charges and shipment counts",
    )
    start, end = day(s["start"]), day(s["end"])
    require(start <= end, "Invalid planning period")
    label(s["assumptions"])
    label(s["provenance"])
    totals, groups = s["totals"], s["cohorts"]
    require(
        isinstance(totals, dict) and isinstance(groups, dict) and groups,
        "Declare cohorts and network capacities",
    )
    if len(groups) > budget["cohorts"]:
        raise Size("Reduce the confirmed cohort scope")
    carriers = set()
    count = demand = 0
    for key, g in groups.items():
        label(key)
        keys(g, "demand target qualification service terms offers")
        number(g["demand"])
        demand += g["demand"]
        for field in ("target", "qualification"):
            number(g[field], 10000, True)
        service = g["service"]
        require(service in (NA, "on_time_bps"), "Use one on-time service definition per cohort")
        if service == NA:
            require(g["target"] == g["qualification"] == NA, "Service terms missing")
        label(g["terms"])
        offers = g["offers"]
        require(isinstance(offers, dict) and offers, "Supply carrier alternatives")
        count += len(offers)
        if count > min(budget["alternatives"], budget["variables"]):
            raise Size("Reduce the number of proposed alternatives")
        for carrier, a in offers.items():
            label(carrier)
            carriers.add(carrier)
            keys(
                a,
                "eligible cost source reference effective expiry capacity minimum share quality baseline",
            )
            require(type(a["eligible"]) is bool, "Confirm each carrier's lane eligibility")
            price(a["cost"])
            require(
                a["source"] in SOURCE_VALUES,
                "Explicit comparable rate source required",
            )
            label(a["reference"])
            require(
                day(a["effective"]) <= start and day(a["expiry"]) >= end,
                "Rate must cover the planning period",
            )
            for field in ("capacity", "minimum"):
                number(a[field], optional=True)
            number(a["share"], 10000, True)
            if service == NA:
                require(a["quality"] == NA, "Conflicting service declaration")
            else:
                number(a["quality"], 10000)
            number(a["baseline"])
        require(
            sum(a["baseline"] for a in offers.values()) == g["demand"],
            "Baseline must cover identical demand",
        )
    require(set(totals) == carriers, "Declare every total capacity, including explicit na")
    for value in totals.values():
        number(value, optional=True)
    require(demand <= 100000, "Combined demand exceeds numerical budget")


def cases(payload, currency, budget):
    keys(payload, "base variations")
    require(len(encode(payload)) <= 200000, "Scenario input too large")
    base = payload["base"]
    validate_case(base, currency, budget)
    variations = payload["variations"]
    require(isinstance(variations, list), "Supply a variation list")
    if len(variations) > budget["variations"]:
        raise Size("Too many variations")
    result = [base]
    for item in variations:
        keys(item, "cohort carrier field value assumption")
        label(item["assumption"])
        case = deepcopy(base)
        case["assumptions"] = item["assumption"]
        key, c, field = item["cohort"], item["carrier"], item["field"]
        label(key)
        label(c)
        require(
            field in ("cost", "capacity", "total", "target", "share"), "Unsupported sensitivity"
        )
        if field == "total":
            require(key == NA and c in case["totals"], "Unknown network carrier")
            case["totals"][c] = item["value"]
        else:
            require(key in case["cohorts"], "Unknown sensitivity cohort")
            group = case["cohorts"][key]
            if field == "target":
                require(c == NA, "Target applies to the cohort")
                group[field] = item["value"]
            else:
                require(c in group["offers"], "Unknown carrier")
                offer = group["offers"][c]
                offer[field] = item["value"]
                if field == "cost":
                    offer["source"] = "hypothesis"
        validate_case(case, currency, budget)
        result.append(case)
    return result
