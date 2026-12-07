import json
from datetime import date, datetime
from decimal import Decimal as D
from time import perf_counter

import pytest

from apps.analytics.comparisons import compare
from apps.analytics.engine import analyze
from apps.analytics.evidence import encode
from apps.analytics.registry import REGISTRY
from apps.ingestion.mapping import DEFAULTS


def row(i, cost="100", **fields):
    amount = D(cost) if cost is not None else None
    return (
        dict(
            source_row=i,
            shipment_date=date(2026, 1, 10),
            carrier="A",
            origin_city="North",
            origin_country="US",
            origin_region="AA",
            destination_city="South",
            destination_country="US",
            destination_region="BB",
            mode="truckload",
            load_type="dry",
            weight_lb=D(50),
            distance_mi=D(10),
            currency="USD",
            total_freight_cost=amount,
            reported_freight_cost=amount,
        )
        | fields
    )


def context(n, **options):
    return dict(
        signature="synthetic",
        accepted=n,
        raw=n + 2,
        excluded=2,
        options={
            **DEFAULTS,
            "currency": "USD",
            "period_start": "2026-01-01",
            "period_end": "2026-03-15",
            "charge_basis": "inclusive",
            "components_disjoint": True,
            "distance_basis": "actual",
            "delivery_clock": "duration",
            **options,
        },
    )


def run(rows, **options):
    return analyze(rows, context(len(rows), **options))


def values(result):
    return {k: v["value"] for k, v in result["scalars"].items()}


def test_paired_ratios_and_precision():
    data = [
        row(2, pallet_count=2, volume_ft3=D(4)),
        row(3, 200, distance_mi=D(90), weight_lb=D(100)),
        row(4, 60, distance_mi=D(0), weight_lb=D(0)),
        row(5, None, distance_mi=D(900)),
        row(6, "-1.123456"),
        row(7, 0, distance_mi=None, weight_lb=None),
    ]
    result = run(data)
    v = values(result)
    assert (v["raw_count"], v["excluded_count"], v["shipment_count"], v["financial_count"]) == (
        8,
        2,
        6,
        4,
    )
    assert (
        v["gross_charges"],
        v["cost_per_shipment"],
        v["median_cost"],
        v["min_cost"],
        v["max_cost"],
    ) == (360, 90, 80, 0, 200)
    assert v["cost_per_mile"] == 3 and v["cost_per_pound"] == 2
    assert v["cost_per_pallet"] == 50 and v["cost_per_cubic_foot"] == 25
    assert v["shipment_mile_mean"].quantize(D(".001")) == D("6.111")
    assert v["negative_reported_value"] == D("-1.123456") and v["negative_reported_count"] == 1
    m = result["scalars"]["cost_per_mile"]
    assert (m["numerator"], m["denominator"], m["eligible"], m["ineligible"], m["status"]) == (
        300,
        100,
        2,
        4,
        "partial",
    )
    assert json.loads(encode(result))["scalars"]["negative_reported_value"]["value"] == "-1.123456"
    assert values(run([row(2, "0.100001"), row(3, "0.200002")]))["gross_charges"] == D("0.300003")


@pytest.mark.parametrize("basis", ["unknown", "excludes", "components"])
def test_no_all_in_inference(basis):
    result = run(
        [row(2, base_freight_cost=D(80), fuel_surcharge=D(20), other_surcharge=D(-2))],
        charge_basis=basis,
    )
    v = values(result)
    assert v["gross_charges"] is v["cost_per_mile"] is v["fuel_exposure"] is None
    assert v["base_charges"] == 80 and v["fuel_charges"] == 20 and v["negative_other_value"] == -2
    assert v["financial_count"] == v["financial_coverage"] == 0


def test_charges_are_not_added_and_missing_is_distinct():
    rows = [
        row(2, fuel_surcharge=D(20), carrier_fuel_expense=D(900), accessorial_cost=D(0)),
        row(3, 300, accessorial_cost=D(40)),
        row(4, None, fuel_surcharge=D(30)),
    ]
    v = values(run(rows))
    assert v["gross_charges"] == 400 and v["fuel_charges"] == 50
    assert v["fuel_exposure"] == D(".2") and v["accessorial_exposure"] == D(".1")
    assert v["accessorial_incidence"] == D(".5")
    assert values(run(rows, components_disjoint=False))["fuel_charges"] is None
    assert values(run([row(2, 0, fuel_surcharge=D(0))]))["fuel_exposure"] is None


