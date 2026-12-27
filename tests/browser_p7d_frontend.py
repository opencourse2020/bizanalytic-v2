"""P7D integrated frontend acceptance in a real browser.

Every page is an application route served with the project's own middleware (sessions, CSRF,
security headers). Data is synthetic; purchases use the existing offline sandbox fixtures. Set
P7D_SHOTS to a directory to keep screenshots. See docs/design/P7D_INTEGRATED_BROWSER_VALIDATION.md.
"""

import hashlib
import os
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from django.conf import settings as django_settings
from django.http import Http404
from django.template.loader import render_to_string
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.advisory.models import Lead
from apps.analytics import services as analytics
from apps.analytics.models import AnalyticalRun
from apps.commerce import provider
from apps.commerce import services as commerce
from apps.commerce.models import DiagnosticUse, Offer, Purchase
from apps.ingestion import services as intake
from apps.interpretation import services as interpretation
from apps.opportunities import services as opportunities
from apps.optimization import services as optimization
from apps.optimization.models import Execution, ScenarioDraft
from apps.reports import services as reports
from apps.reports.models import Report

from .browser_p7b import application_origin as application_origin
from .browser_p7b import persisted
from .p5a_fixtures import FREIGHT
from .p6b_reference import plan, reference
from .test_p5a_workflow import confirm_options, customer, file, submit
from .test_p8a_commerce import payload, signed

SHOTS = os.environ.get("P7D_SHOTS")
WIDE = {"width": 1440, "height": 900}
TABLET = {"width": 768, "height": 1024}
PHONE = {"width": 375, "height": 812}


def shot(target, name, **options):
    if SHOTS:
        # The sticky bar would otherwise be stitched into the middle of long captures.
        options["style"] = ".bz-topbar { position: static !important; }"
        target.screenshot(path=str(Path(SHOTS) / f"{name}.png"), **options)


def cookie_for(user):
    client = Client()
    client.force_login(user)
    return client.cookies[django_settings.SESSION_COOKIE_NAME].value


@pytest.fixture
def visit(application_origin):
    """Open an authenticated page. A script error on any page fails the test.

    The browser starts with the first page: Playwright's event loop blocks direct ORM calls, so
    tests prepare their data first and read committed state through `persisted` afterwards.
    """
    from playwright.sync_api import sync_playwright

    problems, contexts, running = [], [], {}

    def opened(cookie=None, viewport=WIDE, js=True):
        if not running:
            running["tool"] = sync_playwright().start()
            running["browser"] = running["tool"].chromium.launch(channel="chrome")
        context = running["browser"].new_context(
            viewport=viewport, java_script_enabled=js, base_url=application_origin
        )
        contexts.append(context)
        if cookie:
            context.add_cookies(
                [
                    {
                        "name": django_settings.SESSION_COOKIE_NAME,
                        "value": cookie,
                        "url": application_origin,
                    }
                ]
            )
        page = context.new_page()
        page.set_default_timeout(15000)
        page.on("pageerror", lambda error: problems.append(str(error)))
        return page

    try:
        yield opened
    finally:
        for context in contexts:
            context.close()
        if running:
            running["browser"].close()
            running["tool"].stop()
    assert problems == []


@contextmanager
def native_post(page, expected=302):
    """A submitted form must be a genuine same-origin browser POST with this status."""
    with page.expect_response(lambda r: r.request.method == "POST") as event:
        yield
    response = event.value
    headers = response.request.all_headers()
    origin = "{0.scheme}://{0.netloc}".format(urlsplit(response.url))
    assert response.status == expected, response.status
    assert headers["origin"] == origin and headers["referer"].startswith(origin)
    page.wait_for_load_state()


