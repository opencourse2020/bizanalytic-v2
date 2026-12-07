"""Executable definition metadata. See the corresponding versioned contract."""

from dataclasses import dataclass

ENGINE = "freight-1"
VERSION = "metrics-1"
SCHEMA = "evidence-1"
PARAMETERS = {
    "period": "shipment_month",
    "detail_limit": 100,
    "period_limit": 240,
    "date_limit": 1096,
    "row_limit": 20000,
    "iqr_min": 8,
    "mad_min": 9,
    "iqr_factor": "1.5",
    "mad_factor": "3.5",
}
GROUPS = ("carrier", "lane", "mode", "carrier_lane", "carrier_mode")
TIME = ("date", "month")
TOTAL = "total_freight_cost"
EXPOSURES = {
    "mile": "distance_mi",
    "pound": "weight_lb",
    "pallet": "pallet_count",
    "cubic_foot": "volume_ft3",
}
COMPONENTS = {
    "base": "base_freight_cost",
    "fuel": "fuel_surcharge",
    "accessorial": "accessorial_cost",
    "other": "other_surcharge",
}
GROSS = "Confirmed inclusive nonnegative total"
LABELS = "Source labels only. Mix and terms may differ."
LIMIT = "Observed gross charges only. No net or completeness claim."


@dataclass(frozen=True)
class Definition:
    meaning: str
    formula: str
    unit: str
    fields: tuple
    predicate: str
    limitation: str
    dimensions: tuple
    minimum: int
    version: str = VERSION
    missing: str = "Exclude missing inputs. Null without support or positive denominator."
    coverage: str = "Eligible / accepted within cohort"
    semantics: str = "Single shipment-v1 version, currency and confirmed options"


REGISTRY = {}


def define(key, formula, unit, fields, predicate, limitation=LIMIT, dimensions=GROUPS, minimum=1):
    assert key not in REGISTRY
    REGISTRY[key] = Definition(
        key.replace("_", " "),
        formula,
        unit,
        tuple(fields.split()),
        predicate,
        limitation,
        dimensions,
        minimum,
    )


for key in ("raw", "excluded"):
    define(
        key + "_count",
        "Version " + key + " rows",
        "rows",
        "source_row",
        "P5A reconciliation",
        "Source scope only",
        (),
    )
define(
    "shipment_count",
    "Count accepted",
    "shipments",
    "shipment_id",
    "All accepted",
    "Excludes rejected rows",
    GROUPS + TIME,
)
define(
    "shipment_share",
    "Group count / all accepted",
    "fraction",
    "shipment_id",
    "Accepted in group",
    LABELS,
    GROUPS + TIME,
)
define("financial_count", "Count eligible", "shipments", TOTAL, GROSS, dimensions=GROUPS + TIME)
define(
    "financial_coverage",
    "Financial count / accepted",
    "fraction",
    TOTAL,
    GROSS,
    dimensions=GROUPS + TIME,
)
define("gross_charges", "Sum inclusive totals", "currency", TOTAL, GROSS, dimensions=GROUPS + TIME)
define("gross_share", "Group gross / version gross", "fraction", TOTAL, GROSS, LABELS)
for key, method in (
    ("cost_per_shipment", "Sum / eligible count"),
    ("median_cost", "Median"),
    ("min_cost", "Min"),
    ("max_cost", "Max"),
    ("cost_sd", "Population SD"),
):
    define(
        key,
        method,
        "currency",
        TOTAL,
        GROSS,
        dimensions=GROUPS + ("month",) if key == "cost_per_shipment" else GROUPS,
        minimum=2 if key == "cost_sd" else 1,
    )
for name, field in {"reported": "reported_freight_cost", **COMPONENTS}.items():
    for stat in ("count", "value"):
        define(
            f"negative_{name}_{stat}",
            "Count" if stat == "count" else "Signed sum",
            "observations" if stat == "count" else "currency",
            field,
            "Observed field, count negatives" if stat == "count" else "Observed field < 0",
            "Separate adjustments. Categories may overlap.",
            (),
        )
for name, field in COMPONENTS.items():
    rule = "Mapped nonnegative " + name + ("" if name == "base" else ", confirmed distinct")
    define(
        name + "_charges", "Sum component", "currency", field, rule, "Never add to inclusive total"
    )
    if name in ("fuel", "accessorial"):
        define(
            name + "_exposure",
            "Component sum / total sum",
            "fraction",
            field + " " + TOTAL,
            rule + " and " + GROSS,
            "Same rows only",
        )
