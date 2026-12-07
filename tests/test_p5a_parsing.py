from decimal import Decimal

import pytest

from apps.ingestion.mapping import DEFAULTS, suggestions, validate_snapshot
from apps.ingestion.normalize import InvalidValue, numeric
from apps.ingestion.parsing import IntakeError, parse
from apps.ingestion.validation import validate

from .p5a_fixtures import EXCEPTIONS, FREIGHT, MINIMAL, workbook


def snapshot(parsed, **overrides):
    return {
        "columns": suggestions(parsed.headers)["columns"],
        "options": {
            **DEFAULTS,
            "shipper_confirmed": True,
            "currency": "USD",
            "source_label": "Synthetic export",
            "period_start": "2026-09-01",
            "period_end": "2026-09-30",
            "mode_default": "truckload",
            **overrides,
        },
    }


def test_minimal_and_delimiters():
    for delimiter, encoding in (
        (",", "utf-8-sig"),
        (";", "utf-16"),
        ("\t", "cp1252"),
        ("|", "utf-8"),
    ):
        data = MINIMAL.decode().replace(",", delimiter).replace("North", "Nôrth").encode(encoding)
        source = parse(data, "csv")
        assert source.delimiter == delimiter
        assert source.metadata()["row_count"] == 2
        rows, report, capabilities = validate(source, snapshot(source))
        assert rows[0]["origin_city"] == "synthetic nôrth"
        assert rows[0]["source_labels"]["origin_city"] == "Synthetic Nôrth"
        assert not report["blocked"]
        assert capabilities["shipment_count"]["eligible_rows"] == 2
        assert not capabilities["total_freight_expenditure"]["supported"]


def test_rich_inclusive_charge_and_compatible_coverage():
    source = parse(FREIGHT, "csv")
    rows, report, capabilities = validate(
        source,
        snapshot(
            source,
            charge_basis="inclusive",
            distance_basis="actual",
            components_disjoint=True,
            delivery_clock="duration",
            contract_charge_basis="all_in",
        ),
    )
    assert not report["blocked"]
    assert len(rows) == 4
    assert rows[0]["total_freight_cost"] == Decimal("1200.10")
    assert rows[0]["base_freight_cost"] == Decimal("960")
    assert rows[0]["fuel_surcharge"] == Decimal("200.10")
    assert rows[0]["accessorial_cost"] == Decimal("40")
    assert rows[1]["distance_mi"] == Decimal("124.274238")
    assert rows[1]["weight_lb"] == Decimal("5511.556555")
    assert rows[1]["source_labels"]["distance_unit"] == "km"
    assert rows[0]["carrier"] == "synthetic carrier a"
    assert rows[1]["carrier"] == "synthetic carrier b"
    assert rows[0]["origin_city"] == rows[1]["origin_city"]
    assert rows[3]["total_freight_cost"] is None
    assert rows[2]["total_freight_cost"] == 0
    assert capabilities["total_freight_expenditure"]["eligible_rows"] == 3
    assert capabilities["delivery_timeliness"]["eligible_rows"] == 2
    assert capabilities["delivery_performance"]["eligible_rows"] == 4
    assert capabilities["contract_rate_comparison"]["eligible_rows"] == 2
    assert capabilities["carrier_optimization"]["status"] == "structural_only"
    assert not capabilities["carrier_optimization"]["supported"]


@pytest.mark.parametrize("basis", ["unknown", "excludes", "components"])
def test_unconfirmed_charge_does_not_become_total(basis):
    source = parse(FREIGHT, "csv")
    mapped = snapshot(source, charge_basis=basis, components_disjoint=True)
    if basis == "excludes":
        mapped["options"]["excluded_components"] = ["fuel_surcharge"]
    if basis == "components":
        mapped["columns"].pop("reported_freight_cost")
    assert not validate_snapshot(mapped["columns"], mapped["options"], len(source.headers))
    rows, report, caps = validate(source, mapped)
    assert all(row.get("total_freight_cost") is None for row in rows)
    assert caps["total_freight_expenditure"]["eligible_rows"] == 0
    assert caps["fuel_surcharge_exposure"]["supported"]
    assert any(x["rule_id"] == "charge_inclusion_unconfirmed" for x in report["issues"])


