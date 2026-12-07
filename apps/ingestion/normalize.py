import re
import unicodedata
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from .schema import (
    CURRENCIES,
    DELIVERY_STATUS,
    DISTANCE_FACTORS,
    MODES,
    MONEY_FIELDS,
    RATE_BASES,
    REQUIRED,
    VOLUME_FACTORS,
    WEIGHT_FACTORS,
)

SIX = Decimal("0.000001")
MAX_DECIMAL = Decimal("100000000000000")
LOCAL_DATE = re.compile(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})\Z")
STAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})\Z"
)
SYMBOLS = {
    "€": {"EUR"},
    "£": {"GBP"},
    "$": {"USD", "CAD", "AUD", "NZD", "MXN"},
    "¥": {"JPY", "CNY"},
    "₹": {"INR"},
}
TEXT_FIELDS = ("customer_reference", "carrier", "load_type", "commodity", "rate_type")
LOC_FIELDS = tuple(
    f"{direction}_{part}"
    for direction in ("origin", "destination")
    for part in ("city", "region", "postal", "country")
)


class InvalidValue(ValueError):
    def __init__(self, code):
        self.code = code


def text(value):
    return " ".join(unicodedata.normalize("NFKC", str(value)).split()) if value is not None else ""


def parse_date(value, order):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    value = text(value)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise InvalidValue("invalid_date") from None
    match = LOCAL_DATE.fullmatch(value)
    if not match:
        raise InvalidValue("invalid_date")
    first, second, year = map(int, match.groups())
    if order == "iso":
        raise InvalidValue(
            "date_format_unconfirmed" if first <= 12 and second <= 12 else "invalid_date"
        )
    month, day = (first, second) if order == "mdy" else (second, first)
    try:
        return date(year, month, day)
    except ValueError:
        raise InvalidValue("invalid_date") from None


def parse_timestamp(value):
    if not STAMP.fullmatch(text(value)):
        raise InvalidValue("invalid_timestamp")
    try:
        return datetime.fromisoformat(text(value))
    except ValueError:
        raise InvalidValue("invalid_timestamp") from None


def numeric(value, style, currency=None):
    code = "invalid_money" if currency else "invalid_number"
    if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
        try:
            result = Decimal(str(value))
        except InvalidOperation:
            raise InvalidValue(code) from None
    else:
        value = text(value)
        negative = value.startswith("(") and value.endswith(")")
        if negative:
            value = value[1:-1].strip()
        sign = ""
        if value.startswith(("+", "-")):
            sign, value = value[0], value[1:].strip()
        marker = re.match(r"^(?:[A-Za-z]{3}(?=\s*[+\-\d.,])|[€£$¥₹])", value) if currency else None
        if marker:
            unit = marker.group().upper()
            allowed = SYMBOLS.get(unit, {unit})
            if currency not in allowed:
                raise InvalidValue("mixed_currency")
            value = value[marker.end() :].strip()
            if not sign and value.startswith(("+", "-")):
                sign, value = value[0], value[1:].strip()
        if not negative and not sign and value.endswith("-") and currency:
            sign, value = "-", value[:-1].strip()
        if negative and sign:
            raise InvalidValue(code)
        mantissa, separator = (".", ",") if style == "dot" else (",", ".")
        grouping = re.escape(separator)
        decimal = re.escape(mantissa)
        pattern = rf"(?:\d+|\d{{1,3}}(?:{grouping}\d{{3}})+)(?:{decimal}\d+)?"
        if not re.fullmatch(pattern, value, re.ASCII) or len(value) > 64:
            raise InvalidValue(code)
        result = Decimal(
            ("-" if negative else sign) + value.replace(separator, "").replace(mantissa, ".")
        )
    if not result.is_finite() or abs(result) >= MAX_DECIMAL:
        raise InvalidValue(code)
    rounded = result.quantize(SIX)
    if abs(rounded) >= MAX_DECIMAL:
        raise InvalidValue(code)
    return rounded


def _country(value):
    candidate = text(value).upper()
    if not re.fullmatch(r"[A-Z]{2}", candidate):
        raise InvalidValue("invalid_location")
    return candidate


