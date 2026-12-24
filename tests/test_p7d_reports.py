"""P7D: analytical preparation, report document, optimization and opportunity presentation.

Frontend tests only. Every page is requested through its real named route with Django's test
client (native POSTs, real CSRF where it matters); no preview routes, header rewriting or harness
overrides. Fixtures are synthetic. Nothing here changes backend behavior.
"""

import hashlib
import json
import re
from datetime import timedelta
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

import pytest
from django.conf import settings as django_settings
from django.template.loader import get_template, render_to_string
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape

from apps.analytics import services as analytics
from apps.analytics.models import AnalyticalRun
from apps.commerce.models import Delivery, DiagnosticUse, Purchase
from apps.ingestion import services as intake
from apps.opportunities import services as opportunities
from apps.optimization import services as optimization
from apps.reports import services as reports
from apps.reports.models import Report

from .p5a_fixtures import FREIGHT
from .test_p5a_workflow import customer, file, submit
from .test_p5c_runs import ready as ready  # noqa: F401  (pytest fixture: completed analysis)

pytestmark = pytest.mark.django_db(transaction=True)
ROOT = Path(django_settings.BASE_DIR)
CANDIDATE = ROOT / "docs" / "samples" / "p7d-review-1"
SAMPLE = ROOT / "docs" / "samples" / "p6b-v2" / "B"


