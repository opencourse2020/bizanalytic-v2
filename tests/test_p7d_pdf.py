"""Rendering, private delivery, and historical byte-compatibility regressions."""

import json
from pathlib import Path

import pytest
from django.urls import reverse
from reportlab.platypus.doctemplate import LayoutError

from apps.reports import services
from apps.reports.pdf import make_pdf

from .test_p5c_runs import ready as ready

SAMPLES = Path(__file__).resolve().parents[1] / "docs/samples"


def test_canonical_pdf_identity():
    folder = SAMPLES / "p6b-v2/B"
    stored = json.loads((folder / "report.json").read_bytes())
    assert (
        make_pdf(stored, synthetic_sample=True).getvalue() == (folder / "report.pdf").read_bytes()
    )


def test_projection_long_label_and_multiframe_row():
    stored = json.loads((SAMPLES / "p7d-review-1/B/report.json").read_bytes())
    row = stored["presentation"]["comparisons"]["carrier"]["rows"][0]
    row["label"] = "Synthetic <carrier> & terminal " * 125
    pdf = make_pdf(stored, synthetic_sample=True).getvalue()
    assert b"/Outlines" in pdf and b"/Subtype /Link" in pdf
    row["label"] = chr(0x6F22)
    with pytest.raises(ValueError, match="Unsupported character"):
        make_pdf(stored, synthetic_sample=True)


@pytest.mark.django_db(transaction=True)
def test_negotiated_pdf_failure(ready, settings, monkeypatch, client):
    settings.REPORTS_VERIFY_ADVANCED = True
    args, _ = ready
    report = services.generate(*args, "advanced")
    owner, ws, _ = args
    client.force_login(owner)
    dest = reverse("reports:detail", args=[ws, report.pk])
    dl = reverse("reports:download", args=[ws, report.pk])

    def fail(document):
        raise LayoutError("sensitive internal path")

    monkeypatch.setattr("apps.reports.views.make_pdf", fail)
    for mime in ("application/json", "text/html"):
        error = client.get(dl, HTTP_ACCEPT=mime)
        assert error.status_code == 503 and error["Content-Type"].startswith(mime)
        assert b"sensitive" not in error.content and dest.encode() in error.content
        assert "Accept" in error["Vary"] and "no-store" in error["Cache-Control"]
    html = client.get(dest)
    assert html.status_code == 200
    assert html.context["presentation"] == report.document["presentation"]
    assert html.context["advisory_url"] == reverse(
        "advisory:inquiry", query={"service": "freight", "report": report.pk}
    )
