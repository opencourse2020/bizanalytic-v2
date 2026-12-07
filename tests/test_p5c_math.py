from copy import deepcopy
from decimal import Decimal as D
from itertools import product
from time import perf_counter

import pytest

from apps.optimization.engine import optimize
from apps.optimization.inputs import DEFAULTS, Invalid, Size, cases
from apps.optimization.solver import read_solution


def offer(cost, baseline, quality):
    return dict(
        cost=cost,
        baseline=baseline,
        quality=quality,
        eligible=True,
        source="quote",
        reference="Synthetic offer and eligibility",
        effective="2026-12-01",
        expiry="2027-03-01",
        capacity=10,
        minimum="na",
        share="na",
    )


def scenario(key="east"):
    group = dict(
        demand=10,
        target=9000,
        qualification=8000,
        service="on_time_bps",
        terms="Same delivery promise and clock",
        offers={"A": offer("10.1234", 0, 8000), "B": offer("20.1234", 10, 10000)},
    )
    return dict(
        base=dict(
            currency="USD",
            basis="inclusive",
            unit="shipments",
            start="2027-01-01",
            end="2027-01-31",
            assumptions="No minimum or share obligations",
            provenance="Synthetic declarations",
            totals={"A": 10, "B": "na"},
            cohorts={key: group},
        ),
        variations=[],
    )


def test_single_optimum():
    result = optimize(scenario()["base"], 5)
    assert result["outcome"] == "optimal" and result["verified"]
    assert result["baseline"]["cost"] == D("201.234")
    assert result["optimized"]["cost"] == D("151.234")
    assert result["difference"] == 50 and result["changes"]["east"] == {"A": 5, "B": -5}
    assert result["optimized"]["cohorts"]["east"]["modeled_bps"] == 9000
    assert "annualized" not in result


def test_exhaustive_network():
    base = scenario()["base"]
    g = base["cohorts"]["east"]
    h = base["cohorts"]["west"] = deepcopy(g)
    h["offers"]["A"]["cost"] = "2.1234"
    base["totals"]["A"] = 6
    g["offers"]["A"].update(minimum=2, share=3500)
    h["offers"]["A"]["capacity"] = 3
    costs = [
        a * 101234 + b * 21234 + (20 - a - b) * 201234
        for a, b in product(range(11), repeat=2)
        if 2 <= a <= 3 and b <= 3 and a + b <= 6 and a <= 5 and b <= 5
    ]
    result = optimize(base, 5)
    assert result["optimized"]["cost"] == D(min(costs)) / 10000
    assert result["optimized"]["network"]["A"] == {"used": 6, "slack": 0}
    assert result["baseline"]["violations"] == ["minimum"]


@pytest.mark.parametrize(
    "field,value,expected",
    [("share", 2999, 2), ("capacity", 4, 4), ("eligible", False, 0), ("quality", 7999, 0)],
)
def test_restrictions(field, value, expected):
    base = scenario()["base"]
    base["cohorts"]["east"]["offers"]["A"][field] = value
    assert optimize(base, 5)["changes"]["east"]["A"] == expected


def test_negative_and_zero():
    base = scenario()["base"]
    a, b = base["cohorts"]["east"]["offers"].values()
    a.update(cost="0", baseline=10)
    b.update(baseline=0)
    result = optimize(base, 5)
    assert result["difference"] == D("-100.617") and result["percent"] is None
    assert result["comparison"] == "infeasible_baseline"
    b["cost"] = "0"
    assert optimize(base, 5)["optimized"]["cost"] == 0
    a["baseline"] = 0
    base["cohorts"]["east"]["demand"] = 0
    assert optimize(base, 5)["optimized"]["cohorts"]["east"]["modeled_bps"] is None


@pytest.mark.parametrize("why", ["total", "minimum", "service", "joint"])
def test_infeasible(why):
    base = scenario()["base"]
    g = base["cohorts"]["east"]
    if why == "total":
        base["totals"] = {"A": 4, "B": 4}
    if why == "minimum":
        g["offers"]["A"].update(minimum=7, capacity=4)
    if why == "service":
        g["offers"]["B"]["quality"] = 8100
    if why == "joint":
        g["offers"]["B"]["capacity"] = 4
    result = optimize(base, 5)
    assert result["outcome"] == "infeasible" and "difference" not in result
    if why == "joint":
        assert "Joint constraints" in result["diagnostics"][0]


@pytest.mark.parametrize(
    "field,value",
    [
        ("currency", "CAD"),
        ("basis", "base"),
        ("unit", "pallets"),
        ("end", "2025-01-01"),
        ("totals", {}),
    ],
)
def test_incompatible(field, value):
    payload = scenario()
    payload["base"][field] = value
    with pytest.raises(Invalid):
        cases(payload, "USD", DEFAULTS)


