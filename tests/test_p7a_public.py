"""P7A public website: template rendering checks that need no database.

Most tests route through tests/p7a_urls.py, the harness that carries the proposed public routes
(docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md). These are template and contract checks, not proof
that the production adapter exists: one test renders against the real project URLconf to show the
pages already degrade safely without it.
"""

import json
import re
from datetime import date
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import Resolver404, resolve

from tests.p7a_urls import DRAFT_ARTICLES

HARNESS = "tests.p7a_urls"

PAGES = {
    "/": "public/home.html",
    "/logiflex/": "public/logiflex.html",
    "/freight-advisory/": "public/freight_advisory.html",
    "/ecommerce-advisory/": "public/ecommerce_advisory.html",
    "/pricing/": "public/pricing.html",
    "/sample-report/": "public/sample_report.html",
    "/about/": "public/about.html",
    "/blog/": "public/blog_index.html",
    f"/blog/{DRAFT_ARTICLES[0]['slug']}/": "public/blog_article.html",
    f"/blog/{DRAFT_ARTICLES[1]['slug']}/": "public/blog_article.html",
    "/contact/": "public/contact.html",
    "/privacy/": "public/privacy.html",
    "/terms/": "public/terms.html",
}

BANNED = [
    "annualized",
    "$118",
    "prototype",
    "lorem",
    "testimonial",
    "soc 2",
    "iso 27001",
    "gdpr",
    "certified",
]


@pytest.fixture
def harness(settings):
    settings.ROOT_URLCONF = HARNESS
    return settings


def ids(html):
    return re.findall(r'\sid="([^"]+)"', html)


def hrefs(html):
    return re.findall(r'\shref="([^"]*)"', html)


def visible_text(html):
    html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S)
    return re.sub(r"<[^>]+>", " ", html)


@pytest.mark.parametrize("url", list(PAGES))
def test_public_page_contract(client, harness, url):
    response = client.get(url)
    assert response.status_code == 200
    assert PAGES[url] in [t.name for t in response.templates]
    assert "layouts/public.html" in [t.name for t in response.templates]
    html = response.content.decode()

    assert len(re.findall(r"<h1\b", html)) == 1
    assert len(re.findall(r"<title>", html)) == 1
    assert '<meta name="description" content="' in html
    assert '<meta name="robots" content="noindex, nofollow">' in html
    assert f'<link rel="canonical" href="http://testserver{url}">' in html
    assert 'id="main-content"' in html and 'id="site-menu"' in html

    page_ids = ids(html)
    assert len(page_ids) == len(set(page_ids)), "duplicate id"

    for href in hrefs(html):
        assert href and href != "#", f"empty or dead link on {url}"
        assert not href.endswith(".html") and ".html#" not in href, href
        if href.startswith("#"):
            assert href[1:] in page_ids, f"in-page anchor {href} has no target on {url}"
        elif href.startswith("/"):
            path = urlsplit(href).path
            if not path.startswith("/static/"):
                try:
                    resolve(path)
                except Resolver404:
                    pytest.fail(f"{href} on {url} does not resolve")

    text = visible_text(html).lower()
    for word in BANNED:
        assert word not in text, f"{word!r} on {url}"


def test_head_requests_and_methods(client, harness):
    assert client.head("/pricing/").status_code == 200
    assert client.post("/pricing/").status_code == 405


def test_unknown_article_is_404(client, harness):
    assert client.get("/blog/no-such-article/").status_code == 404


def test_public_pages_degrade_without_adapter():
    """With the real URLconf only core:home and accounts exist; pages must still render."""
    request = RequestFactory().get("/pricing/")
    request.user = SimpleNamespace(is_authenticated=False)
    html = render_to_string("public/pricing.html", request=request)
    assert 'href=""' not in html
    assert 'href="/account/register/"' in html  # accounts:register is a real route
    assert "/logiflex/" not in html  # unrouted, so omitted rather than dead


def test_indexing_and_canonical_follow_backend_flag(harness):
    request = RequestFactory().get("/pricing/")
    request.user = SimpleNamespace(is_authenticated=False)
    site = {"indexable": True, "canonical_origin": "https://example.com"}
    html = render_to_string("public/pricing.html", {"public_site": site}, request=request)
    assert '<meta name="robots" content="index, follow">' in html
    assert '<link rel="canonical" href="https://example.com/pricing/">' in html