def test_distance_and_contract_bases():
    rows = [
        row(2, contract_rate=D(99), contract_rate_basis="per_mile"),
        row(3, contract_rate=D(1), contract_rate_basis="per_lb"),
    ]
    v = values(run(rows, distance_basis="unknown", contract_charge_basis="all_in"))
    assert v["cost_per_mile"] is None and v["contract_candidates"] == 1
    assert v["contract_difference"] is None
    assert values(run(rows, contract_charge_basis="all_in"))["contract_candidates"] == 2
    assert not run(rows)["screening"]["matched_carriers"]


def test_directed_lanes_and_unallocated_shares():
    reverse = dict(
        origin_city="South", destination_city="North", origin_region="BB", destination_region="AA"
    )
    data = [
        row(2),
        row(3, 200),
        row(4, 100, carrier="B", **reverse),
        row(5, 400, carrier="", origin_country=""),
    ]
    result = run(data)
    v = values(result)
    assert v["carrier_unidentified_count"] == 1 and v["carrier_unidentified_gross"] == 400
    assert v["carrier_hhi"].quantize(D(".0001")) == v["lane_hhi"].quantize(D(".0001")) == D(".5556")
    assert (
        len(result["groups"]["lane"]) == 2 and result["group_coverage"]["lane"]["identified"] == 3
    )
    a = result["groups"]["carrier"][0]["metrics"]
    assert a["shipment_share"]["value"] == D(".5") and a["gross_share"]["value"] == D(".375")
    assert len(result["groups"]["carrier_mode"]) == len(result["groups"]["carrier_lane"]) == 2
    assert values(run([row(2, None)]))["lane_active_count"] == 1


def test_service_boundary_unknown_and_conflict():
    def timed(i, status, hours):
        return row(
            i, delivery_status=status, planned_delivery_hours=D(8), actual_delivery_hours=D(hours)
        )

    data = [
        timed(2, "delivered", 8),
        timed(3, "delivered", 10),
        timed(4, "pending", 7),
        timed(5, "", 12),
        row(6, delivery_status="unknown"),
    ]
    res = run(data)
    v = values(res)
    assert (v["completed_count"], v["timeliness_count"], v["on_time_count"], v["late_count"]) == (
        2,
        3,
        1,
        2,
    )
    assert v["completion_rate"] == v["late_rate"] and v["on_time_rate"] < D(".34")
    assert v["mean_delay"] == v["median_delay"] == 3 and v["status_conflict_count"] == 1
    assert v["duration_sd"].quantize(D(".001")) == D("1.633")
    assert any("conflict" in x for x in res["limitations"])


def test_clock_types_and_offsets():
    r = row(
        2,
        actual_delivery_date=date(2026, 1, 12),
        planned_delivery_date=date(2026, 1, 11),
        actual_delivery_at=datetime.fromisoformat("2026-01-11T08:00:00-04:00"),
        planned_delivery_at=datetime.fromisoformat("2026-01-11T12:00:00Z"),
    )
    assert values(run([r], delivery_clock="calendar_date"))["mean_delay"] == 1
    assert values(run([r], delivery_clock="timestamp"))["on_time_rate"] == 1
    assert values(run([r]))["on_time_rate"] is None
    assert values(run([r], delivery_clock="none"))["completion_rate"] is None


def test_peer_flags_and_matched_gap():
    data = [
        row(i + 2, c, carrier="B" if i == 8 else "A")
        for i, c in enumerate([96, 97, 98, 99, 100, 101, 102, 103, 1000])
    ]
    result = run(data)
    screen = result["screening"]
    assert screen["matched_carriers"][0]["gap"]["value"] == D("900.5")
    a, b = screen["findings"]
    assert a["threshold"] == 108 and a["deviation"] == 900 and a["source_row"] == 10
    assert b["reference"]["spread"] == 2 and b["sample"] == 9 and a["id"] != b["id"]
    assert encode(result) == encode(run(data))
    data[-1]["mode"] = "ltl"
    s = run(data)["screening"]
    assert not s["matched_carriers"] and not s["findings"]