define(
    "accessorial_incidence",
    "Count positive / observed",
    "fraction",
    "accessorial_cost",
    "Distinct nonnegative accessorial",
    "Includes confirmed zeros",
)
for unit, field in EXPOSURES.items():
    rule = GROSS + " and positive " + field + (" with known basis" if unit == "mile" else "")
    define(
        "cost_per_" + unit,
        "Sum charges / sum exposure",
        "currency/" + unit,
        TOTAL + " " + field,
        rule,
        dimensions=GROUPS + ("month",),
    )
    for method in ("mean", "p25", "median", "p75"):
        define(
            f"shipment_{unit}_{method}",
            method + " of individual ratios",
            "currency/" + unit,
            TOTAL + " " + field,
            rule,
            "Equal shipment weight",
            (),
        )
for dim, field in (("carrier", "carrier"), ("lane", "origin_* destination_*")):
    for key, method, unit in (
        ("unidentified_count", "Count without key", "shipments"),
        ("unidentified_gross", "Sum without key", "currency"),
        ("active_count", "Distinct known keys", "labels"),
        ("top_share", "Max known count / known count", "fraction"),
        ("hhi", "Sum squared known shipment shares", "index 0–1"),
    ):
        define(
            dim + "_" + key,
            method,
            unit,
            field + (" " + TOTAL if unit == "currency" else ""),
            (
                "All accepted, count missing keys"
                if key == "unidentified_count"
                else "Missing key"
                if key == "unidentified_gross"
                else "Known directed lane or exact carrier label"
            )
            + (" and " + GROSS if unit == "currency" else ""),
            LABELS,
            ("lane",) if dim == "carrier" else (),
        )
for key, formula in (
    ("completed_count", "Count delivered"),
    ("completion_rate", "Delivered / recognized"),
    ("completion_coverage", "Recognized / accepted"),
):
    define(
        key,
        formula,
        "shipments" if key.endswith("count") else "fraction",
        "delivery_status",
        "Recognized status",
        "No timeliness inference",
        dimensions=GROUPS + ("month",),
    )
CLOCK = "planned_delivery_* actual_delivery_* delivery_status shipment_date"
PAIR = "P5A pair on confirmed clock"
for key, formula in (
    ("timeliness_count", "Count pairs"),
    ("timeliness_coverage", "Pairs / accepted"),
    ("on_time_count", "Count actual <= planned"),
    ("on_time_rate", "On time / pairs"),
    ("late_count", "Count actual > planned"),
    ("late_rate", "Late / pairs"),
    ("mean_delay", "Mean positive delay"),
    ("median_delay", "Median positive delay"),
    ("duration_sd", "Population SD of actual hours"),
    ("status_conflict_count", "Count noncompletion statuses with actual evidence"),
):
    rule = PAIR
    if "delay" in key:
        rule += " and late"
    if key == "duration_sd":
        rule = "Confirmed duration and actual hours with blank or delivered status"
    if key == "status_conflict_count":
        rule = "Recognized status, count conflicts with actual event"
    define(
        key,
        formula,
        "shipments"
        if key.endswith("count")
        else "hours"
        if key == "duration_sd"
        else "clock"
        if "delay" in key
        else "fraction",
        CLOCK,
        rule,
        "No grace or causal inference",
        dimensions=GROUPS + ("month",),
        minimum=2 if key == "duration_sd" else 1,
    )
define(
    "contract_candidates",
    "Count structurally eligible",
    "shipments",
    "contract_rate contract_rate_basis distance_mi weight_lb base_freight_cost total_freight_cost",
    "All accepted, count P5A contract pairs",
    "No term equivalence",
    (),
)
define(
    "contract_difference",
    "Unavailable",
    "currency",
    "contract_rate",
    "Requires commercial equivalence",
    "Terms absent in shipment-v1",
    (),
)
define(
    "matched_cost_gap",
    "Highest carrier mean minus lowest carrier mean",
    "currency",
    TOTAL
    + " carrier mode origin_* destination_* load_type commodity weight_lb distance_mi volume_ft3 pallet_count rate_type contract_rate_basis",
    "Two labels in exact peer cohort",
    "Descriptive, terms unverified",
    ("peer",),
    2,
)