def fits(page):
    """No horizontal page scrolling."""
    return page.evaluate(
        "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )


def ids(page):
    return page.locator("[id]").evaluate_all("els => els.map(e => e.id)")


def configure(settings, tmp_path, monkeypatch):
    settings.PRIVATE_ROOT = tmp_path / "runtime"
    settings.MEDIA_ROOT = tmp_path / "private"
    settings.REPORTS_VERIFY_ADVANCED = True
    settings.INTERPRETATION = {"provider": "disabled", "external": False}
    monkeypatch.setattr(
        "apps.interpretation.providers.OpenAI.request",
        lambda *args: pytest.fail("Unexpected external provider request"),
    )


def done(job):
    job.refresh_from_db()
    assert job.state == "complete", job.state
    return job


def pipeline(case, model=True):
    """Run the real analytical pipeline on reference dataset A (partial) or B (complete)."""
    owner, workspace = customer("p7d-" + case.lower())
    version = intake.upload(owner, workspace.pk, file(reference(case)), "Synthetic " + case)
    options = confirm_options(
        version,
        charge_basis="inclusive",
        components_disjoint=case == "B",
        distance_basis="actual" if case == "B" else "unknown",
        delivery_clock="duration" if case == "B" else "none",
        period_start="2026-01-01",
        period_end="2026-03-31" if case == "A" else "2026-06-30",
    )
    key = (owner, workspace.pk, version.dataset_id, version.number)
    intake.submit_mapping(*key, **options, revision=version.inspection["revision"])
    version.refresh_from_db()
    intake.finalize(*key, accept_exclusions=case == "A", review_token=version.job_id)
    run = done(analytics.start(*key))
    args = (owner, workspace.pk, run.pk)
    screen = execution = done(optimization.submit(*args))
    if case == "B" and model:
        proposed = plan(screen.evidence["screening"]["groups"])
        execution = done(optimization.submit(*args, proposed, confirmed=True))
    generation = done(opportunities.submit(*args, [execution.pk]))
    job = done(interpretation.submit(*args, [execution.pk], generation.pk))
    return SimpleNamespace(
        owner=owner,
        ws=workspace.pk,
        args=args,
        run=run,
        key=key,
        screen=screen,
        execution=execution,
        generation=generation,
        interpretation=job,
        cookie=cookie_for(owner),
    )


def sandbox(settings, monkeypatch, allowance=1):
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = allowance
    settings.STRIPE_TEST_WEBHOOK_SECRET = "whsec_synthetic"
    Offer.objects.create(price="price_fixture", currency="usd", minor_units=1234, active=True)
    monkeypatch.setattr(
        provider, "create", lambda a: ("cs_test_fixture", "https://checkout.stripe.com/example")
    )


def send(page, path, form):
    """POST a form from the open page. Chrome adds the cookies, Origin and Referer itself."""
    with page.expect_response(lambda r: r.request.method == "POST") as event:
        page.evaluate(
            """([path, form]) => fetch(path, {
                method: "POST", body: new URLSearchParams(form), redirect: "manual"
            }).then(r => r.status)""",
            [path, form],
        )
    sent = event.value.request.all_headers()
    origin = "{0.scheme}://{0.netloc}".format(urlsplit(page.url))
    assert sent["origin"] == origin and sent["referer"].startswith(origin)
    return event.value


def act(page, operation, data, token=True):
    """Ask for a commerce action from the customer's page.

    P8C owns the visible offer, so no form exists for these routes yet.
    """
    form = {}
    if token:
        field = page.locator('[name="csrfmiddlewaretoken"]').first
        form["csrfmiddlewaretoken"] = field.input_value()
    return send(page, reverse("commerce:" + operation, args=[data.ws, data.run.pk]), form)


def buy(data, client, monkeypatch):
    """Entitle through a signed offline sandbox event, then fulfil. No provider is contacted."""
    order, _, event = payload(data.args, monkeypatch)
    assert signed(client, event).status_code == 200
    return order, event, commerce.fulfill(*data.args)


def check_document(page, document):
    """The page shows the sealed document: no lost line, unique ids, every citation resolves."""
    text = " ".join(page.locator("article.bz-report").text_content().split())
    for section in document["sections"]:
        for entry in section["entries"]:
            for line in [entry["title"], *entry["lines"]]:
                assert " ".join(line.split()) in text, line
    found = ids(page)
    assert len(found) == len(set(found))
    anchors = page.locator('a[href^="#"]').evaluate_all(
        "els => els.map(e => e.getAttribute('href').slice(1))"
    )
    assert set(anchors) <= set(found), set(anchors) - set(found)
    # The approved reading order moves whole sections. Each original citation
    # must still be in its own section, in order, with its exact target.
    for number, section in enumerate(document["sections"], 1):
        section_id = section.get("id", f"report-section-{number}")
        links = page.locator(f"#{section_id} a.bz-cite")
        targets = links.evaluate_all("els => els.map(e => e.getAttribute('href').slice(1))")
        assert targets == [c["target"] for e in section["entries"] for c in e["citations"]]
    if document.get("presentation") and document["kind"] == "advanced":
        sequence = page.locator("section.bz-report-section").evaluate_all(
            "els => els.map(e => e.id)"
        )
        assert sequence.index("section-executive") < sequence.index("report-register")
        assert (
            sequence.index("report-register")
            < sequence.index("section-actions")
            < sequence.index("report-comparisons")
        )


def check_projection(page, document):
    """Cards, tables, bars and register repeat presentation-1 exactly."""
    p = document["presentation"]
    cards = page.locator(".bz-kpi-card")
    assert cards.count() == len(p["kpis"]) == 6
    for i, k in enumerate(p["kpis"]):
        card = cards.nth(i)
        assert card.locator(".bz-kpi-label").text_content() == k["label"]
        assert card.locator(".bz-kpi-figure").text_content().strip() == k["display"]
        assert k["coverage_display"] in card.text_content()
        for limitation in k["limitations"]:
            assert limitation in card.text_content()
    for axis in ("carrier", "lane"):
        table = p["comparisons"][axis]
        area = page.locator(f"#report-{axis}-comparison")
        rows = area.locator("tbody tr")
        assert rows.count() == len(table["rows"])
        if not table["rows"]:
            assert "No groups to compare" in area.text_content()
        for i, row in enumerate(table["rows"]):
            shown = rows.nth(i).text_content()
            assert row["label"] in shown and all(c["display"] in shown for c in row["cells"])
    for key, cid in (
        ("monthly_gross", "monthly-gross"),
        ("monthly_cost_per_shipment", "monthly-cost"),
        ("monthly_shipment_count", "monthly-count"),
        ("monthly_on_time_rate", "monthly-on-time"),
    ):
        series = p["series"].get(key)
        chart = page.locator(f"#report-{cid}")
        assert chart.count() == (1 if series else 0)
        if not series:
            continue
        rows = chart.locator("tbody tr[data-status]")
        assert rows.count() == len(series["points"])
        for i, point in enumerate(series["points"]):
            row = rows.nth(i)
            assert point["display"] in row.text_content()
            bar = row.locator(".bz-bar-value")
            if point.get("scale") is None:
                assert bar.count() == 0 and row.locator(".bz-bar-missing").count() == 1
            else:
                assert int(bar.get_attribute("x2")) == point["scale"]
                assert int(bar.get_attribute("x1")) == series["zero_scale"]
    findings = page.locator("#report-register .bz-finding")
    assert findings.count() == len(p["opportunities"])
    for i, o in enumerate(p["opportunities"]):
        shown = findings.nth(i).text_content()
        assert o["title"] in shown
        assert (o["display"] if o["status"] == "available" else "No amount claimed") in shown


def test_partial_coverage_commercial_journey(
    visit, client, settings, tmp_path, monkeypatch, application_origin
):
    """Dataset A: allowance, diagnostic, purchase, advanced report, isolation, PDF and failure."""
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("A")
    sandbox(settings, monkeypatch)
    ws = data.ws
    start = reverse("analytics:start", args=data.key[1:])
    status = reverse("analytics:detail", args=[ws, data.run.pk])
    page = visit(data.cookie, js=False)

    # Preparation with the allowance unused; a missing confirmation is refused by the server.
    page.goto(start)
    access = page.locator("[data-bz-access]")
    assert "No report has been delivered" in access.text_content()
    assert "1 free diagnostic left" in access.text_content()
    assert "USD" not in access.text_content() and "$" not in access.text_content()
    shot(page, "p7d-b-prepare-allowance", full_page=True)
    before = persisted(AnalyticalRun.objects.count)
    page.locator('[name="confirm"]').check()
    with native_post(page):
        page.locator(".bz-confirm-card button").click()
    assert urlsplit(page.url).path == status and persisted(AnalyticalRun.objects.count) == before
    assert "Analysis complete" in page.locator("h2").first.text_content()
    assert "$" not in page.locator("main").text_content()
    offer = page.get_by_role("link", name="See report options")
    assert offer.get_attribute("href") == reverse("commerce:offer", args=[ws, data.run.pk])
    shot(page, "p7d-b-status-commercial-complete", full_page=True)
    assert persisted(DiagnosticUse.objects.count) == persisted(Purchase.objects.count) == 0

    # The free diagnostic, then an exhausted allowance.
    assert act(page, "diagnostic", data, token=False).status == 403
    assert persisted(Report.objects.count) == 0
    created = act(page, "diagnostic", data)
    assert created.status < 400, created.text()
    diagnostic = persisted(Report.objects.get)
    assert act(page, "diagnostic", data).status < 400  # Repeating it reuses the same report.
    assert persisted(Report.objects.count) == persisted(DiagnosticUse.objects.count) == 1
    page.goto(start)
    assert "used its free diagnostics" in access.text_content()
    page.get_by_role("link", name="Open the free diagnostic").click()
    document = persisted(lambda: Report.objects.get(pk=diagnostic.pk).document)
    assert document["kind"] == "diagnostic"
    check_document(page, document)
    check_projection(page, document)
    body = page.locator("main").text_content()
    for hidden in ("Opportunity register", "Monthly trends", "Download PDF", "Action Plan"):
        assert hidden not in body
    shot(page, "p7d-b-diagnostic", full_page=True)
    download = reverse("reports:download", args=[ws, diagnostic.pk])
    assert page.goto(download).status == 404

    # Advanced access does not exist before a verified payment, whatever the address says.
    def denied():
        with pytest.raises(Http404):
            reports.generate(*data.args, "advanced")
        return reports._generate(*data.args, "advanced", interpretation_id=data.interpretation.pk)

    sealed = persisted(denied)
    assert page.goto(reverse("reports:detail", args=[ws, sealed.pk])).status == 404
    assert page.goto(reverse("reports:download", args=[ws, sealed.pk])).status == 404
    assert page.goto(reverse("reports:history", args=[ws])).status == 200
    listed = page.locator("main a").evaluate_all("els => els.map(e => e.getAttribute('href'))")
    assert reverse("reports:detail", args=[ws, sealed.pk]) not in listed

    assert act(page, "fulfill", data).status >= 400  # Asking for delivery does not grant it.
    assert page.goto(reverse("reports:detail", args=[ws, sealed.pk])).status == 404

    def pay():
        _, _, event = payload(data.args, monkeypatch)
        return signed(client, event).status_code

    assert persisted(pay) == 200
    page.goto(start)
    assert act(page, "fulfill", data).status < 400
    paid = persisted(lambda: Report.objects.get(kind="advanced"))
    assert paid.pk == sealed.pk
    page.goto(start)
    page.get_by_role("link", name="Open the advanced report").click()
    detail = reverse("reports:detail", args=[ws, paid.pk])
    assert urlsplit(page.url).path == detail
    check_document(page, paid.document)
    check_projection(page, paid.document)
    # Unavailable is said in words and never drawn or written as zero.
    late = page.locator('.bz-kpi-card[data-metric="on_time_rate"] .bz-kpi-figure')
    assert late.text_content().strip() == "Insufficient evidence"
    assert page.locator("#report-monthly-on-time .bz-bar-value").count() == 0
    assert "269 of 359 eligible" in page.locator(".bz-kpi-grid").text_content()
    shot(page.locator("#report-dashboard"), "p7d-b-dataset-a-dashboard")
    shot(page.locator("#report-comparisons"), "p7d-b-dataset-a-comparisons")

    # The PDF is a real browser download with the sealed renderer's bytes.
    with page.expect_download() as event:
        page.get_by_role("link", name="Download PDF").click()
    pdf = Path(event.value.path()).read_bytes()
    assert pdf[:5] == b"%PDF-" and paid.document["pdf_version"] == "pdf-2"
    pdf_url = reverse("reports:download", args=[ws, paid.pk])
    again = page.context.request.get(pdf_url).body()
    assert hashlib.sha256(pdf).digest() == hashlib.sha256(again).digest()

    # A renderer failure keeps the web report reachable, and the next attempt works.
    def broken(document):
        raise ValueError("synthetic renderer failure")

    with monkeypatch.context() as fault:
        fault.setattr("apps.reports.views.make_pdf", broken)
        assert page.goto(pdf_url).status == 503
        assert "temporarily unavailable" in page.locator("h1").text_content()
        assert "synthetic renderer" not in page.content()
        shot(page, "p7d-b-pdf-unavailable")
    page.get_by_role("link", name="Open the web report").click()
    assert urlsplit(page.url).path == detail and page.locator(".bz-kpi-card").count() == 6
    assert page.context.request.get(pdf_url).status == 200

    # Isolation: another verified customer and an anonymous visitor.
    stranger, other = persisted(lambda: customer("p7d-stranger"))
    foreign = visit(persisted(lambda: cookie_for(stranger)), js=False)
    foreign.goto(reverse("workspaces:home"))
    for operation in ("diagnostic", "checkout", "fulfill"):
        assert act(foreign, operation, data).status == 404
    for path in (detail, pdf_url, status, start):
        assert foreign.goto(path).status == 404
        assert "68,932" not in foreign.content()
    swapped = reverse("reports:detail", args=[other.pk, paid.pk])
    assert foreign.goto(swapped).status == 404
    anonymous = visit(js=False)
    for path in (detail, pdf_url, status, start):
        anonymous.goto(path)
        assert urlsplit(anonymous.url).path == reverse("accounts:login")
    assert persisted(Purchase.objects.count) == persisted(DiagnosticUse.objects.count) == 1


def test_reversed_payment_grants_nothing(visit, client, settings, tmp_path, monkeypatch):
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("A")
    sandbox(settings, monkeypatch, allowance=0)
    order, _, event = payload(data.args, monkeypatch)
    assert signed(client, event, valid=False).status_code == 400
    commerce.process(event)
    refund = {"id": "ch_fixture", "refunded": True, "payment_intent": "pi_fixture"}
    commerce.process(dict(event, id="evt_refund", type="charge.refunded", data={"object": refund}))
    with pytest.raises(provider.Unavailable, match="adjustment_review"):
        commerce.fulfill(*data.args)
    sealed = reports._generate(*data.args, "advanced", interpretation_id=data.interpretation.pk)
    page = visit(data.cookie, js=False)
    page.goto(reverse("analytics:start", args=data.key[1:]))
    access = page.locator("[data-bz-access]").text_content()
    assert "No report has been delivered" in access and "used its free diagnostics" in access
    for name in ("detail", "download"):
        assert page.goto(reverse("reports:" + name, args=[data.ws, sealed.pk])).status == 404
    order_status = page.context.request.get(reverse("commerce:status", args=[data.ws, order.pk]))
    assert order_status.json()["fulfillment"] == "adjustment_review"


def test_status_lifecycle(visit, settings, tmp_path, monkeypatch):
    """Queued, stalled, running, failed, retried and complete, with polling and without scripts."""
    configure(settings, tmp_path, monkeypatch)
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = None
    owner, ws = customer("p7d-status")
    version = intake.upload(owner, ws.pk, file(FREIGHT), "Synthetic status")
    submit(owner, ws, version, charge_basis="inclusive")
    version.refresh_from_db()
    key = (owner, ws.pk, version.dataset_id, version.number)
    intake.finalize(*key, accept_exclusions=False, review_token=version.job_id)
    messages = []
    monkeypatch.setattr(analytics, "publish", messages.append)
    cookie = cookie_for(owner)
    page = visit(cookie, viewport=PHONE, js=False)
    start = reverse("analytics:start", args=key[1:])
    page.goto(start)
    assert "allowance isn't available" in page.locator("[data-bz-access]").text_content()
    page.locator('[name="confirm"]').check()
    with native_post(page):
        page.locator(".bz-confirm-card button").click()
    status = urlsplit(page.url).path
    run = persisted(AnalyticalRun.objects.get)
    assert run.state == "queued" and page.locator("[data-bz-retry]").count() == 0
    assert "Refresh the page to check the status" in page.locator("main").text_content()
    assert fits(page)
    shot(page, "p7d-b-status-queued-375", full_page=True)

    def change(**values):
        persisted(lambda: AnalyticalRun.objects.filter(pk=run.pk).update(**values))

    # With scripts: no reload while nothing changes, then the page follows the server.
    live = visit(cookie)
    requests = []
    live.on("request", lambda r: requests.append((r.method, urlsplit(r.url).path)))
    live.goto(status)
    assert "automatically" in live.locator("[data-bz-poll-status]").text_content()
    change(queued_at=timezone.now() - timedelta(minutes=6))
    live.locator("[data-bz-retry]").wait_for()
    shot(live, "p7d-b-status-stalled", full_page=True)
    change(state="running", queued_at=timezone.now())
    live.locator('[data-bz-poll-state="running"]').wait_for()
    assert "Analysing this version" in live.locator("main").text_content()
    assert live.locator("[data-bz-retry]").count() == 0
    shot(live, "p7d-b-status-running", full_page=True)
    change(state="failed", failure_code="processing_failed")
    live.get_by_role("heading", name="The analysis didn't finish").wait_for()
    assert "processing_failed" not in live.content()
    shot(live, "p7d-b-status-failed", full_page=True)
    assert all(method == "GET" for method, _ in requests)

    # Recovery is the confirmed preparation form, which the server checks again.
    live.locator("[data-bz-retry]").click()
    assert urlsplit(live.url).path == start
    live.locator('[name="confirm"]').check()
    with native_post(live):
        live.locator(".bz-confirm-card button").click()
    assert urlsplit(live.url).path == status
    assert persisted(AnalyticalRun.objects.count) == 1
    assert persisted(AnalyticalRun.objects.get).state == "queued"
    live.wait_for_timeout(300)
    assert persisted(lambda: analytics.execute(messages[-1])) == "complete"
    live.get_by_role("heading", name="Analysis complete").wait_for()
    polls = len(requests)
    live.wait_for_timeout(6000)
    assert len(requests) == polls  # A finished page never polls.
    assert page.goto(status).status == 200
    assert "Analysis complete" in page.locator("main").text_content()


@pytest.mark.parametrize("name,size", [("1440", WIDE), ("768", TABLET), ("375", PHONE)])
def test_advanced_report_reading(visit, settings, tmp_path, monkeypatch, name, size):
    """Dataset B at three widths: values, layout, citations, focus, keyboard and print."""
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("B")
    report = reports.generate(*data.args, "advanced", interpretation_id=data.interpretation.pk)
    path = reverse("reports:detail", args=[data.ws, report.pk])
    page = visit(data.cookie, viewport=size)
    page.goto(path)
    assert fits(page)
    check_document(page, report.document)
    check_projection(page, report.document)
    shot(page, f"p7d-b-report-top-{name}")
    for anchor, label in (
        ("report-dashboard", "dashboard"),
        ("report-comparisons", "comparisons"),
        ("report-register", "register"),
        ("section-executive", "summary"),
        ("section-actions", "action-plan"),
    ):
        shot(page.locator(f"#{anchor}"), f"p7d-b-report-{label}-{name}")

    # Follow a citation, land on its exact evidence below the sticky bar, and come back.
    cite = page.locator("#section-executive a.bz-cite").first
    source, target = cite.get_attribute("id"), cite.get_attribute("href")[1:]
    cite.scroll_into_view_if_needed()
    cite.press("Enter")
    page.wait_for_function(
        """id => { const y = document.getElementById(id).getBoundingClientRect().top;
        const bar = document.querySelector('.bz-topbar').getBoundingClientRect();
        return y >= bar.bottom - 1 && y < innerHeight; }""",
        arg=target,
    )
    assert page.evaluate("document.activeElement.id") == target
    entry = page.locator(f'article[aria-labelledby="{target}"]')
    assert "is-target" in entry.get_attribute("class")
    shot(page, f"p7d-b-report-citation-{name}")
    entry.get_by_role("link", name="Back to the reference").press("Enter")
    page.wait_for_function("id => location.hash === '#' + id", arg=source)
    assert page.evaluate("document.activeElement.id") == source

    # Everything opens from the keyboard, and opened panels still fit.
    summary = page.locator(".bz-kpi-card summary").first
    summary.focus()
    page.keyboard.press("Enter")
    assert page.locator(".bz-kpi-card details").first.get_attribute("open") is not None
    page.locator("details").evaluate_all("els => els.forEach(e => e.open = true)")
    assert fits(page)
    if name == "1440":
        shot(page.locator("#section-authorized-evidence"), "p7d-b-report-appendix-1440")
        page.emulate_media(media="print")
        assert not page.locator(".bz-sidebar").is_visible()
        assert not page.locator(".bz-report-toc").is_visible()
        assert page.locator(".bz-kpi-card").first.is_visible()
        printed = page.pdf(format="A4", print_background=True)
        assert printed[:5] == b"%PDF-"
        if SHOTS:
            (Path(SHOTS) / "p7d-b-browser-print.pdf").write_bytes(printed)


def test_historical_and_scriptless_report(visit, settings, tmp_path, monkeypatch):
    """A document sealed by the previous presentation renders unchanged; both work without JS."""
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("B")
    options = {"interpretation_id": data.interpretation.pk}
    with monkeypatch.context() as earlier:
        earlier.setattr(reports, "PRESENTATION_REVISION", 3)
        old = reports.generate(*data.args, "advanced", **options)
    assert "presentation" not in old.document and "id" not in old.document["sections"][0]
    new = reports.generate(*data.args, "advanced", **options)
    assert new.pk != old.pk and new.document["pdf_version"] == "pdf-2"
    page = visit(data.cookie, js=False, viewport=PHONE)
    page.goto(reverse("reports:detail", args=[data.ws, old.pk]))
    check_document(page, old.document)
    titles = page.locator(".bz-report-section > header h2").all_text_contents()
    assert titles == [s["title"] for s in old.document["sections"]]
    assert page.locator(".bz-kpi-card, .bz-chart, .bz-register").count() == 0
    assert fits(page)
    shot(page, "p7d-b-historical-375")
    pdf = page.context.request.get(reverse("reports:download", args=[data.ws, old.pk]))
    assert pdf.status == 200 and pdf.body()[:5] == b"%PDF-"
    page.goto(reverse("reports:detail", args=[data.ws, new.pk]))
    check_document(page, new.document)
    check_projection(page, new.document)
    assert fits(page)
    cite = page.locator("#section-executive a.bz-cite").first
    target = cite.get_attribute("href")
    cite.click()
    assert urlsplit(page.url).fragment == target[1:]
    assert persisted(lambda: Report.objects.get(pk=old.pk).document) == old.document


def fill_group(page, offers, demand=10, target="90", qualification="80"):
    values = {"demand": demand, "terms": "Same delivery promise and clock"}
    values |= {"target": target, "qualification": qualification}
    for key, value in values.items():
        page.locator(f'[name="{key}"]').fill(str(value))
    page.locator('[name="service"]').select_option("on_time_bps")
    for i, offer in enumerate(offers):
        for key, value in offer.items():
            control = page.locator(f'[name="offers-{i}-{key}"]')
            if key in ("eligible", "source"):
                control.select_option(value)
            else:
                control.fill(str(value))


def offers_for(names, capacity=10):
    common = dict(
        eligible="yes",
        source="quote",
        reference="Synthetic written offer",
        effective="2026-12-01",
        expiry="2027-03-01",
        minimum="na",
        share="100",
    )
    return [
        dict(common, carrier=names[0], cost="210.1250", capacity=capacity, quality="80.00")
        | {"baseline": 0},
        dict(common, carrier=names[1], cost="230.1250", capacity=capacity, quality="100")
        | {"baseline": 10},
    ]


@pytest.mark.parametrize("js,size", [(False, WIDE), (True, PHONE)])
def test_guided_scenario(visit, settings, tmp_path, monkeypatch, js, size):
    """Plan two lanes on two pages, recover from errors and a stale tab, review and submit."""
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("B", model=False)
    page = visit(data.cookie, js=js, viewport=size)
    page.goto(reverse("optimization:detail", args=[data.ws, data.screen.pk]))
    page.get_by_role("link", name="Plan a scenario from this screening").click()
    guided = urlsplit(page.url).path
    assert guided == reverse("optimization:guided", args=[data.ws, data.screen.pk])
    assert "Page 1 of 2" in page.locator(".bz-pager-status").text_content() and fits(page)
    shot(page, f"p7d-b-guided-lanes-{size['width']}")
    groups = data.screen.evidence["screening"]["groups"]
    save = page.get_by_role("button", name="Save this lane")

    def open_group():
        page.get_by_role("link", name="Enter offers").first.click()
        key = page.locator('.bz-guided-form [name="group_id"]').input_value()
        page.locator("#offer-rows").fill("2")
        page.get_by_role("button", name="Update rows").first.click()
        assert page.locator('[name="offers-TOTAL_FORMS"]').input_value() == "2"
        return key, sorted(groups[key]["carriers"])

    first, names = open_group()
    # Nothing is declared for the customer, and a typing slip is caught before the round trip.
    assert page.locator('[name="offers-0-eligible"]').input_value() == ""
    assert page.locator('[name="offers-0-source"]').input_value() == ""
    fill_group(page, offers_for(names), target="90.125")
    save.click()
    assert persisted(ScenarioDraft.objects.count) == 0
    page.locator('[name="target"]').fill("90.00")
    shot(page.locator("#group-form"), f"p7d-b-guided-offers-{size['width']}")
    stale = page.context.new_page()
    stale.goto(page.url)
    with native_post(page):
        save.click()
    saved = persisted(ScenarioDraft.objects.get)
    assert (
        saved.cohorts[first]["target"] == 9000
        and saved.cohorts[first]["offers"][names[0]]["share"] == 10000
    )
    assert page.locator('[name="target"]').input_value() == "90.00" and fits(page)

    # The other tab still holds the old version: refused, nothing lost, one way back.
    fill_group(stale, offers_for(names), target="50")
    with native_post(stale, 409):
        stale.get_by_role("button", name="Save this lane").click()
    assert persisted(ScenarioDraft.objects.get).cohorts == saved.cohorts
    shot(stale, f"p7d-b-guided-stale-{size['width']}")
    stale.get_by_role("link", name="Reload the saved plan").click()
    assert stale.locator('[name="target"]').input_value() == "90.00"
    stale.close()

    # Selections survive paging, and the second page adds to the same plan.
    page.get_by_role("link", name="Next").click()
    assert "1 group in the plan" in page.locator("#lanes").text_content()
    second, more = open_group()
    assert second != first
    fill_group(page, offers_for(more))
    with native_post(page):
        save.click()
    page.get_by_role("link", name="Close without saving").click()
    assert "2 groups in the plan" in page.locator("#lanes").text_content()
    page.get_by_role("link", name="Previous").click()
    assert page.locator("#lanes .bz-chip-success").count() == 1

    # Review the whole plan. The server's refusal keeps the draft.
    page.locator("#variation-rows").fill("1")
    page.locator("#plan .bz-row-count button").click()
    review = page.get_by_role("button", name="Check the whole plan")

    def plan_values(end):
        for key, value in dict(
            start="2027-01-01",
            end=end,
            assumptions="Synthetic planning case",
            provenance="Synthetic demand",
        ).items():
            page.locator(f'#plan [name="{key}"]').fill(value)
        for field in page.locator('#plan [name^="totals-"][name$="-capacity"]').all():
            field.fill("na")
        page.locator('[name="variations-0-cohort"]').select_option(first)
        page.locator('[name="variations-0-carrier"]').fill(names[0])
        page.locator('[name="variations-0-field"]').select_option("cost")
        page.locator('[name="variations-0-value"]').fill("250.50")
        page.locator('[name="variations-0-assumption"]').fill("Quote rises")

    plan_values("2027-06-30")
    with native_post(page, 400):
        review.click()
    alert = page.locator("[data-bz-error-summary]")
    assert "Rate must cover the planning period" in alert.text_content()
    assert page.locator("#confirm").count() == 0
    shot(page, f"p7d-b-guided-error-{size['width']}")
    assert page.locator('[name="end"]').input_value() == "2027-06-30"
    plan_values("2027-01-31")
    with native_post(page):
        review.click()
    confirm = page.locator("#confirm")
    text = " ".join(confirm.text_content().split())
    assert "service target 90.00%" in text and "210.1250 USD" in text and "100.00%" in text
    assert "cost per shipment becomes 250.50 USD" in text and "Quote" in text
    assert "Lane on another page" not in text
    assert len(confirm.locator(".bz-group-row h3").all_text_contents()) == 2
    assert fits(page)
    shot(confirm, f"p7d-b-guided-confirm-{size['width']}")
    run_button = page.get_by_role("button", name="Run this plan")
    executions = persisted(Execution.objects.count)
    run_button.click()  # The browser keeps an unconfirmed plan from leaving the page.
    assert persisted(Execution.objects.count) == executions
    revision = page.locator('[name="revision"]').input_value()
    token = page.locator('#confirm [name="csrfmiddlewaretoken"]').input_value()
    version = page.locator('#confirm [name="version"]').input_value()
    form = {"action": "submit", "version": version, "revision": revision, "confirm": "on"}
    assert send(page, guided, form).status == 403  # No CSRF token.
    form["csrfmiddlewaretoken"] = token
    assert send(page, guided, form | {"revision": revision + "x"}).status == 400
    assert persisted(Execution.objects.count) == executions
    page.locator("#guided-confirm").check()
    with native_post(page):
        run_button.click()
    assert persisted(Execution.objects.count) == executions + 1
    job = persisted(lambda: Execution.objects.select_related("scenario").latest("pk"))
    assert set(job.scenario.inputs["base"]["cohorts"]) == {first, second}
    assert job.scenario.inputs["variations"][0]["value"] == "250.50"
    assert urlsplit(page.url).path == reverse("optimization:detail", args=[data.ws, job.pk])
    assert page.locator(".bz-case").count() == 2 and fits(page)
    shot(page, f"p7d-b-guided-result-{size['width']}", full_page=True)


def test_infeasible_plan_and_commercial_restriction(visit, settings, tmp_path, monkeypatch):
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("B", model=False)
    payload_ = plan(data.screen.evidence["screening"]["groups"])
    cohort = next(iter(payload_["base"]["cohorts"].values()))
    for offer in cohort["offers"].values():
        offer["capacity"] = 1
    job = done(optimization.submit(*data.args, payload_, confirmed=True))
    page = visit(data.cookie, js=False)
    detail = reverse("optimization:detail", args=[data.ws, job.pk])
    page.goto(detail)
    text = page.locator("#case-0").text_content()
    assert "Infeasible" in text and "No validated allocation" in text
    shot(page.locator("#case-0"), "p7d-b-optimization-infeasible")
    guided = reverse("optimization:guided", args=[data.ws, data.screen.pk])
    assert page.goto(guided + "?page=99").status == 400
    page.get_by_role("link", name="Open the first page").click()
    assert page.locator(".bz-group-row").count() == 10
    stranger, _ = persisted(lambda: customer("p7d-other"))
    foreign = visit(persisted(lambda: cookie_for(stranger)), js=False)
    assert foreign.goto(guided).status == foreign.goto(detail).status == 404
    # Commercial customers never reach the internal tools.
    settings.COMMERCE_SANDBOX = True
    for path in (guided, detail, reverse("optimization:history", args=[data.ws])):
        assert page.goto(path).status == 404


def test_pinned_opportunity_case(visit, settings, tmp_path, monkeypatch):
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("B")
    # A later execution exists; the finding must still open the one it was built from.
    newer = plan(data.screen.evidence["screening"]["groups"])
    newer["base"]["assumptions"] = "A later synthetic plan"
    latest = done(optimization.submit(*data.args, newer, confirmed=True))
    assert latest.pk > data.execution.pk
    page = visit(data.cookie)
    page.goto(reverse("opportunities:detail", args=[data.ws, data.generation.pk]))
    page.get_by_role("link", name="Carrier allocation review").first.click()
    finding = urlsplit(page.url).path
    assert "$100.00" in page.locator("main").text_content()
    shot(page, "p7d-b-finding", full_page=True)
    page.locator("[data-bz-case-link]").click()
    where = urlsplit(page.url)
    assert where.path == reverse("optimization:detail", args=[data.ws, data.execution.pk])
    assert where.fragment == "case-0"
    assert "is-target" in page.locator("#case-0").get_attribute("class")
    note = page.locator("[data-bz-case-return]")
    assert f"execution {data.execution.pk}" in note.text_content()
    shot(page, "p7d-b-pinned-case")
    page.get_by_role("link", name="Back to the finding").click()
    assert urlsplit(page.url).path == finding
    forged = reverse("optimization:detail", args=[data.ws, latest.pk]) + "?" + where.query
    assert page.goto(forged).status == 404


def test_advisory_consent(visit, client, settings, tmp_path, monkeypatch):
    configure(settings, tmp_path, monkeypatch)
    data = pipeline("A")
    sandbox(settings, monkeypatch)
    _, _, report = buy(data, client, monkeypatch)
    page = visit(data.cookie, js=False)
    url = reverse("reports:detail", args=[data.ws, report.pk])

    def inquire(consent, status=302):
        page.goto(url)
        page.locator("[data-bz-advisory]").click()
        assert page.locator('[name="report"]').input_value() == str(report.pk)
        assert not page.locator('[name="share_report"]').is_checked()
        assert "68,932" not in page.content()
        page.locator('[name="name"]').fill("Synthetic customer")
        page.locator('[name="email"]').fill("p7d-advisory@example.invalid")
        if consent:
            page.locator('[name="share_report"]').check()
            shot(page, "p7d-b-advisory-consent", full_page=True)
        with native_post(page, status):
            page.get_by_role("button", name="Submit inquiry").click()

    page.goto(url)
    closing = page.locator(".bz-report-closing")
    shot(closing, "p7d-b-advisory-cta")
    assert persisted(Lead.objects.count) == 0
    inquire(False)
    lead = persisted(Lead.objects.get)
    assert lead.report_id is None and lead.consent_at is None
    inquire(True)
    lead = persisted(lambda: Lead.objects.latest("created_at"))
    assert lead.report_id == report.pk and lead.consent_scope == "report-metadata-1"
    # Someone else's report number is refused even with consent ticked.
    stranger, _ = persisted(lambda: customer("p7d-advisory-other"))
    page = visit(persisted(lambda: cookie_for(stranger)), js=False)
    assert page.goto(url).status == 404
    page.goto(f"{reverse('advisory:inquiry')}?service=freight&report={report.pk}")
    page.locator('[name="name"]').fill("Synthetic stranger")
    page.locator('[name="email"]').fill("p7d-other@example.invalid")
    page.locator('[name="share_report"]').check()
    with native_post(page, 400):
        page.get_by_role("button", name="Submit inquiry").click()
    assert "unavailable for sharing" in page.content()
    assert persisted(Lead.objects.count) == 2


def test_signed_axis_geometry(visit):
    """Component fixture: no monthly measure of the reference data is negative.

    The numbers below are hand-written projection values, not evidence from a report. They prove
    that the bars run from the zero line, that zero differs from missing and that gaps show.
    """
    points = [
        ("2026-01", "−$50.00", "available", 0),
        ("2026-02", "$0.00", "available", 33),
        ("2026-03", "$100.00", "partial", 100),
        ("2026-06", "Unavailable", "missing", None),
    ]
    chart = {
        "title": "Component fixture",
        "zero_scale": 33,
        "points": [
            {"label": m, "display": d, "status": s, "coverage_display": "100.00%"}
            | ({"scale": x} if x is not None else {})
            for m, d, s, x in points
        ],
        "gaps": [{"from": "2026-03", "to": "2026-06", "reason": "Missing intervening months"}],
    }
    page = visit(viewport={"width": 700, "height": 400})
    page.goto("/")  # The application's origin, so the page's own stylesheets load.
    styles = "".join(
        f'<link rel="stylesheet" href="/static/css/{name}.css">'
        for name in ("tokens", "base", "components", "pages/app", "pages/analysis")
    )
    html = render_to_string("components/report/bar_chart.html", {"chart": chart, "cid": "t"})
    page.set_content(styles + html, wait_until="load")
    rows = page.locator("tr[data-status]")
    boxes = [
        rows.nth(i)
        .locator("line")
        .evaluate_all(
            "els => els.map(e => [e.getAttribute('class'), e.getBoundingClientRect().left,"
            " e.getBoundingClientRect().right])"
        )
        for i in range(4)
    ]
    axis = [{kind.split()[0]: (a, b) for kind, a, b in row} for row in boxes]
    zero = axis[0]["bz-bar-zero"][0]
    assert abs(axis[0]["bz-bar-value"][1] - zero) < 1.5 and axis[0]["bz-bar-value"][0] < zero - 20
    assert abs(axis[2]["bz-bar-value"][0] - zero) < 1.5 and axis[2]["bz-bar-value"][1] > zero + 40
    assert axis[1]["bz-bar-value"][1] - axis[1]["bz-bar-value"][0] < 1
    assert set(axis[3]) == {"bz-bar-missing"}
    assert "is-negative" in rows.nth(0).locator(".bz-bar-value").get_attribute("class")
    assert "Missing intervening months" in page.locator(".bz-chart-gaps").text_content()
    shot(page.locator(".bz-chart"), "p7d-b-component-signed-axis")


def test_status_follows_a_real_worker(visit, settings, tmp_path, monkeypatch):
    """A browser POST, a Redis message and a separate Celery worker, not eager execution."""
    from celery import Celery
    from celery.contrib.testing.worker import start_worker
    from django.db import connections

    from config import celery_app

    broker = os.environ["CELERY_BROKER_URL"]
    assert urlsplit(broker).scheme == "redis" and urlsplit(broker).hostname == "127.0.0.1"
    configure(settings, tmp_path, monkeypatch)
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = 1
    owner, ws = customer("p7d-worker")
    version = intake.upload(owner, ws.pk, file(FREIGHT), "Synthetic worker")
    submit(owner, ws, version, charge_basis="inclusive")
    version.refresh_from_db()
    key = (owner, ws.pk, version.dataset_id, version.number)
    intake.finalize(*key, accept_exclusions=False, review_token=version.job_id)
    page = visit(cookie_for(owner))
    queue = "p7d-browser-" + uuid4().hex
    app = Celery("p7d-browser", broker=broker, set_as_current=False)
    app.conf.update(
        task_default_queue=queue,
        task_always_eager=False,
        accept_content=["json"],
        task_serializer="json",
        task_ignore_result=True,
        worker_hijack_root_logger=False,
    )
    app.set_current()
    app.set_default()
    try:
        page.goto(reverse("analytics:start", args=key[1:]))
        page.locator('[name="confirm"]').check()
        with native_post(page):
            page.locator(".bz-confirm-card button").click()
        assert page.locator('[data-bz-poll-state="queued"]').count() == 1
        worker = start_worker(
            app, pool="solo", perform_ping_check=False, loglevel="WARNING", queues=[queue]
        )
        persisted(worker.__enter__)
        try:
            assert app.connection_for_read().transport.driver_type == "redis"
            page.get_by_role("heading", name="Analysis complete").wait_for(timeout=30000)
        finally:
            persisted(lambda: worker.__exit__(None, None, None))
        assert persisted(AnalyticalRun.objects.get).state == "complete"
    finally:
        celery_app.set_current()
        celery_app.set_default()
        app.close()
        connections.close_all()
