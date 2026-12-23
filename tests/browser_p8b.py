from urllib.parse import urlsplit

from django.core import mail
from django.urls import reverse
from playwright.sync_api import sync_playwright

from apps.advisory.models import Lead

from .browser_p7b import application_origin as application_origin
from .browser_p7b import persisted


def test_public_advisory_native_post(application_origin):
    with sync_playwright() as tool, tool.chromium.launch(channel="chrome") as browser:
        page = browser.new_page(java_script_enabled=False)
        for service, marketing in (
            ("freight", "freight_advisory"),
            ("ecommerce", "ecommerce_advisory"),
        ):
            page.goto(application_origin + reverse("public:" + marketing))
            page.get_by_role("link", name="Request a consultation").first.press("Enter")
            page.wait_for_url(
                application_origin + reverse("advisory:inquiry") + "?service=" + service
            )
            page.locator("[name=name]").fill("Synthetic advisor inquiry")
            page.locator("[name=email]").fill(service + "@example.invalid")
            with page.expect_response(lambda r: r.request.method == "POST") as event:
                page.get_by_role("button", name="Submit inquiry").press("Enter")
            assert event.value.status == 302
            headers = event.value.request.all_headers()
            assert (
                headers["origin"] == application_origin
                and urlsplit(headers["referer"]).netloc == urlsplit(application_origin).netloc
            )
            page.wait_for_url(application_origin + reverse("advisory:received"))
        assert persisted(Lead.objects.count) == 2 and len(mail.outbox) == 4
