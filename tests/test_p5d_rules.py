import json
from copy import deepcopy
from datetime import date
from decimal import Decimal as D
from time import perf_counter

import pytest

from apps.analytics.engine import analyze
from apps.analytics.evidence import encode
from apps.opportunities.detection import generate
from apps.opportunities.evidence import Register, priority, public_projection, relationship
from apps.opportunities.financial import impact
from apps.opportunities.registry import RULES, UnsupportedSize, policy

from .test_p5b_metrics import context, row


def sample(i, cost=100, **fields):
    return row(
        i,
        cost,
        **(
            {
                "carrier": "A" if i % 2 else "B",
                "planned_delivery_hours": D(5),
                "actual_delivery_hours": D(5),
                "delivery_status": "delivered",
                "accessorial_cost": D(0),
            }
            | fields
        ),
    )


def inputs(rows, **options):
    ctx = context(len(rows), **options)
    ctx.update(definitions="metrics-1", raw=len(rows), excluded=0)
    evidence = json.loads(encode(analyze(rows, ctx)))
    return (
        {
            "context": ctx,
            "signature": "synthetic",
            "analysis": 42,
            "costs": {},
            "policy": policy(True),
        },
        evidence["scalars"],
        evidence["screening"],
    )


def run(rows, *, targets=None, models=None, costs=None, **options):
    pins, metrics, hits = inputs(rows, **options)
    pins["costs"] = costs or {}
    if targets:
        pins["policy"] = targets
    return generate(pins, rows, metrics, hits, models or {})


def find(result, code):
    return [f for f in result["findings"] if f["rule"] == f"OPP-{code:02}"]


def test_empty_and_missing_sources():
    rows = [sample(i) for i in range(6)]
    result = run(rows)
    assert result["count"] == 0 and set(result["outcomes"]) == set(RULES)
    assert result["aggregate"]["amount"] is None
    pins, _, _ = inputs(rows)
    missing = generate(pins, rows, {}, {}, {})
    assert missing["outcomes"]["OPP-04"] == "insufficient_evidence"
    assert missing["outcomes"]["OPP-07"] == "insufficient_evidence"
    assert missing["outcomes"]["OPP-03"] == "not_applicable"


def test_peer_difference_and_suppression(settings):
    rows = [sample(i, 100 if i % 2 else 125) for i in range(6)]
    result = run(rows)
    (item,) = find(result, 1)
    assert item["financial"] == dict(classification="descriptive_difference", amount=25, net=None)
    assert not find(run(rows, targets=policy(False)), 1)
    assert not find(run(rows, charge_basis="unknown"), 1)
    rows[0]["mode"] = "ltl"
    assert not find(run(rows), 1)
    settings.OPPORTUNITY_THRESHOLDS = {"minimum": 4}
    assert not find(run([sample(i, 100 + i) for i in range(6)]), 1)


def test_compatible_periods():
    rows = [
        sample(
            i, 100 if i < 3 else 120, shipment_date=date(2026, 1 if i < 3 else 2, 4), carrier="A"
        )
        for i in range(6)
    ]
    result = run(rows)
    (lane,) = find(result, 2)
    (network,) = find(result, 9)
    assert lane["financial"]["amount"] == 20 and network["financial"]["amount"] == 60
    assert network["values"]["bridge"] == {"volume": 0, "unit_and_mix": 60}
    assert not find(run(rows, period_start="2026-01-03"), 9)
    rows[-1]["weight_lb"] = D(999)
    assert not find(run(rows), 2)
    rows[-1]["total_freight_cost"] = None
    assert not find(run(rows), 9)


def test_volume_effect():
    rows = [sample(i, shipment_date=date(2026, 1 if i < 3 else 2, 1)) for i in range(7)]
    data = find(run(rows), 9)[0]["values"]
    assert data["bridge"] == {"volume": 100, "unit_and_mix": 0}
    assert data["cost_per_shipment"]["absolute"] == 0


def test_exposure_dependency_service_data_gaps():
    rows = [
        sample(
            i, carrier="A", accessorial_cost=D(30) if i == 0 else None, actual_delivery_hours=D(6)
        )
        for i in range(5)
    ]
    result = run(rows, targets=policy(True, 9000, 6000))
    (fees,) = find(result, 4)
    assert (
        fees["financial"]["classification"] == "observed_exposure"
        and fees["financial"]["amount"] == 30
    )
    assert fees["priority"] == "investigate" and fees["coverage"]["fraction"] == D(".2")
    assert find(result, 6)[0]["values"]["shipment_hhi"] == 1
    assert find(result, 7)[0]["priority"] == "high"
    assert not find(run(rows, components_disjoint=False), 4)
    rows[0].update(delivery_status="pending", actual_delivery_hours=None)
    rows[1].update(delivery_status="cancelled", actual_delivery_hours=None)
    result = run(rows)
    assert not find(result, 7) and find(result, 10)[0]["financial"]["amount"] is None
    assert find(result, 10)[0]["priority"] == "low"
    assert not find(run(rows[:2]), 6)


