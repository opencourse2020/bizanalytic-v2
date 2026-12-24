from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import IntegrityError, connections, transaction
from django.http import Http404
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.analytics.evidence import encode, identity
from apps.interpretation import services as interpretation
from apps.opportunities import services as opportunities
from apps.optimization import services as optimization
from apps.reports import services
from apps.reports.models import Report
from apps.reports.pdf import make_pdf
from apps.reports.presentation import HEADINGS, entry, section
from apps.workspaces.models import Workspace

from .test_p5a_workflow import customer
from .test_p5c_runs import ready as ready

pytestmark = pytest.mark.django_db(transaction=True)


def report_url(name, ws, pk):
    return reverse(f"reports:{name}", args=[ws, pk])


def content(document):
    return "\n".join(
        row["title"] + "\n" + "\n".join(row["lines"])
        for part in document["sections"]
        for row in part["entries"]
    )


def charge(document, key):
    section = next(s for s in document["sections"] if s["title"] == "Freight measures")
    return next(e["lines"][0] for e in section["entries"] if e["title"] == key)


@pytest.fixture
def advanced(settings):
    settings.REPORTS_VERIFY_ADVANCED = True


def test_diagnostic_and_access(ready, client, settings):
    args, _ = ready
    owner, ws, analysis = args
    history = reverse("reports:history", args=[ws])
    create = report_url("generate", ws, analysis)
    assert client.get(history).status_code == 302
    client.force_login(owner)
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(owner)
    assert csrf.post(create, {"kind": "diagnostic"}).status_code == 403
    assert client.post(create, {"kind": "advanced"}).status_code == 400
    result = client.post(create, {"kind": "diagnostic"}, follow=True)
    assert result.status_code == 200 and "no-store" in result.headers["Cache-Control"]
    report = Report.objects.get()
    assert report.kind == "diagnostic" and report.interpretation_id is None
    assert "carrier100" in content(report.document)
    assert "3 of 101 identified groups" in content(report.document)
    assert "Interpretation scope" not in {s["title"] for s in report.document["sections"]}
    assert client.get(report_url("download", ws, report.pk)).status_code == 404
    assert services.generate(*args, "diagnostic").pk == report.pk
    with pytest.raises(Http404):
        services.generate(*args, "advanced")
    stranger, other = customer("report-foreign")
    client.force_login(stranger)
    assert client.get(history).status_code == 404
    assert client.get(report_url("detail", other.pk, report.pk)).status_code == 404
    client.force_login(owner)
    Workspace.objects.filter(pk=ws).update(status=Workspace.Status.SUSPENDED)
    assert client.get(report_url("detail", ws, report.pk)).status_code == 404


def test_completed_interpretation_and_pdf(ready, client, advanced, settings, tmp_path):
    args, payload = ready
    owner, ws, analysis = args
    execution = optimization.submit(*args, payload, confirmed=True)
    generation = opportunities.submit(*args, [execution.pk])
    job = interpretation.submit(*args, [execution.pk], generation.pk)
    job.refresh_from_db()
    client.force_login(owner)
    response = client.post(
        report_url("generate", ws, analysis),
        {"kind": "advanced", "interpretation": job.pk},
        follow=True,
    )
    assert response.status_code == 200, (
        response.context["form"].errors if "form" in response.context else ""
    )
    report = Report.objects.get()
    assert report.interpretation_id == job.pk
    assert report.pins["interpretation_signature"] == job.signature
    assert report.pins["generation"] == generation.pk
    assert report.pins["executions"][0]["execution"] == execution.pk
    snapshot = report.document
    assert snapshot["interpretation_origin"] == "fallback"
    assert snapshot["interpretation_reason"] == "disabled"
    assert [s["title"] for s in snapshot["sections"] if s["title"] in HEADINGS] == list(HEADINGS)
    facts = {row["ref"] for part in snapshot["sections"] for row in part["entries"] if row["ref"]}
    assert facts and all(
        ref["target"] in facts
        for part in snapshot["sections"]
        for row in part["entries"]
        for ref in row["citations"]
    )
    assert "carrier100" in content(snapshot) and "carrier1 ·" not in content(snapshot)
    assert job.signature not in encode(snapshot) and "source_row" not in encode(snapshot)
    assert b'id="interpretation-evidence-F1"' in response.content
    assert b'href="#interpretation-evidence-F1"' in response.content
    assert b"Rule-based interpretation" in response.content
    assert b"Portfolio financial aggregate unavailable" in response.content
    assert b"$151.23" in response.content and b"$50.00" in response.content
    path = report_url("download", ws, report.pk)
    pdf = client.get(path)
    payload = b"".join(pdf.streaming_content)
    preview = tmp_path / "synthetic-freight-report.pdf"
    preview.write_bytes(payload)
    print(f"PDF preview {preview}")
    assert pdf["Content-Type"] == "application/pdf" and "attachment" in pdf["Content-Disposition"]
    assert "no-store" in pdf.headers["Cache-Control"] and pdf["X-Content-Type-Options"] == "nosniff"
    assert payload.startswith(b"%PDF-") and payload.strip().endswith(b"%%EOF")
    assert payload == make_pdf(snapshot).getvalue()
    assert b"/Subtype /Link" in payload and b"/URI" not in payload
    with pytest.raises(IntegrityError), transaction.atomic():
        Report.objects.filter(pk=report.pk).update(document={"change": "bad"})

    foreign_user, foreign = customer("pdf-foreign")
    client.force_login(foreign_user)
    assert client.get(path).status_code == 404
    assert client.get(report_url("download", foreign.pk, report.pk)).status_code == 404
    client.force_login(owner)
    settings.REPORTS_VERIFY_ADVANCED = False
    assert client.get(path).status_code == 404
    assert client.get(report_url("detail", ws, report.pk)).status_code == 404
    settings.REPORTS_VERIFY_ADVANCED = True
    settings.ENVIRONMENT = "production"
    assert client.get(path).status_code == 404
    with pytest.raises(Http404):
        services.generate(*args, "advanced")


