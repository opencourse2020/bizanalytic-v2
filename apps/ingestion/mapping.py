import re
from datetime import date

from .schema import (
    ALIASES,
    COMPONENTS,
    CURRENCIES,
    DISTANCE_FACTORS,
    MODES,
    RATE_BASES,
    REQUIRED,
    VOLUME_FACTORS,
    WEIGHT_FACTORS,
)


def alias_key(value):
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def suggestions(headers):
    matches = {}
    for name, aliases in ALIASES.items():
        keys = {alias_key(label) for label in (name, *aliases)}
        matches[name] = [index for index, label in enumerate(headers) if alias_key(label) in keys]
    reverse = {}
    for field, indexes in matches.items():
        for index in indexes:
            reverse.setdefault(index, []).append(field)
    return {
        "columns": {
            field: values[0]
            for field, values in matches.items()
            if len(values) == 1 and len(reverse[values[0]]) == 1
        },
        "ambiguous": {
            field: values
            for field, values in matches.items()
            if len(values) > 1 or (values and len(reverse[values[0]]) > 1)
        },
    }


OPTIONS = {
    "currency": CURRENCIES,
    "mode_default": ("", *dict.fromkeys(MODES.values())),
    "distance_default": ("", *DISTANCE_FACTORS),
    "weight_default": ("", *WEIGHT_FACTORS),
    "volume_default": ("", *VOLUME_FACTORS),
    "distance_basis": ("unknown", "actual", "planned"),
    "date_order": ("iso", "mdy", "dmy"),
    "decimal_style": ("dot", "comma"),
    "charge_basis": ("unknown", "inclusive", "excludes", "components"),
    "delivery_clock": ("none", "calendar_date", "timestamp", "duration"),
    "contract_basis_default": ("", *RATE_BASES),
    "contract_charge_basis": ("unknown", "all_in", "base"),
}
DEFAULTS = {key: next(iter(values)) for key, values in OPTIONS.items()} | {
    "currency": "",
    "components_disjoint": False,
    "excluded_components": [],
}


def validate_snapshot(columns, options, header_count):
    errors = []
    if not all(
        name in ALIASES and type(index) is int and 0 <= index < header_count
        for name, index in columns.items()
    ):
        errors.append("Map only available source columns.")
    if len(set(columns.values())) != len(columns):
        errors.append("A source column may identify only one canonical field.")
    for name in REQUIRED:
        if name not in columns:
            errors.append(f"Map {name.replace('_', ' ')}.")
    for key, values in OPTIONS.items():
        if options.get(key) not in values:
            errors.append(f"Select a supported value for {key.replace('_', ' ')}.")
    if "mode" not in columns and not options.get("mode_default"):
        errors.append("Map a mode column or declare one mode for the file.")
    if not isinstance(options.get("source_label"), str) or not options["source_label"].strip():
        errors.append("Identify the source or export.")
    if not options.get("shipper_confirmed"):
        errors.append("Confirm that the source represents shipper-paid shipment data.")
    if (
        options.get("charge_basis") in ("excludes", "inclusive")
        and "reported_freight_cost" not in columns
    ):
        errors.append("Map a reported freight charge for this charge basis.")
    if options.get("charge_basis") == "components" and "reported_freight_cost" in columns:
        errors.append("Remove the reported freight mapping for component-only data.")
    exclusions = options.get("excluded_components", [])
    if not set(exclusions).issubset(COMPONENTS):
        errors.append("Select only supported excluded charges.")
    if (options.get("charge_basis") == "excludes") != bool(exclusions):
        errors.append("Declare specific excluded charges only for an exclusive total.")
    for measure in ("distance", "weight", "volume"):
        if (
            measure in columns
            and f"{measure}_unit" not in columns
            and not options.get(f"{measure}_default")
        ):
            errors.append(f"Map or confirm the {measure} unit.")
    try:
        start, end = (date.fromisoformat(options[key]) for key in ("period_start", "period_end"))
        if start > end:
            errors.append("The reporting period ends before it starts.")
    except (TypeError, KeyError, ValueError):
        errors.append("Declare both reporting period dates.")
    return errors
