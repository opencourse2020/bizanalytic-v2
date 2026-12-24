from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction
from django.urls import reverse

from apps.analytics.models import AnalyticalRun
from apps.commerce.models import Attempt, DiagnosticUse, Purchase, Receipt
from apps.reports import projection, services
from apps.reports.models import Report

from .test_p5c_runs import ready as ready
from .test_p8a_commerce import payload, signed
from .test_p8a_commerce import shop as shop


@pytest.mark.django_db(transaction=True)
def test_sealed_product_scope_and_fidelity(ready, settings):
    args, _ = ready
    settings.REPORTS_VERIFY_ADVANCED = True
    evidence = AnalyticalRun.objects.get(pk=args[2]).evidence
    for kind, limit in (("diagnostic", 3), ("advanced", 10)):
        report = services.generate(*args, kind)
        report.refresh_from_db()
        document = report.document
        view = document["presentation"]
        assert report.pins["projection"] == view["version"] == "presentation-1"
        assert document["presentation_revision"] == report.pins["presentation_revision"] == 4
        assert [k["metric"] for k in view["kpis"]] == list(projection.KPIS)
        for item in view["kpis"]:
            record = evidence["scalars"][item["metric"]]
            for field in (
                "value",
                "status",
                "numerator",
                "denominator",
                "currency",
                "unit",
                "coverage",
                "eligible",
                "accepted",
            ):
                assert item[field] == record[field]
            assert item["ref"] in view["references"]
        groups = view["comparisons"]["carrier"]
        assert groups["available"] == 101
        assert groups["shown"] == len(groups["rows"]) == limit
        assert groups["omitted"] == 101 - limit
        assert all(row["ref"] in view["references"] for row in groups["rows"])
        if kind == "diagnostic":
            assert (
                not view["series"] and not view["opportunities"] and document["pdf_version"] is None
            )
        else:
            assert report.pins["pdf"] == document["pdf_version"] == "pdf-2"
            for part in document["sections"]:
                for row in part["entries"]:
                    for cite in row["citations"]:
                        assert cite["title"] == view["references"][cite["target"]]
        with transaction.atomic(), pytest.raises(IntegrityError):
            Report.objects.filter(pk=report.pk).update(document={})
        assert services.report_for(*args[:2], report.pk).document == document


def test_signed_chart_scale_missing_and_exact_evidence():
    evidence = {}
    for key in projection.MONTH_METRICS:
        evidence[key] = {
            "unit": "count",
            "currency": None,
            "coverage": ["1", "0"],
            "before": None,
            "after": 0,
        }
    evidence["cost_per_shipment"].update(unit="currency", currency="USD")
    evidence["on_time_rate"].update(unit="fraction")
    evidence["gross_charges"].update(
        unit="currency", currency="USD", before="-2.00000000001", after="6.00000000003"
    )
    result = projection.monthly(
        [
            {
                "from": "2026-01",
                "to": "2026-02",
                "status": "available",
                "limitations": ["Synthetic scale fixture."],
                "changes": evidence,
            }
        ]
    )
    series = result["monthly_gross"]
    assert series["zero_scale"] == 25
    assert [p["scale"] for p in series["points"]] == [0, 100]
    assert Decimal(series["points"][0]["value"]) == Decimal("-2.00000000001")
    missing, zero = result["monthly_shipment_count"]["points"]
    assert missing["value"] is None and missing["status"] == "missing" and "scale" not in missing
    assert zero["value"] == 0 and zero["scale"] == 0


@pytest.mark.django_db(transaction=True)
def test_revision_three_paid_and_free_reports_survive_default_change(shop, client, monkeypatch):
    owner, workspace, _ = shop
    client.force_login(owner)
    _, _, event = payload(shop, monkeypatch)
    assert signed(client, event).status_code == 200
    with monkeypatch.context() as legacy:
        legacy.setattr(services, "PRESENTATION_REVISION", 3)
        old = [services.generate(*shop, kind) for kind in ("diagnostic", "advanced")]
    models = (Report, DiagnosticUse, Purchase, Receipt, Attempt)
    before = [model.objects.count() for model in models]
    for report in old:
        assert report.pins["presentation_revision"] == 3
        assert "presentation" not in report.document
        path = reverse("reports:detail", args=[workspace, report.pk])
        assert client.get(path).status_code == 200
        assert services.generate(*shop, report.kind).pk == report.pk
        assert services.report_for(owner, workspace, report.pk).document == report.document
    advanced = old[1]
    assert advanced.pins["pdf"] == advanced.document["pdf_version"] == "pdf-1"
    path = reverse("reports:download", args=[workspace, advanced.pk])
    response = client.get(path)
    assert response.status_code == 200 and b"".join(response.streaming_content).startswith(b"%PDF-")
    assert [model.objects.count() for model in models] == before