def normalize(row, columns, options, issues):
    # Keep data values separate from state so blank cells, absent columns and formula cells differ.
    def get(field):
        if field not in columns:
            return None
        index = columns[field]
        if index in row.formula_columns:
            return None
        return row.cells[index]

    normalized = {"source_row": row.number, "source_labels": {}}
    originals = normalized["source_labels"]
    required_error = False
    for field in REQUIRED:
        source = get(field)
        if not text(source):
            code = "required_blank" if source is not None else "required_missing"
            issues.add(code, field, row.number)
            required_error = True
    for index in row.formula_columns:
        canonical = next((name for name, col in columns.items() if col == index), "")
        issues.add("formula_unsupported", canonical, row.number)
    if required_error:
        return None
    key = str(get("shipment_id")).strip()
    if len(key) > 160:
        issues.add("invalid_identifier", "shipment_id", row.number)
        return None
    normalized["shipment_id"] = key
    try:
        ship_date = parse_date(get("shipment_date"), options["date_order"])
    except InvalidValue as exc:
        issues.add(exc.code, "shipment_date", row.number, required=True)
        return None
    if (
        not date.fromisoformat(options["period_start"])
        <= ship_date
        <= date.fromisoformat(options["period_end"])
    ):
        issues.add("outside_period", "shipment_date", row.number)
        return None
    normalized["shipment_date"] = ship_date

    mode_value = text(get("mode"))
    mode = MODES.get(mode_value.casefold(), "") if mode_value else options["mode_default"]
    if not mode:
        issues.add("mode_unknown", "mode", row.number)
        return None
    normalized["mode"] = mode
    if mode_value:
        originals["mode"] = mode_value[:160]

    for field in (*LOC_FIELDS, *TEXT_FIELDS):
        raw = get(field)
        value = text(raw)
        if not value:
            continue
        invalid = len(value) > 160 or (field in LOC_FIELDS and not any(c.isalnum() for c in value))
        if invalid:
            issues.add(
                "invalid_location" if field in LOC_FIELDS else "invalid_label",
                field,
                row.number,
                required=field in REQUIRED,
            )
            if field in REQUIRED:
                return None
            continue
        try:
            if field.endswith("_country"):
                normalized[field] = _country(value)
            elif field.endswith("_postal"):
                normalized[field] = value.upper()
            else:
                normalized[field] = value.casefold()
            originals[field] = str(raw)[:160]
        except InvalidValue as exc:
            issues.add(exc.code, field, row.number)
    for side in ("origin", "destination"):
        if not normalized.get(f"{side}_country") or not (
            normalized.get(f"{side}_region") or normalized.get(f"{side}_postal")
        ):
            issues.add("location_ambiguous", f"{side}_city", row.number)
    if not normalized.get("carrier"):
        issues.add("carrier_missing", "carrier", row.number)

    currency = text(get("currency")).upper()
    normalized["currency"] = options["currency"]
    if currency and currency != options["currency"]:
        issues.add(
            "mixed_currency" if currency in CURRENCIES else "currency_invalid",
            "currency",
            row.number,
        )
        return None
    for field in MONEY_FIELDS:
        raw = get(field)
        if not text(raw):
            continue
        try:
            value = numeric(raw, options["decimal_style"], options["currency"])
            normalized[field] = value
            if value < 0:
                issues.add("negative_charge", field, row.number)
            elif value == 0:
                issues.add("zero_observation", field, row.number)
        except InvalidValue as exc:
            issues.add(exc.code, field, row.number)
    if options["charge_basis"] == "inclusive":
        normalized["total_freight_cost"] = normalized.get("reported_freight_cost")
    raw_basis = text(get("contract_rate_basis"))
    basis = (
        raw_basis.casefold().replace(" ", "_") if raw_basis else options["contract_basis_default"]
    )
    if basis in RATE_BASES:
        normalized["contract_rate_basis"] = basis
    elif normalized.get("contract_rate") is not None:
        issues.add("rate_basis_missing", "contract_rate_basis", row.number)

    for field, target, factors in (
        ("distance", "distance_mi", DISTANCE_FACTORS),
        ("weight", "weight_lb", WEIGHT_FACTORS),
        ("volume", "volume_ft3", VOLUME_FACTORS),
    ):
        raw = get(field)
        if not text(raw):
            continue
        unit = text(get(f"{field}_unit")).casefold() or options[f"{field}_default"]
        if unit not in factors:
            issues.add("unknown_unit", field, row.number)
            continue
        try:
            value = numeric(raw, options["decimal_style"])
            if value < 0:
                raise InvalidValue("negative_measure")
            converted = (value * Decimal(factors[unit])).quantize(SIX)
            if converted >= MAX_DECIMAL:
                raise InvalidValue("invalid_number")
            normalized[target] = converted
            originals[f"{field}_unit"] = unit
            if value == 0:
                issues.add("zero_observation", field, row.number)
        except InvalidValue as exc:
            issues.add(exc.code, field, row.number)

    for field in ("planned_delivery_date", "actual_delivery_date", "invoice_date", "payment_date"):
        if text(get(field)):
            try:
                normalized[field] = parse_date(get(field), options["date_order"])
            except InvalidValue as exc:
                issues.add(exc.code, field, row.number)
    for field in ("planned_delivery_at", "actual_delivery_at"):
        if text(get(field)):
            try:
                normalized[field] = parse_timestamp(get(field))
            except InvalidValue as exc:
                issues.add(exc.code, field, row.number)
    for field in ("planned_delivery_hours", "actual_delivery_hours", "pallet_count"):
        if text(get(field)):
            try:
                value = numeric(get(field), options["decimal_style"])
                if value < 0:
                    raise InvalidValue("negative_measure")
                if field == "pallet_count":
                    if value != value.to_integral_value() or value > 2_147_483_647:
                        raise InvalidValue("invalid_number")
                    value = int(value)
                normalized[field] = value
            except InvalidValue as exc:
                issues.add(exc.code, field, row.number)
    status = text(get("delivery_status"))
    if status:
        originals["delivery_status"] = status[:160]
        normalized["delivery_status"] = DELIVERY_STATUS.get(status.casefold(), "")
        if not normalized["delivery_status"]:
            issues.add("delivery_status_unknown", "delivery_status", row.number)
    if normalized.get("delivery_status") in (
        "in_transit",
        "pending",
        "cancelled",
        "failed",
        "returned",
    ) and any(
        normalized.get(k) is not None
        for k in ("actual_delivery_date", "actual_delivery_at", "actual_delivery_hours")
    ):
        issues.add("delivery_inconsistent", "delivery_status", row.number)
    if normalized.get("actual_delivery_date") and normalized["actual_delivery_date"] < ship_date:
        issues.add("delivery_inconsistent", "shipment_date", row.number)
    return normalized