@pytest.mark.parametrize(
    "template", ["public/sample_report.html", "public/privacy.html", "public/terms.html"]
)
def test_pending_pages_stay_noindex_when_site_is_indexable(harness, template):
    request = RequestFactory().get("/")
    request.user = SimpleNamespace(is_authenticated=False)
    site = {"indexable": True, "canonical_origin": "https://example.com"}
    html = render_to_string(template, {"public_site": site}, request=request)
    assert '<meta name="robots" content="noindex, nofollow">' in html


def test_signed_in_navigation_posts_logout_with_csrf(harness):
    request = RequestFactory().get("/")
    request.user = SimpleNamespace(is_authenticated=True)
    html = render_to_string("public/home.html", request=request)
    assert html.count('<form method="post" action="/account/logout/"') == 3
    assert "csrfmiddlewaretoken" in html
    assert 'href="/account/logout/"' not in html
    assert 'href="/workspace/"' in html
    assert "Log in" not in html


def test_sample_report_pending_state_has_no_figures(client, harness):
    html = client.get("/sample-report/").content.decode()
    text = visible_text(html)
    assert "Sample report · Synthetic data · Rule-based interpretation" in text
    assert "being prepared" in text
    assert not re.search(r"\$\s?\d", text), "no financial figures before the canonical sample"
    assert not [h for h in hrefs(html) if "pdf" in h.lower()], "no PDF link without a real PDF"


def test_pricing_is_consistent_and_provisional(client, harness):
    pricing = visible_text(client.get("/pricing/").content.decode())
    logiflex = visible_text(client.get("/logiflex/").content.decode())
    for text in (pricing, logiflex):
        assert "$0" in text and "$49" in text and "Provisional" in text
        assert "one-time purchase" in text
        assert "per dataset" not in text.lower(), "entitlement unit is a P8A decision"
        assert "subscription" in text.lower()
        assert set(re.findall(r"\$\d+", text)) <= {"$0", "$49"}
    assert pricing.count("Custom quote") >= 2


def test_advisory_ctas_fall_back_to_contact_until_p8b(client, harness):
    for url in ("/freight-advisory/", "/ecommerce-advisory/", "/pricing/"):
        html = client.get(url).content.decode()
        assert 'href="/contact/#advisory"' in html
        assert "<form" not in html.replace('<form method="post" action="/account/logout/"', "")


def test_contact_page_shows_no_invented_address(client, harness):
    html = client.get("/contact/").content.decode()
    assert "mailto:" not in html and "Not yet open" in html


def test_contact_email_appears_only_when_supplied(harness):
    request = RequestFactory().get("/contact/")
    request.user = SimpleNamespace(is_authenticated=False)
    site = {"contact_email": "hello@example.com"}
    html = render_to_string("public/contact.html", {"public_site": site}, request=request)
    assert 'href="mailto:hello@example.com"' in html


def test_blog_empty_state(harness):
    request = RequestFactory().get("/blog/")
    request.user = SimpleNamespace(is_authenticated=False)
    html = render_to_string("public/blog_index.html", {"articles": []}, request=request)
    assert "No articles have been published yet." in html


def test_draft_article_is_noindex_and_undated(client, harness):
    html = client.get(f"/blog/{DRAFT_ARTICLES[0]['slug']}/").content.decode()
    assert '<meta name="robots" content="noindex, nofollow">' in html
    assert "Draft · not yet published" in html
    assert "<time" not in html and "application/ld+json" not in html


def test_published_article_structured_data_is_escaped(harness, settings):
    settings.ROOT_URLCONF = HARNESS
    article = dict(
        DRAFT_ARTICLES[0],
        status="published",
        published_on=date(2027, 1, 15),
        title='Rates "vs" history </script><b>',
    )
    request = RequestFactory().get(f"/blog/{article['slug']}/")
    request.user = SimpleNamespace(is_authenticated=False)
    site = {"indexable": True}
    html = render_to_string(
        "public/blog_article.html", {"article": article, "public_site": site}, request=request
    )
    block = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    data = json.loads(block.group(1))
    assert data["@type"] == "BlogPosting" and data["datePublished"] == "2027-01-15"
    assert data["headline"] == article["title"]
    assert "<b>" not in html
    assert '<time datetime="2027-01-15">January 15, 2027</time>' in html
    assert '<meta name="robots" content="index, follow">' in html