def test_rule_based_report_without_interpretation(ready, advanced, settings, monkeypatch):
    args, _ = ready
    settings.INTERPRETATION = {"provider": "openai", "model": "offline-test", "external": True}

    def external_call(*a, **kw):
        pytest.fail("Report generation must never dispatch to a provider")

    monkeypatch.setattr("apps.interpretation.providers.OpenAI.request", external_call)
    full = services.generate(*args, "advanced")
    reduced = services.generate(*args, "diagnostic")
    for key, total in (
        ("Gross observed freight charges", "$15,150.00"),
        ("Cost per mile", "Insufficient evidence"),
    ):
        assert charge(full.document, key) == charge(reduced.document, key) == total
    assert full.interpretation_id is None
    assert full.document["interpretation_origin"] == "fallback"
    assert "No optimization evidence selected." in content(full.document)
    assert "No opportunity evidence selected." in content(full.document)
    assert "No supporting case selected for interpretation." in content(full.document)


def test_pins_reject_replacement_and_keep_earlier_result(ready, advanced):
    args, payload = ready
    original = optimization.submit(*args, payload, confirmed=True)
    pinned = interpretation.submit(*args, [original.pk])
    first = services.generate(*args, "advanced", interpretation_id=pinned.pk)
    payload["base"]["assumptions"] = "Synthetic newer plan"
    later = optimization.submit(*args, payload, confirmed=True)
    with pytest.raises(Http404):
        services.generate(*args, "advanced", [later.pk], interpretation_id=pinned.pk)
    second = services.generate(*args, "advanced", [later.pk])
    assert second.pk != first.pk
    read = services.report_for(*args[:2], first.pk)
    assert (
        read.document == first.document and read.pins["executions"][0]["execution"] == original.pk
    )


def test_pdf_fault_does_not_block_web(ready, client, advanced, monkeypatch):
    args, _ = ready
    owner, ws, _ = args
    report = services.generate(*args, "advanced")
    client.force_login(owner)

    def render_error(document):
        raise ValueError("private detail")

    monkeypatch.setattr("apps.reports.views.make_pdf", render_error)
    response = client.get(report_url("download", ws, report.pk))
    assert response.status_code == 503 and b"private detail" not in response.content
    assert client.get(report_url("detail", ws, report.pk)).status_code == 200
    owner.closure_requested_at = timezone.now()
    owner.is_active = False
    owner.save(update_fields=["closure_requested_at", "is_active"])
    revoked = client.get(report_url("detail", ws, report.pk))
    assert revoked.status_code == 302 and revoked.url.startswith("/account/login/")
    revoked = client.get(report_url("download", ws, report.pk))
    assert revoked.status_code == 302 and revoked.url.startswith("/account/login/")


def test_concurrent_equivalent_reports(ready):
    args, _ = ready
    barrier = Barrier(2)

    def produce(_):
        try:
            barrier.wait(timeout=5)
            return services.generate(*args, "diagnostic").pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert len(set(pool.map(produce, range(2)))) == 1


def test_pdf_escapes_report_text():
    document = {
        "dataset_version": 1,
        "kind": "advanced",
        "version": "report-1",
        "pdf_version": "pdf-1",
        "title": "Synthetic freight report",
        "subtitle": "2026 · USD",
        "scope": "6 accepted",
        "sections": [
            section(
                "Evidence",
                [
                    entry(
                        '<link href="https://example.invalid">Carrier & Lane</link>',
                        "The condition is <b>untrusted</b> text.",
                    )
                ],
            )
        ],
    }
    result = make_pdf(document).getvalue()
    assert result.startswith(b"%PDF-") and b"/URI" not in result


@pytest.mark.parametrize("revision", [None, 2, 3])
def test_read_sealed_presentation_revision(ready, revision):
    args, _ = ready
    owner, ws, _ = args
    current = services.generate(*args, "diagnostic")
    assert current.pins["presentation_revision"] == 4
    pins = dict(current.pins)
    pins.pop("projection")
    if revision is None:
        pins.pop("presentation_revision")
    else:
        pins["presentation_revision"] = revision
    historical = dict(
        current.document,
        scope="101 accepted of 101 source records · 0 excluded",
        sections=[
            section(
                "Freight measures", [entry("Gross observed freight charges", "15150.000000 USD")]
            )
        ],
    )
    historical.pop("presentation_revision")
    historical.pop("presentation")
    old = Report.objects.create(
        actor=owner,
        workspace_id=ws,
        analysis_id=current.analysis_id,
        kind="diagnostic",
        pins=pins,
        signature=identity(pins),
        document=historical,
    )
    assert services.report_for(owner, ws, old.pk).document == historical
    assert services.generate(*args, "diagnostic").pk == current.pk
    old.refresh_from_db()
    assert old.pins == pins and old.document == historical