def test_duplicates_adjustments_and_missing_values():
    source = parse(EXCEPTIONS, "csv")
    rows, report, caps = validate(source, snapshot(source, charge_basis="inclusive"))
    assert [row["source_row"] for row in rows] == [2, 3, 4]
    assert [row.get("total_freight_cost") for row in rows] == [Decimal("-50"), Decimal(0), None]
    assert report["exclusions"] == {"duplicate_shipment_id": 4, "invalid_required_observation": 1}
    assert {
        "duplicate_shipment_id",
        "exact_duplicate_row",
        "possible_invoice_line_grain",
        "negative_charge",
        "zero_observation",
    } <= {x["rule_id"] for x in report["issues"]}
    assert report["field_presence"]["reported_freight_cost"]["blank"] == 1
    assert caps["total_freight_expenditure"]["eligible_rows"] == 1


def test_dates_currency_and_rate_basis():
    data = MINIMAL.replace(b"2026-09-10", b"09/10/2026")
    source = parse(data, "csv")
    rows, report, _ = validate(source, snapshot(source))
    assert report["blocked"] and len(rows) == 1
    rows, report, _ = validate(source, snapshot(source, date_order="mdy"))
    assert rows[0]["shipment_date"].isoformat() == "2026-09-10" and not report["blocked"]
    foreign = FREIGHT.replace(b",USD,690,", b",EUR,690,")
    source = parse(foreign, "csv")
    _, report, caps = validate(source, snapshot(source, charge_basis="inclusive"))
    assert report["blocked"] and not caps["shipment_count"]["supported"]
    assert "mixed_currency" in report["exclusions"]
    source = parse(FREIGHT, "csv")
    _, report, caps = validate(
        source, snapshot(source, charge_basis="inclusive", contract_charge_basis="all_in")
    )
    assert any(x["rule_id"] == "rate_basis_missing" for x in report["issues"])
    assert caps["contract_rate_comparison"]["eligible_rows"] == 2
    assert numeric("EUR 1.234,56", "comma", "EUR") == Decimal("1234.56")
    with pytest.raises(InvalidValue, match="mixed_currency"):
        numeric("EUR 1.234,56", "comma", "USD")


def test_mapping_ambiguity_is_never_selected():
    hinted = suggestions([" ShipmentID ", "CarrierName", "Carrier Name", "FuelCost_USD"])
    assert hinted["columns"] == {"shipment_id": 0}
    assert set(hinted["ambiguous"]) == {"carrier", "fuel_surcharge", "carrier_fuel_expense"}
    source = parse(FREIGHT, "csv")
    view = snapshot(source)
    view["columns"]["carrier_fuel_expense"] = view["columns"]["fuel_surcharge"]
    assert any(
        "only one" in error
        for error in validate_snapshot(view["columns"], view["options"], len(source.headers))
    )


def test_multisheet_and_formula_are_read_as_source_data_only():
    data = workbook(second=True, formula=True)
    assert data == workbook(second=True, formula=True)
    pending = parse(data, "xlsx")
    assert pending.sheets == ["Shipments", "Also shipments"] and not pending.headers
    source = parse(data, "xlsx", "Also shipments")
    assert source.rows[0].cells[0] == "SYN-XLSX-2"
    assert source.rows[0].cells[-1] is None
    assert source.metadata()["formula_cells"] == 1
    rows, report, evidence = validate(source, snapshot(source, charge_basis="inclusive"))
    assert len(rows) == 1 and not evidence["total_freight_expenditure"]["supported"]
    assert report["field_presence"]["reported_freight_cost"]["unavailable"] == 1
    value = parse(workbook(), "xlsx").rows[0].cells[-1]
    assert numeric(value, "dot", "USD") == Decimal("120.55")


@pytest.mark.parametrize(
    ("data", "fmt", "limits", "code"),
    [
        (b'A,B\n"Unclosed,2', "csv", {}, "malformed_csv"),
        (b"ID, id ,City\n1,1,Here", "csv", {}, "header_duplicate"),
        (MINIMAL, "csv", {"rows": 1}, "row_limit"),
        (MINIMAL, "csv", {"columns": 3}, "column_limit"),
        (workbook(), "xlsx", {"archive_bytes": 1024}, "archive_limit"),
        (workbook(), "xlsx", {"archive_ratio": 1}, "archive_limit"),
        (workbook(second=True), "xlsx", {"sheets": 1}, "sheet_limit"),
        (workbook(merge=True), "xlsx", {}, "workbook_unsupported"),
        (b"not a workbook", "xlsx", {}, "workbook_invalid"),
    ],
)
def test_structural_validation(data, fmt, limits, code, settings):
    settings.INGESTION_LIMITS = limits
    with pytest.raises(IntakeError) as error:
        parse(data, fmt)
    assert error.value.code == code
