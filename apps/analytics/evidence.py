import hashlib
import json
from decimal import Decimal

from .registry import REGISTRY


def precise(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError("Unsupported evidence value")


def encode(data):
    return json.dumps(data, sort_keys=True, default=precise, separators=(",", ":"), allow_nan=False)


def identity(data):
    return hashlib.sha256(encode(data).encode()).hexdigest()


def ratio(n, d):
    return Decimal(n) / d if n is not None and d is not None and d > 0 else None


class Results:
    def __init__(self, context, cohort, size):
        self.context = context
        self.cohort = cohort
        self.size = size
        self.metrics = {}

    def add(self, key, n, value, *, numerator=None, denominator=None, reason=None):
        definition = REGISTRY[key]
        options = self.context["options"]
        unit = definition.unit
        if unit == "clock":
            unit = {"calendar_date": "days", "none": "clock"}.get(
                options["delivery_clock"], "hours"
            )
        status = "available"
        if value is None:
            status = "not_applicable" if reason else "insufficient_data"
            reason = reason or (
                "Positive denominator required"
                if denominator == 0
                else definition.predicate + f" (minimum {definition.minimum})"
            )
        elif n < self.size:
            status = "partial"
        self.metrics[key] = dict(
            id=key,
            version=definition.version,
            status=status,
            value=value,
            unit=unit,
            currency=options["currency"] if unit.startswith("currency") else None,
            numerator=numerator,
            denominator=denominator,
            eligible=n,
            accepted=self.size,
            ineligible=self.size - n,
            raw=self.context["raw"],
            coverage=ratio(n, self.size),
            cohort=self.cohort,
            method=definition.formula,
            assumptions="context.options",
            limitations=[definition.limitation] + ([reason] if reason else []),
            provenance="context",
        )

    def fraction(self, key, n, num, den):
        self.add(key, n, ratio(num, den), numerator=num, denominator=den)