@pytest.mark.parametrize(
    "costs,reason",
    [
        ([1, 2, 3], "small_sample"),
        ([7] * 9, "zero_spread"),
        ([7] * 8 + [999999999999], "zero_spread"),
    ],
)
def test_insufficient_screening(costs, reason):
    screen = run([row(i, c) for i, c in enumerate([*costs, None])])["screening"]
    assert not screen["findings"]
    assert screen["coverage"] == {"iqr_" + reason: len(costs), "mad_" + reason: len(costs)}


def test_month_changes_and_completeness():
    data = [
        row(2, 0),
        row(3, 10, shipment_date=date(2026, 2, 2), carrier="B"),
        row(4, 30, shipment_date=date(2026, 3, 3)),
        row(5, 50, shipment_date=date(2026, 3, 5)),
    ]
    a, b = run(data)["comparisons"]
    assert a["changes"]["gross_charges"]["percent"] is None
    assert (
        a["changes"]["gross_charges"]["absolute"] == 10 and a["mix"]["carrier"][0]["absolute"] == -1
    )
    assert b["changes"]["gross_charges"]["percent"] == 700
    assert b["bridge"] == {"volume": 10, "unit_and_mix": 60}
    assert any("Partial" in x for x in b["limitations"]) and any(
        "Unequal" in x for x in b["limitations"]
    )
    assert run([data[0], data[2]])["comparisons"][0]["status"] == "insufficient_data"


@pytest.mark.parametrize(
    "field,value",
    [
        ("currency", "CAD"),
        ("distance_basis", "planned"),
        ("delivery_clock", "timestamp"),
        ("charge_basis", "excludes"),
    ],
)
def test_incompatible_periods(field, value):
    a = {"key": "2026-01", "options": context(2)["options"]}
    b = {"key": "2026-02", "options": context(2, **{field: value})["options"]}
    assert compare(a, b)["status"] == "incompatible"
    with pytest.raises(ValueError, match="currency"):
        run([row(2), row(3, currency="CAD")])


def test_registry_and_representative_load():
    start = perf_counter()
    result = analyze(
        (row(i + 2, i % 100 + 1, carrier=f"Synthetic {i % 10}") for i in range(20000)),
        context(20000),
    )
    elapsed = perf_counter() - start
    print(f"20000 synthetic rows: {elapsed:.3f}s, {len(encode(result))} JSON bytes")
    assert result["scalars"]["gross_charges"]["value"] == 1010000
    observed = set(result["scalars"]) | {"matched_cost_gap"}
    for collection in ("series", "groups"):
        for dim, groups in result[collection].items():
            for group in groups:
                observed.update(group["metrics"])
                assert all(dim in REGISTRY[k].dimensions for k in group["metrics"])
    assert observed == REGISTRY.keys()


def test_bounded_detail_keeps_all_aggregates():
    result = run([row(i + 2, carrier=f"Carrier {i}") for i in range(101)])
    assert result["group_coverage"]["carrier"] == {"identified": 101, "groups": 101, "shown": 100}
    assert values(result)["carrier_active_count"] == 101
    assert values(result)["gross_charges"] == 10100
    assert any("carrier detail truncated" in msg for msg in result["limitations"])


def test_partial_month_coverage_suppresses_bridge():
    result = run([row(2, 100), row(3, None), row(4, 200, shipment_date=date(2026, 2, 1))])
    comparison = result["comparisons"][0]
    assert "bridge" not in comparison
    assert comparison["changes"]["gross_charges"]["coverage"] == [D(".5"), 1]
    assert comparison["changes"]["on_time_rate"]["percent"] is None


def test_incompatible_peer_characteristics():
    data = [
        row(2),
        row(3, carrier="B", load_type="reefer"),
        row(4, carrier="C", weight_lb=D(51)),
        row(5, carrier="D", contract_rate_basis="per_lb"),
    ]
    assert run(data)["screening"]["matched_count"] == 0
    assert run(data, distance_basis="unknown")["screening"]["peer_rows"] == 0
