"""Presentation decisions use exact input and cannot alter the evidence."""

from decimal import Decimal, localcontext

import pytest

from apps.reports.numbers import amount
from apps.reports.presentation import metric


@pytest.mark.parametrize(
    ("raw", "unit", "currency", "expected"),
    [
        ("0.16666666666666666666666666666666666667", "fraction", None, "16.67%"),
        ("83.125", "percent", None, "83.12%"),
        ("-0.005022", "percentage points", None, "−0.50 percentage points"),
        ("0.000826", "percentage points", None, "+0.08 percentage points"),
        (9000, "bps", None, "90.00%"),
        ("0.1666666666666666666", "index 0–1", None, "0.1667"),
        ("1E-3", "coefficient", None, "0.0010"),
        (12345, "shipments", None, "12,345 shipments"),
        (0, "currency", "USD", "$0.00"),
        ("-0.0", "currency", "USD", "$0.00"),
        ("-40", "currency", "USD", "−$40.00"),
        ("1E-35", "currency", "USD", "positive, magnitude <$0.01"),
        ("-1E-35", "currency", "USD", "negative, magnitude <$0.01"),
        (
            "123456789012345678901234567890.135",
            "currency",
            "CAD",
            "CAD 123,456,789,012,345,678,901,234,567,890.14",
        ),
        ("2504.5", "currency", "JPY", "JPY 2,504"),
        ("2505.5", "currency", "JPY", "JPY 2,506"),
        ("5.365", "currency/mile", "EUR", "EUR 5.36/mile"),
        ("0.266835", "currency/pound", "USD", "$0.2668/lb"),
        ("210.1250", "contract rate", "USD", "$210.125"),
        ("10.1", "hours", None, "10.1 hours"),
        ("1e3", "miles", None, "1,000 miles"),
    ],
)
def test_exact_display(raw, unit, currency, expected):
    with localcontext() as context:
        context.prec = 5
        assert amount(Decimal(raw), unit, currency) == expected


def test_missing_and_invalid():
    assert amount(None, status="not_applicable") == amount("na") == "Not applicable"
    assert amount(None, status="insufficient_data") == "Insufficient evidence"
    assert amount(None) == "Unavailable"
    for raw in (0.5, "NaN", "Infinity"):
        with pytest.raises((ValueError, TypeError)):
            amount(raw, "fraction")
    with pytest.raises(ValueError, match="Nonintegral"):
        amount("1.25", "shipments")


def test_projection_preserves_source_precision():
    raw = "0.16666666666666666666666666666666666667"
    record = dict(
        id="carrier_top_share",
        value=raw,
        unit="fraction",
        currency=None,
        status="available",
        eligible=1080,
        accepted=1080,
        limitations=[],
        method="Known carriers",
        numerator=180,
        denominator=1080,
    )
    before = dict(record)
    result = metric(record, detail=True)
    assert result["lines"][0] == "16.67%"
    assert result["lines"][-1] == "Numerator 180 · Denominator 1,080"
    assert record == before
