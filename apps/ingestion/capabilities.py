# Each predicate admits individual observations. No business KPI is calculated here.
def nonnegative(row, field):
    value = row.get(field)
    return value is not None and value >= 0


def spend(row, options):
    return nonnegative(row, "total_freight_cost")


def identified_lane(row, options):
    return spend(row, options) and all(
        row.get(f"{side}_country") and (row.get(f"{side}_postal") or row.get(f"{side}_region"))
        for side in ("origin", "destination")
    )


def positive(row, field):
    return row.get(field) is not None and row[field] > 0


def completed_observation(row, options):
    return row.get("delivery_status") not in (None, "", "unknown")


def delivery_pair(row, options):
    suffix = {"calendar_date": "date", "timestamp": "at", "duration": "hours"}.get(
        options["delivery_clock"]
    )
    if not suffix or row.get("delivery_status") not in (None, "", "delivered"):
        return False
    actual = row.get(f"actual_delivery_{suffix}")
    planned = row.get(f"planned_delivery_{suffix}")
    if actual is None or planned is None:
        return False
    if suffix == "date":
        return actual >= row["shipment_date"] and planned >= row["shipment_date"]
    return True


def contract_pair(row, options):
    target = {"all_in": "total_freight_cost", "base": "base_freight_cost"}.get(
        options["contract_charge_basis"]
    )
    if not target or not nonnegative(row, target) or not positive(row, "contract_rate"):
        return False
    basis = row.get("contract_rate_basis")
    if basis == "per_shipment":
        return True
    if basis in ("per_mile", "per_km"):
        return options["distance_basis"] != "unknown" and positive(row, "distance_mi")
    if basis in ("per_lb", "per_kg"):
        return positive(row, "weight_lb")
    return False


DEFINITIONS = {
    "shipment_count": (("shipment_id",), lambda r, o: True, "No accepted shipment records."),
    "total_freight_expenditure": (
        ("total_freight_cost",),
        spend,
        "Requires confirmed inclusive charges and nonnegative observations.",
    ),
    "base_freight_expenditure": (
        ("base_freight_cost",),
        lambda r, o: nonnegative(r, "base_freight_cost"),
        "Requires explicitly mapped, nonnegative base charges.",
    ),
    "cost_per_shipment": (
        ("total_freight_cost", "shipment_id"),
        spend,
        "Requires confirmed inclusive charges on accepted shipments.",
    ),
    "cost_per_distance": (
        ("total_freight_cost", "distance_mi"),
        lambda r, o: (
            spend(r, o) and o["distance_basis"] != "unknown" and positive(r, "distance_mi")
        ),
        "Requires compatible inclusive charges and positive distance with a confirmed distance basis.",
    ),
    "cost_per_weight": (
        ("total_freight_cost", "weight_lb"),
        lambda r, o: spend(r, o) and positive(r, "weight_lb"),
        "Requires compatible inclusive charges and positive weight.",
    ),
    "carrier_expenditure": (
        ("total_freight_cost", "carrier"),
        lambda r, o: spend(r, o) and bool(r.get("carrier")),
        "Requires inclusive charges and a carrier label on the same observations.",
    ),
    "lane_expenditure": (
        ("total_freight_cost", "origin_city", "destination_city"),
        identified_lane,
        "Requires inclusive charges and both directed locations identified by country and region or postal code.",
    ),
    "period_expenditure": (
        ("total_freight_cost", "shipment_date"),
        spend,
        "Requires inclusive charges dated in the declared reporting period.",
    ),
    "delivery_performance": (
        ("delivery_status",),
        completed_observation,
        "Requires recognized completion status observations. Completion is distinct from timeliness.",
    ),
    "delivery_timeliness": (
        ("planned_delivery_*", "actual_delivery_*"),
        delivery_pair,
        "Requires comparable planned and actual observations under the single declared delivery clock.",
    ),
    "fuel_surcharge_exposure": (
        ("fuel_surcharge",),
        lambda r, o: o["components_disjoint"] and nonnegative(r, "fuel_surcharge"),
        "Requires confirmed distinct shipper fuel surcharges. Carrier fuel expenditure is a separate field.",
    ),
    "accessorial_exposure": (
        ("accessorial_cost",),
        lambda r, o: o["components_disjoint"] and nonnegative(r, "accessorial_cost"),
        "Requires confirmed distinct accessorial charges.",
    ),
    "contract_rate_comparison": (
        ("contract_rate", "contract_rate_basis"),
        contract_pair,
        "Requires a positive contract rate and matching charge basis and exposure units.",
    ),
    "anomaly_screening": (
        ("total_freight_cost", "carrier", "mode", "origin_city", "destination_city"),
        lambda r, o: identified_lane(r, o) and bool(r.get("carrier")),
        "P5B must confirm comparable cohorts, data sufficiency and method thresholds.",
    ),
    "carrier_optimization": (
        ("total_freight_cost", "carrier", "mode", "origin_city", "destination_city"),
        lambda r, o: identified_lane(r, o) and bool(r.get("carrier")),
        "P5C still needs appropriate demand, feasible alternatives, comparable rates, capacities, service and commitments.",
    ),
}


def eligible_observation(capability, row, options):
    """Apply the published coverage predicate to a normalized row dictionary."""
    return bool(DEFINITIONS[capability][1](row, options))


def assess(rows, options, blockers):
    advisory = {"anomaly_screening", "carrier_optimization", "contract_rate_comparison"}
    results = {}
    for key, (fields, predicate, reason) in DEFINITIONS.items():
        matched = sum(bool(predicate(row, options)) for row in rows)
        status = "unsupported"
        if matched and not blockers:
            status = "structural_only" if key in advisory else "supported"
        results[key] = {
            "status": status,
            "supported": status == "supported",
            "required_fields": list(fields),
            "eligible_rows": matched,
            "accepted_rows": len(rows),
            "reason": "Resolve blocking validation issues before use."
            if blockers
            else ""
            if status == "supported"
            else reason,
            "limitations": [reason]
            if status == "structural_only"
            else ["Use the eligible subset and report its coverage."]
            if 0 < matched < len(rows)
            else [],
            "semantic_requirements": reason,
        }
    return results
