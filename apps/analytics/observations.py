from dataclasses import dataclass
from decimal import Decimal

from apps.ingestion.capabilities import eligible_observation
from apps.ingestion.schema import CURRENCIES, DELIVERY_STATUS

from .registry import COMPONENTS, EXPOSURES, TOTAL


def lane_key(row):
    ends = []
    for side in ("origin", "destination"):
        city, region, postal, country = (
            row.get(f"{side}_{field}") or "" for field in ("city", "region", "postal", "country")
        )
        if not (city and country and (region or postal)):
            return None
        ends.append((country, region, postal, city))
    return tuple(ends)


def delay(row, options):
    if not eligible_observation("delivery_timeliness", row, options):
        return None
    suffix = {"calendar_date": "date", "timestamp": "at", "duration": "hours"}[
        options["delivery_clock"]
    ]
    diff = row["actual_delivery_" + suffix] - row["planned_delivery_" + suffix]
    if suffix == "date":
        return Decimal(diff.days)
    if suffix == "at":
        return (
            Decimal(diff.days * 86400 + diff.seconds) + Decimal(diff.microseconds) / 1000000
        ) / 3600
    return diff


@dataclass(slots=True)
class Observation:
    row: dict
    carrier: str
    lane: tuple | None
    mode: str
    date: str
    month: str
    cost: Decimal | None
    exposures: dict
    components: dict
    status: str | None
    conflict: bool
    difference: Decimal | None
    duration: Decimal | None
    candidate: bool

    def key(self, dimension):
        if dimension == "carrier_lane":
            return (self.carrier, self.lane) if self.carrier and self.lane else None
        if dimension == "carrier_mode":
            return (self.carrier, self.mode) if self.carrier else None
        return getattr(self, dimension)

    def peer(self, options):
        if (
            not self.lane
            or self.cost is None
            or not eligible_observation("anomaly_screening", self.row, options)
        ):
            return None
        # Require equipment and load magnitude. Keep optional characteristics exact.
        if not self.row.get("load_type") or (self.row.get("weight_lb") or 0) <= 0:
            return None
        if self.row.get("distance_mi") is not None and options["distance_basis"] == "unknown":
            return None
        return (self.lane, self.mode, *(self.row.get(k) for k in PEER_FIELDS))


PEER_FIELDS = (
    "load_type",
    "commodity",
    "weight_lb",
    "distance_mi",
    "volume_ft3",
    "pallet_count",
    "rate_type",
    "contract_rate_basis",
)


def observe(row, options):
    if options["currency"] not in CURRENCIES or row["currency"] != options["currency"]:
        raise ValueError("currency")

    def supports(key):
        return eligible_observation(key, row, options)

    cost = (
        row[TOTAL]
        if options["charge_basis"] == "inclusive" and supports("total_freight_expenditure")
        else None
    )
    exposures = {}
    if cost is not None:
        for unit, field in EXPOSURES.items():
            if unit == "mile" and (
                options["distance_basis"] not in ("actual", "planned")
                or not supports("cost_per_distance")
            ):
                continue
            if unit == "pound" and not supports("cost_per_weight"):
                continue
            if (row.get(field) or 0) > 0:
                exposures[unit] = row[field]
    components = {}
    checks = {
        "base": "base_freight_expenditure",
        "fuel": "fuel_surcharge_exposure",
        "accessorial": "accessorial_exposure",
    }
    for name, field in COMPONENTS.items():
        value = row.get(field)
        if name in checks:
            enabled = supports(checks[name])
        else:
            enabled = value is not None and value >= 0 and options["components_disjoint"]
        if enabled:
            components[name] = value
    status = row.get("delivery_status")
    if status not in DELIVERY_STATUS.values() or not supports("delivery_performance"):
        status = None
    conflict = bool(
        status
        and status != "delivered"
        and any(row.get("actual_delivery_" + s) is not None for s in ("date", "at", "hours"))
    )
    duration = None
    if options["delivery_clock"] == "duration" and row.get("delivery_status") in (
        None,
        "",
        "delivered",
    ):
        duration = row.get("actual_delivery_hours")
    day = row["shipment_date"].isoformat()
    candidate = supports("contract_rate_comparison") and (
        options["contract_charge_basis"] == "base" or cost is not None
    )
    return Observation(
        row,
        row.get("carrier") or "",
        lane_key(row),
        row["mode"],
        day,
        day[:7],
        cost,
        exposures,
        components,
        status,
        conflict,
        delay(row, options),
        duration,
        candidate,
    )
