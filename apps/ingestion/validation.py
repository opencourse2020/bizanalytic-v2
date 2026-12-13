import re
from collections import defaultdict

from .capabilities import assess
from .normalize import InvalidValue, normalize, numeric, text
from .schema import ALIASES, MONEY_FIELDS

RULES = {
    "required_missing": (
        "error",
        "A required observation is unavailable.",
        "Map and fill the required field.",
    ),
    "required_blank": (
        "error",
        "A required mapped value is blank.",
        "Supply a value in the source.",
    ),
    "invalid_identifier": (
        "error",
        "Shipment identity exceeds the supported length.",
        "Use a stable short shipment reference.",
    ),
    "invalid_date": (
        "warning",
        "A date is absent from the supported calendar or format.",
        "Use a valid ISO date or confirm the slash-date order.",
    ),
    "invalid_timestamp": (
        "warning",
        "A timestamp needs an explicit UTC offset.",
        "Provide ISO timestamps with Z or a numeric offset.",
    ),
    "date_format_unconfirmed": (
        "blocking",
        "A slash-date could be month-first or day-first.",
        "Confirm the date order and validate again.",
    ),
    "outside_period": (
        "error",
        "The shipment date falls outside the declared period.",
        "Correct the date or widen the declared scope.",
    ),
    "currency_invalid": (
        "error",
        "The row currency is unknown.",
        "Provide a supported currency code.",
    ),
    "mixed_currency": (
        "blocking",
        "The source includes a currency different from the declaration.",
        "Separate currencies into different datasets.",
    ),
    "mode_unknown": (
        "error",
        "Transport mode is missing or unrecognized.",
        "Map an approved mode or supply a uniform default.",
    ),
    "negative_charge": (
        "warning",
        "A negative amount was retained as a possible adjustment.",
        "Confirm adjustment and inclusion semantics before using it in analysis.",
    ),
    "zero_observation": (
        "info",
        "An explicit zero was retained.",
        "Confirm whether the zero represents a genuine observation.",
    ),
    "invalid_money": (
        "warning",
        "A monetary value could not be interpreted.",
        "Check grouping, currency markers and decimal conventions.",
    ),
    "invalid_number": (
        "warning",
        "A numeric observation could not be interpreted.",
        "Correct formatting, sign or magnitude.",
    ),
    "unknown_unit": (
        "warning",
        "A unit is unknown or was not confirmed.",
        "Map a supported per-row unit or confirm a file default.",
    ),
    "negative_measure": (
        "warning",
        "An operational exposure cannot be negative.",
        "Correct the source measurement.",
    ),
    "invalid_location": (
        "warning",
        "A location label is malformed.",
        "Supply a city and a supported country-code field.",
    ),
    "location_ambiguous": (
        "limitation",
        "The location lacks distinguishing geography.",
        "Map country and region or postal code.",
    ),
    "carrier_missing": (
        "limitation",
        "A carrier label is missing.",
        "Supply carrier identity to enable carrier analysis.",
    ),
    "invalid_label": (
        "warning",
        "An optional text label exceeds the supported length.",
        "Shorten or leave the label unmapped.",
    ),
    "delivery_status_unknown": (
        "warning",
        "Delivery status is unrecognized.",
        "Use a documented completion status.",
    ),
    "delivery_inconsistent": (
        "warning",
        "The status and delivery evidence conflict, or delivery precedes shipment.",
        "Confirm the correct status, clock and delivery evidence.",
    ),
    "rate_basis_missing": (
        "limitation",
        "The contract-rate basis is not confirmed.",
        "Map or confirm the contract-rate unit.",
    ),
    "formula_unsupported": (
        "warning",
        "A spreadsheet formula or Excel error cell is unavailable.",
        "Export values from the system of record and upload a values-only file.",
    ),
    "charge_inclusion_unconfirmed": (
        "limitation",
        "The reported charge cannot establish all-in expenditure.",
        "Confirm an inclusive shipment amount or keep spend capabilities unavailable.",
    ),
    "duplicate_shipment_id": (
        "error",
        "A shipment identifier occurs more than once.",
        "Export one record per shipment or explicitly accept excluding the matching group.",
    ),
    "exact_duplicate_row": (
        "error",
        "Two source records contain identical mapped source row values.",
        "Review duplicate exports before accepting partial results.",
    ),
    "possible_invoice_line_grain": (
        "error",
        "Repeated shipment IDs have conflicting row values.",
        "Consolidate to one shipment upstream and reconcile charge basis.",
    ),
    "no_accepted_rows": (
        "blocking",
        "No shipment records meet the required checks.",
        "Correct mapping, data or declared scope and validate again.",
    ),
}
SPEND = (
    "total_freight_expenditure",
    "cost_per_shipment",
    "cost_per_distance",
    "cost_per_weight",
    "carrier_expenditure",
    "lane_expenditure",
    "period_expenditure",
    "anomaly_screening",
    "carrier_optimization",
)
AFFECTED = {
    "reported_freight_cost": SPEND,
    "base_freight_cost": ("base_freight_expenditure", "contract_rate_comparison"),
    "distance": ("cost_per_distance", "contract_rate_comparison"),
    "weight": ("cost_per_weight", "contract_rate_comparison"),
    "carrier": ("carrier_expenditure", "anomaly_screening", "carrier_optimization"),
    "fuel_surcharge": ("fuel_surcharge_exposure",),
    "accessorial_cost": ("accessorial_exposure",),
    "contract_rate_basis": ("contract_rate_comparison",),
    "delivery_status": ("delivery_performance", "delivery_timeliness"),
}


