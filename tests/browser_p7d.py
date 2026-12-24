"""Actual private route checks against a locally fulfilled sandbox purchase."""

import hashlib

from django.urls import reverse

from apps.commerce import services
from apps.commerce.models import DiagnosticUse, Purchase

from .browser_p7b import application_origin as application_origin
from .browser_p7b import persisted
from .test_p5c_runs import ready as ready
from .test_p8a_commerce import payload, signed
from .test_p8a_commerce import shop as shop


def test_paid_report_navigation(application_origin, shop, client, settings, monkeypatch):
    from playwright.sync_api import sync_playwright

    owner, workspace, analysis = shop
    client.force_login(owner)
    order, _, event = payload(shop, monkeypatch)
    assert signed(client, event).status_code == 200
    report = services.fulfill(*shop)
    report_url = reverse("reports:detail", args=[workspace, report.pk])
    status_url = reverse("analytics:detail", args=[workspace, analysis])
    pdf_url = reverse("reports:download", args=[workspace, report.pk])
    pdf_response = client.get(pdf_url)
    assert pdf_response.status_code == 200
    digest = hashlib.sha256(b"".join(pdf_response.streaming_content)).digest()
    assert order.pk == Purchase.objects.get().pk
    with sync_playwright() as tool, tool.chromium.launch(channel="chrome") as browser:
        for width, javascript in ((375, False), (1440, True)):
            with browser.new_context(
                viewport={"width": width, "height": 900}, java_script_enabled=javascript
            ) as context:
                context.add_cookies(
                    [
                        {
                            "name": settings.SESSION_COOKIE_NAME,
                            "value": client.cookies[settings.SESSION_COOKIE_NAME].value,
                            "url": application_origin,
                        }
                    ]
                )
                page = context.new_page()
                for path in (status_url, report_url):
                    response = page.goto(application_origin + path)
                    assert (
                        response.status == 200 and "text/html" in response.headers["content-type"]
                    )
                    assert page.url.endswith(path)
                    assert page.locator("h1").is_visible()
                for point in report.document["presentation"]["kpis"]:
                    assert page.locator("[id]").evaluate_all(
                        "(els, id) => els.some(el => el.id === id)", point["ref"]
                    )
                pdf = context.request.get(application_origin + pdf_url)
                assert pdf.ok and hashlib.sha256(pdf.body()).digest() == digest
        assert persisted(lambda: DiagnosticUse.objects.count()) == 0
        assert persisted(lambda: Purchase.objects.count()) == 1