class Collect(HTMLParser):
    """Ids, hrefs, forms (action and named controls) and buttons of one HTML page."""

    def __init__(self):
        super().__init__()
        self.ids, self.hrefs, self.forms, self.buttons = [], [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.hrefs.append(attrs["href"])
        if tag == "form":
            self.forms.append({"action": attrs.get("action"), "names": []})
        elif tag in ("input", "select", "textarea") and self.forms and attrs.get("name"):
            self.forms[-1]["names"].append(attrs["name"])
        if tag == "button" and self.forms:
            self.buttons.append((len(self.forms) - 1, attrs))


def parse(html):
    page = Collect()
    page.feed(html)
    return page


def side_effects():
    return (
        AnalyticalRun.objects.count(),
        Report.objects.count(),
        Purchase.objects.count(),
        Delivery.objects.count(),
        DiagnosticUse.objects.count(),
    )


@pytest.fixture
def version(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "p7d-private"
    user, ws = customer("p7d-analysis")
    v = intake.upload(user, ws.pk, file(FREIGHT), "Synthetic P7D")
    submit(
        user,
        ws,
        v,
        charge_basis="inclusive",
        components_disjoint=True,
        distance_basis="actual",
        delivery_clock="duration",
    )
    v.refresh_from_db()
    intake.finalize(
        user, ws.pk, v.dataset_id, v.number, accept_exclusions=False, review_token=v.job_id
    )
    v.refresh_from_db()
    return user, ws, v


# ---------- WP2 · preparation ----------


def test_preparation_get_shows_exact_version_and_creates_nothing(version, client):
    user, ws, v = version
    client.force_login(user)
    url = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    before = side_effects()
    response = client.get(url)
    assert client.head(url).status_code == 200
    assert side_effects() == before == (0, 0, 0, 0, 0)
    html = response.content.decode()
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    assert f"Prepare an analysis of version {v.number}" in html
    assert v.dataset.name in html and f"{v.accepted_count} accepted of {v.raw_count}" in html
    options = v.mapping["options"]
    assert f"{options['period_start']} to {options['period_end']}" in html
    assert options["currency"] in html and "All-in" in html
    assert "What this data can support" in html and "Limitations to keep in mind" in html
    assert "Nothing runs until you confirm" in html
    page = parse(html)
    forms = [f for f in page.forms if not (f["action"] or "").endswith("/logout/")]
    assert len(forms) == 1 and forms[0]["action"] is None  # native POST to this same URL
    assert sorted(forms[0]["names"]) == ["confirm", "csrfmiddlewaretoken"]
    # tests/browser_p7b.py clicks the first visible non-logout form button.
    first = next(attrs for index, attrs in page.buttons if page.forms[index] is forms[0])
    assert first.get("type") == "submit"
    assert reverse("ingestion:version", args=[ws.pk, v.dataset_id, v.number]) in page.hrefs
    for banned in ("/commercial/", "pricing", "checkout", "USD 49", "$49"):
        assert banned not in html


def test_preparation_invalid_post_and_csrf(version, client):
    user, ws, v = version
    url = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    client.force_login(user)
    response = client.post(url, {})
    html = response.content.decode()
    assert response.status_code == 400 and 'role="alert"' in html
    assert "Confirm before starting" in html and 'aria-invalid="true"' in html
    assert AnalyticalRun.objects.count() == 0
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert csrf.post(url, {"confirm": "on"}).status_code == 403
    assert AnalyticalRun.objects.count() == 0
    done = client.post(url, {"confirm": "on"})
    run = AnalyticalRun.objects.get()
    assert done.status_code == 302 and done.url == reverse("analytics:detail", args=[ws.pk, run.pk])


@pytest.mark.parametrize(
    "allowance,text",
    [
        (None, "allowance isn&#x27;t available"),
        (0, "has used its free diagnostics"),
        (2, "2 free diagnostics left"),
    ],
)
def test_preparation_commercial_access_repeats_server_state(
    version, client, settings, allowance, text
):
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = allowance
    user, ws, v = version
    client.force_login(user)
    url = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    response = client.get(url)
    html = response.content.decode()
    assert response.status_code == 200 and side_effects() == (0, 0, 0, 0, 0)
    assert reverse("analytics:history", args=[ws.pk]) not in html  # raw tools hidden in commerce
    assert text.replace("&#x27;", "'") in html and "No report has been delivered" in html
    for banned in ("price", "usd 49", "$49", "/commercial/", "checkout", "buy"):
        assert banned not in html.lower()


def test_preparation_access_boundaries(version, client, settings):
    user, ws, v = version
    url = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    assert client.get(url).status_code == 302
    stranger, other = customer("p7d-stranger")
    client.force_login(stranger)
    assert client.get(url).status_code == 404
    assert (
        client.get(reverse("analytics:start", args=[other.pk, v.dataset_id, v.number])).status_code
        == 404
    )
    client.force_login(user)
    settings.ENVIRONMENT = "production"
    assert client.get(url).status_code == 404
    assert side_effects() == (0, 0, 0, 0, 0)


# ---------- WP2 · processing, failure, complete ----------


def test_status_page_states(version, client, monkeypatch):
    user, ws, v = version
    client.force_login(user)
    tasks = []
    monkeypatch.setattr(analytics, "publish", tasks.append)
    run = analytics.start(user, ws.pk, v.dataset_id, v.number)
    url = reverse("analytics:detail", args=[ws.pk, run.pk])
    start = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    queued = client.get(url).content.decode()
    assert 'data-bz-poll-state="queued"' in queued and f'data-bz-poll-url="{url}"' in queued
    assert 'role="status"' in queued and "Check status" in queued
    # A restart is offered only when the server says so (B-03).
    assert "data-bz-retry" not in queued and f'href="{start}"' not in queued
    AnalyticalRun.objects.filter(pk=run.pk).update(queued_at=timezone.now() - timedelta(minutes=6))
    stalled = client.get(url).content.decode()
    assert 'data-bz-poll-retry="true"' in stalled and "data-bz-retry" in stalled
    assert f'href="{start}"' in stalled
    for code, message in (
        ("processing_failed", "could not be completed"),
        ("queue_unavailable", "could not be started"),
        ("authorization_changed", "Access to the data"),
        ("unexpected_new_code", "could not be completed"),
    ):
        AnalyticalRun.objects.filter(pk=run.pk).update(state="failed", failure_code=code)
        failed = client.get(url).content.decode()
        assert message in failed and code not in failed, code
        assert "data-bz-poll-url" not in failed and f'href="{start}"' in failed
    AnalyticalRun.objects.filter(pk=run.pk).update(state="running", failure_code="")
    running = client.get(url).content.decode()
    assert 'data-bz-poll-state="running"' in running and "Analysing this version" in running
    assert client.post(start, {"confirm": "on"}).url == url  # the confirmed POST reuses the run
    assert AnalyticalRun.objects.count() == 1


def test_complete_status_page_shows_stored_evidence(version, client):
    user, ws, v = version
    client.force_login(user)
    url = reverse("analytics:start", args=[ws.pk, v.dataset_id, v.number])
    run_url = client.post(url, {"confirm": "on"}).url
    html = client.get(run_url).content.decode()
    assert "Analysis complete" in html and "2500.100000" in html  # stored, unformatted
    assert "Local review tool" in html and "data-bz-poll-url" not in html
    assert reverse("reports:generate", args=[ws.pk, AnalyticalRun.objects.get().pk]) in html


# ---------- WP3 · report document ----------


def report_page(client, ws, pk):
    response = client.get(reverse("reports:detail", args=[ws, pk]))
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    return response.content.decode()


def check_document_page(html, document):
    page = parse(html)
    ids = set(page.ids)
    sections = document["sections"]
    for n, section in enumerate(sections, 1):
        anchor = section.get("id", f"report-section-{n}")
        assert anchor in ids and f"#{anchor}" in page.hrefs
    local = {href[1:] for href in page.hrefs if href.startswith("#")}
    assert local <= ids, local - ids
    targets = {c["target"] for s in sections for e in s["entries"] for c in e["citations"]}
    refs = {e["ref"] for s in sections for e in s["entries"] if e["ref"]}
    assert refs <= ids
    for target in targets:
        assert target in ids and f"#{target}" in page.hrefs, target
    assert len(page.ids) == len(ids), "duplicate ids"
    return page


def test_diagnostic_report_page(ready, client):  # noqa: F811
    (owner, ws, analysis), _ = ready
    client.force_login(owner)
    generate = reverse("reports:generate", args=[ws, analysis])
    rejected = client.post(generate, {"kind": ""})
    body = rejected.content.decode()
    assert rejected.status_code == 400 and not Report.objects.exists()
    assert 'href="#id_kind"' in body and 'id="id_kind"' in body
    client.post(generate, {"kind": "diagnostic"})
    report = Report.objects.get()
    html = report_page(client, ws, report.pk)
    check_document_page(html, report.document)
    assert "Diagnostic" in html and "It has no PDF and no interpretation section" in html
    assert reverse("reports:download", args=[ws, report.pk]) not in html
    assert "How the interpretation was prepared" not in html
    assert "Freight Advisory" in html and "none is a realized saving" in html


def test_advanced_report_page_citations_origin_and_pdf(ready, client, settings):  # noqa: F811
    settings.REPORTS_VERIFY_ADVANCED = True
    args, payload = ready
    owner, ws, analysis = args
    execution = optimization.submit(*args, payload, confirmed=True)
    generation = opportunities.submit(*args, [execution.pk])
    client.force_login(owner)
    response = client.post(
        reverse("reports:generate", args=[ws, analysis]),
        {"kind": "advanced", "generation": generation.pk, "executions": [execution.pk]},
    )
    assert response.status_code == 302, response.content[:400]
    report = Report.objects.get()
    html = report_page(client, ws, report.pk)
    page = check_document_page(html, report.document)
    assert report.document["interpretation_origin"] == "fallback"
    assert "Rule-based interpretation" in html and "BizAnalytic’s rules prepared" in html
    assert reverse("reports:download", args=[ws, report.pk]) in page.hrefs
    assert 'class="bz-cite"' in html and "data-bz-back-ref" in html
    assert re.search(r'aria-label="Evidence F\d+ · [^"]+"', html)
    assert "Portfolio financial aggregate unavailable" in html
    assert generation.signature not in html and execution.scenario.signature not in html


def test_report_page_renders_public_sample_document():
    document = json.loads((SAMPLE / "report.json").read_text(encoding="utf-8"))
    html = render_to_string("p6b/detail.html", {"document": document, "workspace": {"pk": 1}})
    check_document_page(html, document)
    assert "Synthetic data" in html and "Rule-based interpretation" in html
    assert html.count('class="bz-report-section"') == len(document["sections"])
    # Partial coverage stays beside its value, exactly as delivered (no browser-side status).
    partial = [
        line
        for section in document["sections"]
        for entry in section["entries"]
        for line in entry["lines"]
        if "Partial coverage" in line
    ]
    assert partial and all(f"<li>{escape(line)}</li>" in html for line in partial)


def test_report_page_escapes_every_string():
    hostile = '<img src=x onerror="alert(1)">'
    document = {
        "version": "report-1",
        "kind": "advanced",
        "title": hostile,
        "subtitle": hostile,
        "scope": hostile,
        "dataset_version": 1,
        "interpretation_origin": "fallback",
        "interpretation_reason": hostile,
        "sections": [
            {
                "title": hostile,
                "entries": [
                    {
                        "title": hostile,
                        "lines": [hostile],
                        "ref": "x-1",
                        "citations": [{"label": hostile, "target": "x-1"}],
                    }
                ],
            }
        ],
    }
    html = render_to_string("p6b/detail.html", {"document": document, "workspace": {"pk": 1}})
    assert hostile not in html and "&lt;img" in html


# ---------- WP5 / WP6 · optimization and opportunities ----------


def test_optimization_pages(ready, client):  # noqa: F811
    args, payload = ready
    owner, ws, analysis = args
    client.force_login(owner)
    history = client.get(reverse("optimization:history", args=[ws])).content.decode()
    assert "Local review tool" in history
    assert f'action="{reverse("optimization:readiness", args=[ws, analysis])}"' in history
    create = reverse("optimization:create", args=[ws, analysis])
    blank = client.get(create).content.decode()
    assert 'name="configuration"' in blank and 'value="review"' in blank
    assert 'name="confirm"' not in blank and "Prefer a guided form?" in blank
    reviewed = client.post(create, {"configuration": json.dumps(payload), "action": "review"})
    html = reviewed.content.decode()
    assert reviewed.status_code == 200 and 'name="confirm"' in html and 'value="submit"' in html
    assert 'name="revision"' in html and 'aria-current="step">2' in html
    bad = client.post(create, {"configuration": "{", "action": "review"})
    assert bad.status_code == 400 and 'role="alert"' in bad.content.decode()
    # The error summary names the field error and links to the field.
    assert 'href="#id_configuration"' in bad.content.decode()
    execution = optimization.submit(*args, payload, confirmed=True)
    detail = client.get(reverse("optimization:detail", args=[ws, execution.pk])).content.decode()
    assert 'id="case-0"' in detail and 'href="#case-0"' in detail
    assert "Signed difference" in detail and "Independently verified" in detail
    assert execution.scenario.signature not in detail.replace(json.dumps(payload), "")


def test_opportunity_pages(ready, client):  # noqa: F811
    args, payload = ready
    owner, ws, analysis = args
    execution = optimization.submit(*args, payload, confirmed=True)
    generation = opportunities.submit(*args, [execution.pk])
    generation.refresh_from_db()
    client.force_login(owner)
    start = reverse("opportunities:start", args=[ws, analysis])
    assert client.get(start).status_code == 200
    rejected = client.post(start, {"service": "abc", "dependency": "20001"})
    body = rejected.content.decode()
    assert (
        rejected.status_code == 400
        and 'href="#id_service"' in body
        and 'href="#id_dependency"' in body
    )
    assert 'id="id_service"' in body and 'id="id_dependency"' in body
    detail = client.get(reverse("opportunities:detail", args=[ws, generation.pk]))
    html = detail.content.decode()
    assert detail.status_code == 200 and "No portfolio total" in html
    assert generation.evidence["aggregate"]["reason"] in html
    assert "Checked, nothing found" in html or "Detected" in html
    findings = generation.evidence["findings"]
    assert findings, "the synthetic scenario should produce at least one finding"
    for item in findings[:20]:
        assert reverse("opportunities:finding", args=[ws, generation.pk, item["id"]]) in html
    for secret in (generation.signature, execution.scenario.signature):
        assert secret not in html
    item = findings[0]
    url = reverse("opportunities:finding", args=[ws, generation.pk, item["id"]])
    page = client.get(url).content.decode()
    assert "not approval, implementation or proof" in page and "Not yet reviewed" in page
    assert item["references"]["population"] not in page and generation.signature not in page
    review = reverse("opportunities:review", args=[ws, generation.pk, item["id"]])
    assert (
        'id="review-status-0"' in page
        and 'for="review-status-0"' in page
        and 'id="None"' not in page
    )
    invalid = client.post(review, {"status": "approved"})
    rejected = invalid.content.decode()
    assert invalid.status_code == 400 and "The review wasn" in rejected
    assert 'href="#review-status-0"' in rejected and 'id="review-status-0"' in rejected
    assert client.post(review, {"status": "reviewed"}).status_code == 302
    assert ">Reviewed<" in client.get(url).content.decode()


def test_opportunity_zero_findings_is_a_valid_result():
    from django.core.paginator import Paginator

    reason = "No independently reconciled additive financial portfolio."
    job = {
        "pk": 7,
        "state": "complete",
        "analysis_id": 3,
        "evidence": {
            "count": 0,
            "by_priority": {},
            "findings": [],
            "outcomes": {"OPP-01": "not_triggered", "OPP-02": "not_applicable"},
            "aggregate": {"amount": None, "reason": reason},
            "financial_basis": "Observed gross charges exclude negative adjustments.",
        },
    }
    items = Paginator([], 20).get_page(1)
    html = render_to_string("p5d/detail.html", {"workspace": {"pk": 1}, "job": job, "items": items})
    assert "No findings met the rules" in html and "This is a valid result" in html
    assert "Checked, nothing found" in html and "Not applicable to this data" in html
    assert reason in html and "No portfolio total" in html and 'class="bz-finding"' not in html


def test_optional_case_return_renders_nothing_without_a_case():
    assert (
        render_to_string("components/optimization/case_return.html", {"focus": None}).strip() == ""
    )


# ---------- Presentation-1 (B-05, B-06) ----------


def bars(html):
    """(x1, x2, negative) of every drawn bar, in document order."""
    return [
        (int(m[2]), int(m[3]), bool(m[1]))
        for m in re.finditer(r'class="bz-bar-value( is-negative)?" x1="(\d+)" x2="(\d+)"', html)
    ]


@pytest.mark.parametrize("case", ["A", "B"])
def test_review_candidate_renders_its_sealed_projection(case):
    document = json.loads((CANDIDATE / case / "report.json").read_text(encoding="utf-8"))
    html = render_to_string("p6b/detail.html", {"document": document, "workspace": {"pk": 1}})
    check_document_page(html, document)
    p = document["presentation"]
    text = unescape(html)
    assert html.count('class="bz-kpi-card"') == len(p["kpis"]) == 6
    for k in p["kpis"]:
        assert k["display"] in text and k["coverage_display"] in text
        # Raw decimals never reach the page; the formatted evidence entry carries them.
        for raw in (k["value"], k["numerator"], k["denominator"]):
            assert not (isinstance(raw, str) and "." in raw and len(raw) > 9 and raw in text)
    drawn = [
        (s["zero_scale"], point["scale"], point["scale"] < s["zero_scale"])
        for key in ("gross", "cost_per_shipment", "shipment_count", "on_time_rate")
        for s in [p["series"]["monthly_" + key]]
        for point in s["points"]
        if "scale" in point
    ]
    missing = sum("scale" not in q for s in p["series"].values() for q in s["points"])
    assert bars(html) == drawn and html.count('class="bz-bar-missing"') == missing
    assert missing == (3 if case == "A" else 0)
    register = html.split('id="report-register"')[1].split("</section>")[0]
    amounts = re.findall(r'bz-register-amount">(.*?)</p>', register)
    assert [re.sub(r"<[^>]+>", "", a) for a in amounts] == [
        f["display"] if f["status"] == "available" else "No amount claimed"
        for f in p["opportunities"]
    ]  # Same amounts in the same approved order as the JSON and the PDF.
    assert ("No groups to compare" in html) == (case == "A")  # Dataset A identifies no lane.
    assert "must not be added together" in html and "style=" not in html.split("<main")[1]


def test_chart_separates_negative_zero_missing_and_gaps():
    def point(month, display, status, **extra):
        return dict(label=month, display=display, status=status, coverage_display="50.00%", **extra)

    chart = {
        "title": "Component fixture",
        "zero_scale": 40,
        "points": [
            point("2026-01", "−$4.00", "available", scale=0),
            point("2026-02", "$0.00", "available", scale=40),
            point("2026-03", "$6.00", "partial", scale=100),
            point("2026-06", "Unavailable", "missing"),
        ],
        "gaps": [
            {"from": "2026-03", "to": "2026-06", "reason": "Missing intervening months"},
        ],
    }
    html = render_to_string("components/report/bar_chart.html", {"chart": chart, "cid": "t"})
    assert bars(html) == [(40, 0, True), (40, 40, False), (40, 100, False)]
    assert html.count('class="bz-bar-missing"') == 1 and "$0.00" in html
    row = html.index("Break in the months")
    assert html.index("$6.00") < row < html.index('<th scope="row">2026-06')
    assert "2026-03 to 2026-06: not compared. Missing intervening months." in html
    # Isolated months have no point, so their gap must be stated without one.
    empty = {"title": "Empty", "zero_scale": 0, "points": [], "gaps": chart["gaps"]}
    html = render_to_string("components/report/bar_chart.html", {"chart": empty, "cid": "t"})
    assert "No comparable months" in html and "<svg" not in html
    assert "2026-03 to 2026-06: not compared" in html


def test_projection_strings_are_escaped_and_diagnostics_stay_diagnostic():
    document = json.loads((CANDIDATE / "B" / "report.json").read_text(encoding="utf-8"))
    hostile = '<img src=x onerror="alert(1)">'
    p = document["presentation"]
    p["kpis"][0].update(label=hostile, display=hostile, status_label=hostile, limitations=[hostile])
    p["comparisons"]["carrier"]["rows"][0]["label"] = hostile
    p["opportunities"][0].update(title=hostile, condition=hostile, assumptions=[hostile])
    p["series"]["monthly_gross"]["points"][0].update(label=hostile, display=hostile)
    context = {"document": document, "workspace": {"pk": 1}}
    html = render_to_string("p6b/detail.html", context)
    assert hostile not in html and html.count("&lt;img") >= 8
    document.update(kind="diagnostic")
    p.update(series={}, opportunities=[])
    html = render_to_string("p6b/detail.html", context)
    assert "report-register" not in html and "Monthly trends" not in html
    assert "Opportunity register" not in html


def test_pdf_failure_page_and_advisory_link(ready, client, settings, monkeypatch):  # noqa: F811
    settings.REPORTS_VERIFY_ADVANCED = True
    (owner, ws, analysis), _ = ready
    client.force_login(owner)
    report = reports.generate(owner, ws, analysis, "advanced")
    url = reverse("reports:detail", args=[ws, report.pk])
    page = parse(client.get(url).content.decode())
    link = next(h for h in page.hrefs if h.startswith(reverse("advisory:inquiry")))
    assert unescape(link) == f"{reverse('advisory:inquiry')}?service=freight&report={report.pk}"

    def fail(document):
        raise ValueError("synthetic")

    monkeypatch.setattr("apps.reports.views.make_pdf", fail)
    download = reverse("reports:download", args=[ws, report.pk])
    response = client.get(download, HTTP_ACCEPT="text/html")
    html = response.content.decode()
    assert response.status_code == 503 and url in parse(html).hrefs
    assert "Your report is saved and unchanged" in html and "synthetic" not in html


def test_page_assets_and_templates_compile():
    names = sorted(
        str(p.relative_to(ROOT / "templates")).replace("\\", "/")
        for p in (ROOT / "templates").rglob("*.html")
    )
    for name in names:
        get_template(name)
    for name in (
        "p5b/start.html",
        "p5c/guided.html",
        "p6b/pdf_unavailable.html",
        "p5b/detail.html",
        "p5b/history.html",
        "p5c/create.html",
        "p5c/detail.html",
        "p5c/history.html",
        "p5d/detail.html",
        "p5d/finding.html",
        "p5d/history.html",
        "p5d/start.html",
        "p6b/detail.html",
        "p6b/generate.html",
    ):
        origin = get_template(name).origin.name.replace("\\", "/")
        assert origin.endswith(f"/templates/{name}") and "/apps/" not in origin, name
    js = (ROOT / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert '"[data-bz-poll-state][data-bz-poll-url]"' in js and "runMax = 12" in js
    css = (ROOT / "static" / "css" / "pages" / "analysis.css").read_text(encoding="utf-8")
    assert "@media print" in css and "scroll-margin-top" in css
    # P7D adds no motion of its own; base.css and components.css already honour reduced motion.
    assert "animation" not in css and "transition" not in css
    base = (ROOT / "static" / "css" / "base.css").read_text(encoding="utf-8")
    assert "prefers-reduced-motion: reduce" in base


def test_public_sample_pair_identity_unchanged():
    # P7D must not touch the owner-approved public pair (P7A final acceptance report).
    expected = {
        "report.json": "74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7",
        "report.pdf": "29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54",
    }
    for name, digest in expected.items():
        assert hashlib.sha256((SAMPLE / name).read_bytes()).hexdigest() == digest, name
