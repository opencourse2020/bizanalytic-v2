from copy import deepcopy
from types import SimpleNamespace

from apps.opportunities.display import finding_labels


def test_hhi_display_preserves_exact_value_and_scale():
    item = {
        "currency": "USD",
        "coverage": {"eligible": 10, "accepted": 12},
        "values": {"shipment_hhi": "0.250000000000"},
        "financial": {"amount": None, "net": None, "classification": "unquantified"},
        "amount_basis": None,
        "overlap": {},
    }
    original = deepcopy(item)
    result = finding_labels(SimpleNamespace(evidence={"findings": []}), item)
    assert result["value_rows"] == [{"label": "Shipment hhi", "display": "0.2500"}]
    assert result["coverage_display"] == "10 eligible of 12 accepted"
    assert result["amount_display"] == "Unavailable"
    assert item == original