class Issues:
    def __init__(self):
        self.groups = {}

    def add(self, code, field="", row=None, *, required=False):
        severity, message, correction = RULES[code]
        if required and severity in ("warning", "limitation"):
            severity = "error"
        key = (code, field)
        issue = self.groups.setdefault(
            key,
            {
                "rule_id": code,
                "severity": severity,
                "field": field,
                "sample_rows": [],
                "count": 0,
                "message": message,
                "correction": correction,
                "blocks_finalization": severity == "blocking",
                "affected_capabilities": list(
                    SPEND
                    if code == "charge_inclusion_unconfirmed"
                    else AFFECTED.get(
                        field,
                        ("delivery_timeliness",)
                        if field.startswith(("actual_delivery_", "planned_delivery_"))
                        else (),
                    )
                ),
                "disables_capabilities": list(SPEND)
                if code == "charge_inclusion_unconfirmed"
                else [],
            },
        )
        issue["count"] += 1
        if row is not None and len(issue["sample_rows"]) < 5:
            issue["sample_rows"].append(row)

    @property
    def blocked(self):
        return any(issue["blocks_finalization"] for issue in self.groups.values())


def _presence(rows, columns):
    totals = {}
    for field in ALIASES:
        if field not in columns:
            totals[field] = {"mapped": False}
            continue
        index = columns[field]
        values = {"mapped": True, "null": 0, "blank": 0, "present": 0, "unavailable": 0}
        for row in rows:
            cell = row.cells[index]
            status = (
                "unavailable"
                if index in row.formula_columns
                else "null"
                if cell is None
                else "blank"
                if not text(cell)
                else "present"
            )
            values[status] += 1
        totals[field] = values
    return totals


def _foreign_amount(row, columns, options, issues):
    currency_index = columns.get("currency")
    value = text(row.cells[currency_index]).upper() if currency_index is not None else ""
    foreign = bool(re.fullmatch(r"[A-Z]{3}", value) and value != options["currency"])
    if foreign:
        issues.add("mixed_currency", "currency", row.number)
    for field in MONEY_FIELDS:
        if field not in columns:
            continue
        value = row.cells[columns[field]]
        if not text(value):
            continue
        try:
            numeric(value, options["decimal_style"], options["currency"])
        except InvalidValue as exc:
            if exc.code == "mixed_currency":
                issues.add(exc.code, field, row.number)
                foreign = True
    return foreign


def validate(parsed, snapshot):
    columns, options = snapshot["columns"], snapshot["options"]
    rows = parsed.rows
    issues = Issues()
    groups = defaultdict(list)
    for row in rows:
        identifier = row.cells[columns["shipment_id"]]
        if text(identifier):
            groups[str(identifier).strip()].append(row)
    duplicates = set()
    for matches in groups.values():
        if len(matches) <= 1:
            continue
        by_values = defaultdict(list)
        for row in matches:
            by_values[(row.cells, row.formula_columns)].append(row.number)
            duplicates.add(row.number)
            issues.add("duplicate_shipment_id", "shipment_id", row.number)
        for numbers in by_values.values():
            if len(numbers) > 1:
                for number in numbers:
                    issues.add("exact_duplicate_row", "shipment_id", number)
        if len(by_values) > 1:
            for row in matches:
                issues.add("possible_invoice_line_grain", "shipment_id", row.number)
    if options["charge_basis"] != "inclusive":
        issues.add("charge_inclusion_unconfirmed", "reported_freight_cost")
    accepted = []
    excluded = defaultdict(int)
    for row in rows:
        if _foreign_amount(row, columns, options, issues):
            excluded["mixed_currency"] += 1
            continue
        if row.number in duplicates:
            excluded["duplicate_shipment_id"] += 1
            continue
        observation = normalize(row, columns, options, issues)
        if observation is None:
            excluded["invalid_required_observation"] += 1
        else:
            accepted.append(observation)
    if not accepted:
        issues.add("no_accepted_rows")
    summary = {
        "issues": list(issues.groups.values()),
        "blocked": issues.blocked,
        "exclusions": dict(excluded),
        "field_presence": _presence(rows, columns),
    }
    return accepted, summary, assess(accepted, options, issues.blocked)
