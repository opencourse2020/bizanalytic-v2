"""Repeat the actual pipeline on synthetic PostgreSQL test data and optionally export the samples."""

import csv
import json
import os
import re
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path
from time import perf_counter

import pytest
from django.http import Http404
from django.urls import reverse
from django.utils.html import escape

from apps.analytics import services as analytics
from apps.analytics.evidence import identity
from apps.ingestion import services as intake
from apps.interpretation import services as interpretation
from apps.opportunities import services as opportunities
from apps.optimization import services as optimization
from apps.reports import services
from apps.reports.pdf import make_pdf
from apps.reports.presentation import HEADINGS, opportunity_section

from .p6b_reference import SEED, plan, reference
from .test_p5a_workflow import confirm_options, customer, file
from .test_p5c_runs import ready as ready
from .test_p6b_reports import content

ORIGINAL = Path(__file__).resolve().parents[1] / "docs" / "samples" / "p6b-v1"
CANDIDATE = ORIGINAL.with_name("p6b-numeric-candidate")
pytestmark = pytest.mark.django_db(transaction=True)


def pretty(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def completed(job):
    job.refresh_from_db()
    assert job.state == "complete", job.failure
    return job


@pytest.mark.django_db(transaction=True, reset_sequences=True)
@pytest.mark.parametrize("case", ["A", "B"])
@pytest.mark.parametrize("revision", [3, 4])
def test_reference_pipeline(case, revision, settings, tmp_path, client, monkeypatch):
    monkeypatch.setattr(services, "PRESENTATION_REVISION", revision)
    settings.PRIVATE_ROOT = tmp_path / "runtime"
    settings.MEDIA_ROOT = tmp_path / "private"
    settings.REPORTS_VERIFY_ADVANCED = True
    settings.INTERPRETATION = {"provider": "disabled", "external": False}
    monkeypatch.setattr(
        "apps.interpretation.providers.OpenAI.request",
        lambda *args: pytest.fail("Unexpected external provider request"),
    )
    owner, workspace = customer("reference-" + case)
    source = reference(case)
    v = intake.upload(owner, workspace.pk, file(source), "Synthetic reference " + case)
    options = confirm_options(
        v,
        charge_basis="inclusive",
        components_disjoint=case == "B",
        distance_basis="actual" if case == "B" else "unknown",
        delivery_clock="duration" if case == "B" else "none",
        period_start="2026-01-01",
        period_end="2026-03-31" if case == "A" else "2026-06-30",
    )
    owner_args = (owner, workspace.pk, v.dataset_id, v.number)
    # The confirmed mapping time participates in the immutable source signature and priority ties.
    with monkeypatch.context() as clock:
        clock.setattr(
            "apps.ingestion.services.timezone.now", lambda: datetime(2026, 12, 12, tzinfo=UTC)
        )
        intake.submit_mapping(*owner_args, **options, revision=v.inspection["revision"])
    v.refresh_from_db()
    assert v.excluded_count == int(case == "A") and v.raw_count == (360 if case == "A" else 1080)
    intake.finalize(*owner_args, accept_exclusions=case == "A", review_token=v.job_id)
    run = completed(analytics.start(*owner_args))
    args = (owner, workspace.pk, run.pk)
    execution = completed(optimization.submit(*args))
    config = {"mapping": options, "accept_exclusions": case == "A", "seed": SEED}
    if case == "B":
        proposed = plan(execution.evidence["screening"]["groups"])
        execution = completed(optimization.submit(*args, proposed, confirmed=True))
        model = execution.evidence["results"][0]
        assert model["verified"] and model["outcome"] == "optimal" and model["baseline"]["feasible"]
        assert Decimal(model["difference"]) == 100
        # Store the business input with a logical selector, never the private cohort key.
        base = dict(proposed["base"])
        base["cohorts"] = {"first_by_canonical_definition": next(iter(base["cohorts"].values()))}
        config["scenario"] = {"base": base, "variations": []}
    else:
        assert execution.evidence["outcome"] == "insufficient_evidence"
    opts = [execution.pk]
    generation = completed(opportunities.submit(*args, opts))
    job = completed(interpretation.submit(*args, opts, generation.pk))
    assert job.evidence["origin"] == "fallback" and job.evidence["reason"] == "disabled"
    start = perf_counter()
    sources = (run, execution, generation, job)
    signatures = [identity(source.evidence) for source in sources]
    report = services.generate(*args, "advanced", interpretation_id=job.pk)
    assembly = perf_counter() - start
    diagnostic = services.generate(*args, "diagnostic")
    for record, signature in zip(sources, signatures, strict=True):
        record.refresh_from_db()
        assert identity(record.evidence) == signature
    advanced = services.report_for(owner, workspace.pk, report.pk).document
    titles = [s["title"] for s in advanced["sections"]]
    assert [t for t in titles if t in HEADINGS] == list(HEADINGS)
    client.force_login(owner)
    html = client.get(reverse("reports:detail", args=[workspace.pk, report.pk])).content.decode()
    assert all(
        str(escape(line)) in html
        for section in advanced["sections"]
        for e in section["entries"]
        for line in [e["title"], *e["lines"]]
    )
    response = client.get(reverse("reports:detail", args=[workspace.pk, diagnostic.pk]))
    for title in [
        "Optimization evidence",
        "Opportunity evidence",
        "Monthly comparisons",
        "Indexed charge investigations",
        "Matched carrier comparisons",
        *HEADINGS,
    ]:
        assert title not in str(diagnostic.document) and title.encode() not in response.content
    assert "Opportunity preview" in str(diagnostic.document)
    foreign, other = customer("foreign-reference-" + case)
    with pytest.raises(Http404):
        services.generate(foreign, other.pk, run.pk, "advanced", interpretation_id=job.pk)
    # Reconcile the gross independently of every analytical routine.
    charges = [
        Decimal(r["FreightCost_USD"])
        for r in csv.DictReader(StringIO(source.decode()))
        if r["ShipmentID"] and r["FreightCost_USD"] and Decimal(r["FreightCost_USD"]) >= 0
    ]
    scalars = run.evidence["scalars"]
    assert Decimal(scalars["gross_charges"]["value"]) == sum(charges)
    assert scalars["financial_count"]["value"] == len(charges)
    screen = run.evidence["screening"]
    register = generation.evidence
    classes = sorted({f["financial"]["classification"] for f in register["findings"]})
    assert "unquantified" in classes
    if case == "A":
        assert screen["peer_rows"] == 0 and scalars["on_time_rate"]["value"] is None
        assert scalars["financial_count"]["value"] < v.accepted_count
    else:
        assert screen["flag_count"] > 0 and register["count"] > 1
        assert int(scalars["late_count"]["value"]) > 0 and len(run.evidence["comparisons"]) == 5
        assert any(
            Decimal(m["value"] or 0) < 0 for k, m in scalars.items() if k.startswith("negative_")
        )
        assert any(f["overlap"] for f in register["findings"])
    expected = {
        "raw": v.raw_count,
        "accepted": v.accepted_count,
        "excluded": v.excluded_count,
        "metrics": {
            k: scalars[k]["value"]
            for k in (
                "gross_charges",
                "financial_count",
                "on_time_rate",
                "completion_rate",
                "fuel_charges",
                "accessorial_charges",
            )
        },
        "method_hits": screen["flag_count"],
        "peer_rows": screen["peer_rows"],
        "opportunities": register["count"],
        "classifications": classes,
        "comparisons": len(run.evidence["comparisons"]),
        "optimization": execution.evidence["outcome"],
    }
    if revision == 4:
        # Review export of the exact sealed synthetic report; never consumed by the public adapter.
        document = advanced | {"sample_version": "p7d-review-2", "synthetic": True}
        data = pretty(document)
        assert not re.search(
            rb"[0-9a-f]{64}|/workspace/|source_row|workspace_id|interpretation_signature", data
        )
        assert document["presentation"]["version"] == "presentation-1"
        assert document["presentation_revision"] == 4 and document["pdf_version"] == "pdf-2"
        pdf = make_pdf(document, synthetic_sample=True).getvalue()
        assert pdf == make_pdf(json.loads(data), synthetic_sample=True).getvalue()
        assert b"/Outlines" in pdf and b"/Lang (en-US)" in pdf
        assert b"/Subtype /Link" in pdf and b"/URI" not in pdf
        assert json.loads((ORIGINAL / case / "expected.json").read_bytes()) == expected
        destination = ORIGINAL.with_name("p7d-review-2") / case
        artifacts = {"report.json": data, "report.pdf": pdf}
        if os.environ.get("P7D_EXPORT_REFERENCES") == "1":
            destination.mkdir(exist_ok=True, parents=True)
            for name, value in artifacts.items():
                (destination / name).write_bytes(value)
        else:
            for name, value in artifacts.items():
                assert (destination / name).read_bytes() == value
        return
    # Static public artifact can only originate here, from this local synthetic fixture.
    document = advanced
    if case == "B":
        document = {
            k: advanced[k]
            for k in (
                "version",
                "pdf_version",
                "kind",
                "title",
                "subtitle",
                "scope",
                "interpretation_origin",
                "interpretation_reason",
                "sections",
            )
        }
        document.update(
            sample_version="public-sample-1",
            synthetic=True,
            title="Synthetic freight report · commercial demonstration",
        )
    serialized = pretty(document)
    assert not re.search(
        rb"[0-9a-f]{64}|/workspace/|source_row|workspace_id|interpretation_signature|\b(?:carrier|lane)\d+\b",
        serialized,
    )
    start = perf_counter()
    pdf = make_pdf(document, synthetic_sample=case == "B").getvalue()
    duration = perf_counter() - start
    pages = len(re.findall(rb"/Type /Page\b", pdf))
    assert pages > 1 and b"/Subtype /Link" in pdf and b"/URI" not in pdf
    ids = [e["ref"] for section in document["sections"] for e in section["entries"] if e["ref"]]
    assert len(ids) == len(set(ids))
    assert all(
        c["target"] in ids
        for s in document["sections"]
        for e in s["entries"]
        for c in e["citations"]
    )
    if case == "B":
        assert "dataset_version" not in document and document["synthetic"] is True
        assert "16.67%" in content(document) and "17.86%" in content(document)
    print(
        f"Case {case}: assembly={assembly:.3f}s pdf={duration:.3f}s bytes={len(serialized)} PDF={len(pdf)} pages={pages}"
    )
    original = ORIGINAL / case
    assert (original / "shipments.csv").read_bytes().replace(b"\r\n", b"\n") == source
    assert json.loads((original / "configuration.json").read_bytes()) == config
    assert json.loads((original / "expected.json").read_bytes()) == expected
    if case == "B":
        accepted = {
            "report.json": "ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1",
            "report.pdf": "ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147",
        }
        for name, digest in accepted.items():
            assert sha256((original / name).read_bytes()).hexdigest() == digest
    historical = json.loads((original / "report.json").read_bytes())
    assert (
        make_pdf(historical, synthetic_sample=case == "B").getvalue()
        == (original / "report.pdf").read_bytes()
    )
    assert {k: v for k, v in historical.items() if k not in {"sections", "scope"}} == {
        k: v for k, v in document.items() if k not in {"sections", "scope"}
    }
    assert historical["scope"] == document["scope"].replace(",", "")
    for old_section, new_section in zip(historical["sections"], document["sections"], strict=True):
        assert old_section["title"] == new_section["title"]
        for old, new in zip(old_section["entries"], new_section["entries"], strict=True):
            assert {k: v for k, v in old.items() if k != "lines"} == {
                k: v for k, v in new.items() if k != "lines"
            }
            for previous, current in zip(old["lines"], new["lines"], strict=True):
                if previous != current:
                    assert re.search(r"\d|Unavailable|True|False", previous)
    for doc in (document, diagnostic.document):
        assert not re.search(r"(?<!\d)\d+\.\d{7,}|\d[eE][+-]\d+", content(doc))
    if case == "B":
        facts = {
            e["ref"]: e["lines"] for section in document["sections"] for e in section["entries"]
        }
        for ref, value in {
            "F1": "$287,915.00",
            "F2": "99.91%",
            "F5": "$266.84",
            "F6": "$2.71/mile",
            "F10": "0.1667",
            "F11": "16.67%",
            "F13": "5.56%",
            "F15": "94.72%",
            "F16": "85.73%",
            "F17": "94.72%",
        }.items():
            assert value in facts["interpretation-evidence-" + ref]
        for value in (
            "$0.2668/lb",
            "−$40.00",
            "Baseline $2,301.25",
            "Modeled cost $2,201.25",
            "Signed difference $100.00",
            "Service target 90.00% · Qualification 80.00%",
            "85.88% to 85.38% · change −0.50 percentage points",
        ):
            assert value in content(document)
    files = {
        "diagnostic.json": pretty(diagnostic.document),
        "report.json": serialized,
        "report.pdf": pdf,
    }
    destination = CANDIDATE / case
    if os.environ.get("P6B_EXPORT_REFERENCES") == "1":
        destination.mkdir(exist_ok=True, parents=True)
        for name, data in files.items():
            (destination / name).write_bytes(data)
    else:
        for name, data in files.items():
            assert (destination / name).read_bytes() == data


def test_empty_opportunity_and_glyph_boundaries():
    assert "No opportunity evidence selected" in str(opportunity_section(None))
    empty = opportunity_section({"findings": [], "count": 0, "outcomes": {}})
    assert "0 findings" in str(empty)
    from apps.reports.pdf import pdf_text

    with pytest.raises(ValueError, match="Unsupported character"):
        pdf_text("漢")


def test_infeasible_and_adverse_comparison(ready, settings):
    settings.REPORTS_VERIFY_ADVANCED = True
    args, payload = ready
    (group,) = payload["base"]["cohorts"]
    offers = payload["base"]["cohorts"][group]["offers"]
    offers["A"]["baseline"] = 10
    offers["B"]["baseline"] = 0
    payload["variations"] = [
        dict(
            cohort=group,
            carrier="B",
            field="capacity",
            value=0,
            assumption="Synthetic capacity removed",
        )
    ]
    execution = completed(optimization.submit(*args, payload, confirmed=True))
    document = services.generate(*args, "advanced", [execution.pk]).document
    report_text = content(document)
    assert "101 eligible shipments · 101 carriers" in report_text
    assert "Signed difference −$50.00" in report_text
    assert "Outcome infeasible" in report_text and "Baseline feasible No" in report_text
    assert "The infeasible baseline cannot establish a benefit" in report_text
    assert "Modeled cost Unavailable" in report_text


def test_html_and_pdf_long_label_and_busy_renderer():
    from django.template.loader import render_to_string

    from apps.reports.pdf import PDF_BUILD_LOCK
    from apps.reports.presentation import entry, section

    label = "<em>" + "Long carrier name " * 13 + "& Sons</em>"
    doc = {
        "title": "Freight",
        "dataset_version": 1,
        "version": "report-1",
        "pdf_version": "pdf-1",
        "kind": "advanced",
        "subtitle": "Synthetic",
        "scope": "One shipment",
        "sections": [section("Carrier", [entry(label, "Verified display value")])],
    }
    page = render_to_string("p6b/detail.html", dict(document=doc, workspace={"pk": 1}))
    assert "&lt;em&gt;" in page and label not in page
    with PDF_BUILD_LOCK, pytest.raises(ValueError, match="busy"):
        make_pdf(doc)
    assert make_pdf(doc).getvalue().startswith(b"%PDF-")