@pytest.mark.parametrize(
    "field", ["capacity", "minimum", "eligible", "share", "quality", "reference"]
)
def test_no_implicit_terms(field):
    payload = scenario()
    del payload["base"]["cohorts"]["east"]["offers"]["A"][field]
    with pytest.raises(Invalid):
        cases(payload, "USD", DEFAULTS)


def test_variations_and_limits():
    payload = scenario()
    payload["variations"] = [
        dict(
            field=f,
            value=v,
            carrier="A" if f != "target" else "na",
            cohort="east",
            assumption="Hypothetical change",
        )
        for f, v in [("cost", "30"), ("capacity", 1), ("target", 10000), ("share", 2000)]
    ]
    assert [
        optimize(case, 5)["changes"]["east"]["A"] for case in cases(payload, "USD", DEFAULTS)
    ] == [5, 0, 1, 0, 2]
    with pytest.raises(Size):
        cases(payload, "USD", dict(DEFAULTS, variables=1))
    with pytest.raises(Size):
        cases(payload, "USD", dict(DEFAULTS, variations=2))


@pytest.mark.parametrize(
    "x,y,cost,expected",
    [
        ("5", "5", 1512340, "feasible"),
        ("5.01", "5", 1512340, "processing_failure"),
        ("6", "4", 1412340, "processing_failure"),
        ("5", "5", 1, "processing_failure"),
        ("4", "5", 1411106, "processing_failure"),
    ],
)
def test_incumbent(x, y, cost, expected):
    def backend(*args):
        return "feasible", {("east", "A"): D(x), ("east", "B"): D(y)}, D(cost)

    assert optimize(scenario()["base"], 2, backend)["outcome"] == expected


@pytest.mark.parametrize("status", ["time_limit", "solver_unavailable", "processing_failure"])
def test_unproved(status):
    result = optimize(scenario()["base"], 2, lambda *_: (status, {}, None))
    assert result["outcome"] == status and not result["verified"] and "difference" not in result
    assert (
        read_solution(
            "Stopped on time (no integer solution - continuous used) - objective value 0", {}
        )[0]
        == "time_limit"
    )


def test_benchmark():
    payload = scenario()
    case = payload["base"]
    template = case["cohorts"].pop("east")
    for i in range(25):
        group = deepcopy(template)
        for j in range(6):
            group["offers"][f"C{j}"] = offer(str(30 + j), 0, 9500)
            case["totals"][f"C{j}"] = 100
        case["cohorts"][str(i)] = group
    case["totals"]["A"] = 100
    cases(payload, "USD", DEFAULTS)
    start = perf_counter()
    result = optimize(case, 5)
    print("25 cohorts, 200 variables", perf_counter() - start, result["outcome"])
    assert result["optimized"]["cost"] == D("4030.8500")


def test_equal_optima_no_service_and_unknown_terms():
    payload = scenario()
    group = payload["base"]["cohorts"]["east"]
    group.update(service="na", qualification="na", target="na")
    for a in group["offers"].values():
        a.update(cost="9", quality="na", capacity="na")
    case = cases(payload, "USD", DEFAULTS)[0]
    first = optimize(case, 5)
    assert first == optimize(case, 5)
    assert first["optimized"]["cost"] == 90
    assert first["optimized"]["cohorts"]["east"]["modeled_bps"] is None
    group["offers"]["A"]["source"] = "historical_minimum"
    with pytest.raises(Invalid):
        cases(payload, "USD", DEFAULTS)


def test_invalid_terms_and_rate_dates():
    for field, value in [
        ("expiry", "2026-12-31"),
        ("cost", "0.00001"),
        ("share", 10001),
        ("baseline", 5),
        ("quality", -1),
        ("eligible", 1),
        ("minimum", -2),
    ]:
        payload = scenario()
        payload["base"]["cohorts"]["east"]["offers"]["A"][field] = value
        with pytest.raises(Invalid):
            cases(payload, "USD", DEFAULTS)


def test_readiness_excludes_unmatched():
    from apps.optimization.screening import screen

    from .test_p5b_metrics import context, row

    data = [
        row(2),
        row(3, carrier="B", mode="ltl"),
        row(4, origin_country=""),
        row(5, None),
        row(6, load_type=""),
    ]
    result = screen(data, context(5))
    assert result["eligible"] == 2 and result["excluded_rows"] == 3
    assert result["status"] == "insufficient_evidence" and len(result["groups"]) == 2