def test_anomalies_merged_and_projection_private():
    rows = [
        sample(i, v, carrier="Sensitive label")
        for i, v in enumerate([96, 97, 98, 99, 100, 101, 102, 103, 1000])
    ]
    result = run(rows)
    (flag,) = find(result, 5)
    assert {m["method"] for m in flag["values"]["methods"]} == {"iqr", "mad"}
    assert flag["financial"]["amount"] is None
    assert flag["values"]["methods"][0]["threshold"] == "108.0"
    assert encode(result) == encode(run(rows))
    assert "Sensitive label" not in encode(public_projection(result))


def model(diff="50", proof="optimal", feasible=True, level=2):
    case = {
        "currency": "USD",
        "basis": "inclusive",
        "unit": "shipments",
        "start": "2027-01-01",
        "end": "2027-01-31",
        "assumptions": "Private note",
        "cohorts": {"lane": {"demand": 10, "offers": {"A": {"cost": "10"}, "B": {"cost": "20"}}}},
    }

    def side(x):
        return dict(
            cost=str(200 - 10 * x),
            feasible=True,
            violations=[],
            cohorts={
                "lane": {
                    "modeled_bps": str(10000 - 200 * x),
                    "allocations": {"A": {"shipments": x}, "B": {"shipments": 10 - x}},
                }
            },
        )

    before, after = side(5), side(5 + int(diff) // 10)
    before["feasible"] = feasible
    result = dict(
        inputs=case,
        level=level,
        outcome=proof,
        baseline=before,
        optimized=after,
        verified=True,
        diagnostics=[],
        difference=diff,
        percent=None,
    )
    return {
        "signature": "s",
        "screening": {"selected_rows": 6},
        "limitations": ["Operational review required"],
        "results": [result],
    }


def modeled(**args):
    return run([sample(i) for i in range(6)], models={1: model(**args)})


def test_modeled_and_tradeoff():
    result = modeled(proof="feasible")
    (item,) = find(result, 3)
    assert item["values"]["proof"] == "feasible" and item["priority"] == "medium"
    assert item["financial"] == dict(classification="conditional_reduction", amount=50, net=None)
    (trade,) = find(result, 8)
    assert trade["values"]["cost_change"] == -50 and trade["financial"]["amount"] is None
    assert trade["id"] in item["overlap"]["overlapping"]
    assert "Private note" not in encode(public_projection(result))
    assert not find(modeled(diff="0"), 8)
    assert not find(modeled(feasible=False), 8)


@pytest.mark.parametrize("diff", ["0", "-50"])
def test_preserve_nonbenefit(diff):
    result = modeled(diff=diff, proof="feasible")
    assert not find(result, 3)
    assert result["scenario_assessments"][0]["assessment"]["difference"] == D(diff)


@pytest.mark.parametrize("params", [dict(feasible=False), dict(proof="infeasible")])
def test_infeasible(params):
    result = modeled(**params)
    (item,) = find(result, 3)
    assert item["financial"]["amount"] is None and item["priority"] == "investigate"
    assert result["aggregate"]["amount"] is None


def test_conditional_net_integrity():
    cost = dict(
        amount="12.50",
        complete=True,
        reference="Synthetic documented cost",
        currency="USD",
        period=["2027-01-01", "2027-01-31"],
    )
    example = model(level=3)
    result = run([sample(i) for i in range(6)], models={1: example}, costs={"s:0": cost})
    (item,) = find(result, 3)
    assert item["financial"]["net"] == D("37.50") and item["priority"] == "high"
    case = example["results"][0]["inputs"]
    for change in (dict(currency="CAD"), dict(complete=False), dict(period=["2025", "2026"])):
        with pytest.raises(ValueError):
            impact(D(50), cost | change, case)
    assert impact(D(50), cost | {"amount": "70"}, case) == ("unquantified", None, -20)
    assert "annualized" not in encode(result)


def test_overlap_and_priority():
    a = {"id": "a", "period": [1, 2], "scenario": None}
    b = dict(a, id="b")
    assert relationship(a, a, {1}, {1}) == "duplicate"
    assert relationship(a, b, {1}, {1, 2}) == "nested"
    assert relationship(a, b, {1, 3}, {1, 2}) == "overlapping"
    assert relationship(a, b, {1}, {2}) == "independent"
    assert relationship(a, b, set(), {2}) == "unknown"
    assert priority("OPP-03", "limited", "conditional_net", 99999, True)[0] == "investigate"
    result = model()
    result["results"].append(deepcopy(result["results"][0]))
    report = run([sample(i) for i in range(6)], models={1: result})
    f, g = find(report, 3)
    assert f["id"] in g["overlap"]["mutually_exclusive"] and report["aggregate"]["amount"] is None
    assert not any("score" in item for item in report["findings"])


def test_caps_and_duplicate():
    pins, _, _ = inputs([sample(1)])
    reg = Register(pins)
    for _ in range(2):
        reg.add("OPP-04", "network", {}, [1])
    assert len(reg.findings) == 1
    with pytest.raises(UnsupportedSize):
        for i in range(250):
            reg.add("OPP-05", str(i), {}, [i])


def test_benchmark_full_population():
    rows = [
        sample(i, 110 if i >= 19997 else 100, carrier="Zulu" if i >= 19997 else f"C{i % 110}")
        for i in range(20000)
    ]
    pins, metrics, screen = inputs(rows)
    start = perf_counter()
    result = generate(pins, iter(rows), metrics, screen, {})
    print("20000 rows", perf_counter() - start, "seconds", len(encode(result)), "bytes")
    assert find(result, 1)[0]["values"]["means"]["Zulu"] == 110


def test_financial_units_and_adjustments():
    rows = [sample(i, 100 if i % 2 else 120) for i in range(6)]
    rows.append(sample(6, -15, accessorial_cost=D(-2)))
    result = run(rows)
    assert result["adjustments"]["negative_reported_value"] == -15
    assert result["adjustments"]["negative_accessorial_value"] == -2
    assert find(result, 1)[0]["amount_basis"] == "per_shipment"
    assert result["aggregate"]["amount"] is None
    assert not find(result, 4)


def test_policy_boundary_and_priority_order():
    rows = [
        sample(i, actual_delivery_hours=D(6 if i == 0 else 5), accessorial_cost=D(1))
        for i in range(5)
    ]
    result = run(rows, targets=policy(False, 8000, 6000))
    assert not find(result, 7) and not find(result, 6)
    result = run(rows, targets=policy(False, 8001, 5999))
    assert [item["rule"] for item in result["findings"]] == ["OPP-06", "OPP-07", "OPP-04"]
    item = result["findings"][-1]
    assert item["impact"]["financial"] == item["effort"] == "unknown"
    assert item["validation_status"] == "required"
    assert result["pins"]["policy"]["version"] == "thresholds-1"
    with pytest.raises(ValueError):
        policy(True, 10001)


def test_reject_truncated_screen_and_wrong_source_currency():
    rows = [sample(i) for i in range(4)]
    pins, metrics, screen = inputs(rows)
    with pytest.raises(ValueError, match="Incomplete"):
        generate(pins, rows, metrics, dict(screen, flag_count=1), {})
    bad = model()
    bad["results"][0]["inputs"]["currency"] = "CAD"
    with pytest.raises(ValueError, match="Incompatible"):
        run(rows, models={1: bad})
    bad = model()
    bad["results"][0]["verified"] = False
    result = run(rows, models={1: bad})
    assert not find(result, 3) and not find(result, 8)


def test_model_projection_and_nonpositive_net():
    result = modeled()
    item = next(f for f in public_projection(result)["items"] if f["rule"] == "OPP-03")
    assert item["facts"]["baseline_feasible"] and item["facts"]["level"] == 2
    assert item["facts"]["net_status"] == "not_established"
    assert item["amount_basis"] == "scenario_total"
    assert "signature" not in encode(public_projection(result))
    cost = dict(
        reference="confidential",
        amount="51",
        complete=True,
        currency="USD",
        period=["2027-01-01", "2027-01-31"],
    )
    result = run([sample(i) for i in range(6)], models={1: model()}, costs={"s:0": cost})
    item = find(result, 3)[0]
    assert item["financial"]["amount"] is None and item["values"]["net"] == -1
    assert item["priority"] == "investigate" and "confidential" not in encode(
        public_projection(result)
    )


def test_bounds(monkeypatch):
    from apps.opportunities.registry import LIMITS

    rows = [sample(i) for i in range(5)]
    with pytest.raises(UnsupportedSize):
        run(rows, models=dict.fromkeys(range(5)))
    monkeypatch.setitem(LIMITS, "rows", 4)
    with pytest.raises(UnsupportedSize):
        run(rows)
    monkeypatch.setitem(LIMITS, "bytes", 10)
    with pytest.raises(UnsupportedSize):
        run(rows[:3])
