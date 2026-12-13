"""English commercial display labels. Call only after evidence and decisions are final."""

from decimal import ROUND_HALF_EVEN, Decimal, localcontext

from apps.ingestion.schema import CURRENCIES

COUNT_UNITS = {"count", "rows", "shipments", "observations", "labels", "method hits", "findings"}
EXPOSURE_UNITS = {"mile": "mile", "pound": "lb", "pallet": "pallet", "cubic_foot": "ft³"}
MISSING = {
    "not_applicable": "Not applicable",
    "insufficient_data": "Insufficient evidence",
    "no_model": "No modeled allocation",
}


def amount(value, unit=None, currency=None, status=None):
    """Format one typed evidence value. Percentage-point inputs are differences of fractions."""
    if value is None:
        return MISSING.get(status, "Unavailable")
    if value == "na":
        return "Not applicable"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if not isinstance(value, (int, str, Decimal)):
        raise TypeError("Display requires an exact numerical input")
    number = Decimal(value)
    if not number.is_finite():
        raise ValueError("Display requires finite evidence")
    prefix = suffix = ""
    places = 2
    trim = False
    shift = 0
    if currency is not None:
        if currency not in CURRENCIES:
            raise ValueError("Unsupported report currency")
        prefix = "$" if currency == "USD" else currency + " "
        places = 0 if currency == "JPY" else 2
        if unit and unit.startswith("currency/"):
            basis = EXPOSURE_UNITS[unit.split("/")[1]]
            suffix = "/" + basis
            places = 4 if basis == "lb" else 2
        elif unit == "contract rate":
            places, trim = 4, True
        elif unit in {"currency per shipment", "per_shipment", "scenario_total", "observed_total"}:
            suffix = " " + unit.removeprefix("currency ").replace("_", " ")
        elif unit not in {None, "currency"}:
            raise ValueError("Incompatible currency unit")
    elif unit in {"fraction", "percent", "bps", "percentage points"}:
        shift = {"fraction": 2, "percentage points": 2, "percent": 0, "bps": -2}[unit]
        suffix = " percentage points" if unit == "percentage points" else "%"
    elif unit in {"index 0–1", "coefficient"}:
        places = 4
    elif unit in COUNT_UNITS:
        if number != number.to_integral_value():
            raise ValueError("Nonintegral count")
        places = 0
        suffix = "" if unit == "count" else " " + unit
    elif unit in {"hours", "days", "miles", "lb", "pallets", "ft³"}:
        trim, suffix = True, " " + unit
    else:
        raise ValueError(f"Unsupported report unit {unit!r}")

    with localcontext() as ctx:
        ctx.prec = max(len(number.as_tuple().digits), number.adjusted() + shift + places + 2, 28)
        magnitude = number.copy_abs().scaleb(shift)
        quantum = Decimal(1).scaleb(-places)
        rounded = magnitude.quantize(quantum, rounding=ROUND_HALF_EVEN)
        tiny = bool(magnitude and not rounded)
        digits = format(quantum if tiny else rounded, f",.{places}f")
    if trim and "." in digits:
        digits = digits.rstrip("0").rstrip(".")
    sign = "−" if number < 0 else "+" if unit == "percentage points" and number else ""
    if tiny:
        direction = "negative" if number < 0 else "positive"
        return f"{direction}, magnitude <{prefix}{digits}{suffix}"
    return f"{sign}{prefix}{digits}{suffix}"
