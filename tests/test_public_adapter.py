import json
from datetime import date
from hashlib import sha256
from types import ModuleType
from xml.etree.ElementTree import fromstring

import pytest
from django.urls import resolve, reverse

from apps.core import public
from config.urls import urlpatterns


@pytest.mark.parametrize(
    "name",
    [
        "logiflex",
        "freight_advisory",
        "ecommerce_advisory",
        "pricing",
        "sample_report",
        "about",
        "contact",
        "privacy",
        "terms",
        "blog_index",
    ],
)
def test_public_page(client, name):
    url = reverse("public:" + name)
    response = client.get(url)
    assert response.status_code == 200
    assert response["X-Robots-Tag"] == "noindex"
    assert response.context["public_site"]["indexable"] is False
    assert "public/" + name + ".html" in [t.name for t in response.templates]
    assert resolve(url).view_name == "public:" + name
    assert client.head(url).status_code == 200
    assert client.head(url).content == b""
    assert client.post(url).status_code == 405


def test_pending_content(client):
    assert client.get("/blog/unknown/").status_code == 404
    assert client.get("/blog/").context["articles"] == []
    assert b"/workspace/" not in client.get("/sample-report/").content
    assert client.get("/robots.txt").content == b"User-agent: *\nDisallow: /\n"
    assert client.get("/sitemap.xml").status_code == 404
    assert client.get("/missing/")["X-Robots-Tag"] == "noindex"


def test_real_home_and_contact(client, settings):
    assert reverse("core:home") == "/"
    home = client.get("/")
    assert home.context["public_site"] == {
        "canonical_origin": "",
        "indexable": False,
        "contact_email": "",
    }
    for name in ("accounts:login", "accounts:register"):
        assert reverse(name).encode() in home.content
    assert client.head("/").status_code == 200 and client.put("/").status_code == 405
    assert b"mailto:" not in client.get("/contact/").content
    settings.PUBLIC_CONTACT_EMAIL = "approved@example.invalid"
    contact = client.get("/contact/")
    assert contact.context["public_site"]["contact_email"] == "approved@example.invalid"
    for service in ("freight", "ecommerce"):
        assert f"{reverse('advisory:inquiry')}?service={service}".encode() in contact.content
    # Exercise the real public adapter's fallback when intake is unavailable, as on deployment.
    fallback = ModuleType("public_without_advisory")
    fallback.urlpatterns = [
        route for route in urlpatterns if getattr(route, "namespace", None) != "advisory"
    ]
    settings.ROOT_URLCONF = fallback
    assert b"mailto:approved@example.invalid" in client.get("/contact/").content
    assert client.get("/workspace/").status_code == 302
    assert client.get("/health/live/")["X-Robots-Tag"] == "noindex"


@pytest.mark.django_db
def test_authenticated_home_cta(client, django_user_model):
    user = django_user_model.objects.create_user(
        email="adapter@example.invalid", password="local-test-only"
    )
    client.force_login(user)
    response = client.get("/")
    assert reverse("workspaces:home").encode() in response.content
    assert reverse("accounts:logout").encode() in response.content


def test_drafts_and_indexing(client, settings, monkeypatch):
    assert len(public.ARTICLES) == 2
    for article in public.ARTICLES:
        assert article["status"] == "draft"
        url = reverse("public:blog_article", args=[article["slug"]])
        assert client.get(url).status_code == client.head(url).status_code == 404
        assert client.post(url).status_code == 405
    settings.PUBLIC_INDEXING_ENABLED = True
    settings.PUBLIC_CANONICAL_ORIGIN = "https://public.example"
    settings.ENVIRONMENT = "staging"
    assert client.get("/sitemap.xml").status_code == 404
    assert client.get("/robots.txt").content == b"User-agent: *\nDisallow: /\n"
    settings.ENVIRONMENT = "production"
    published = dict(
        public.ARTICLES[0],
        slug="published-example",
        status="published",
        published_on=date(2026, 1, 1),
    )
    monkeypatch.setattr(public, "ARTICLES", (*public.ARTICLES, published))
    sitemap = client.get("/sitemap.xml")
    paths = [e.text for e in fromstring(sitemap.content).findall(".//{*}loc")]
    wanted = {
        "/",
        "/pricing/",
        "/logiflex/",
        "/about/",
        "/contact/",
        "/blog/",
        "/ecommerce-advisory/",
        "/freight-advisory/",
        "/blog/published-example/",
    }
    assert set(paths) == {"https://public.example" + path for path in wanted}
    assert client.get("/blog/").context["articles"] == [published]
    assert client.get("/blog/published-example/").context["article"] == published
    assert client.get("/").context["public_site"]["indexable"] is True
    assert b'rel="canonical" href="https://public.example/"' in client.get("/").content
    robots = client.get("/robots.txt").content
    for path in ["/account/", "/workspace/", "/admin/"]:
        assert ("Disallow: " + path).encode() in robots
    assert b"Sitemap: https://public.example/sitemap.xml" in robots
    for path in ("/robots.txt", "/sitemap.xml"):
        assert client.head(path).status_code == 200 and client.post(path).status_code == 405


def test_approved_sample_pair(client, settings):
    root = settings.BASE_DIR / "docs/samples/p6b-v2/B"
    raw = (root / "report.json").read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7"
    )
    page = client.get("/sample-report/")
    html = page.content.decode()
    sample = page.context["sample_report"]
    assert "$287,915.00" in html and "99.91%" in html
    assert f'href="{sample["pdf_url"]}"' in html
    for section in sample["sections"]:
        for entry in section["entries"]:
            if entry["ref"]:
                assert html.count(f'id="{entry["ref"]}"') == 1
            for citation in entry["citations"]:
                assert f'href="#{citation["target"]}"' in html
    assert sample == {**json.loads(raw), "pdf_url": reverse("public:sample_pdf")}
    response = client.get(sample["pdf_url"])
    assert response.content == (root / "report.pdf").read_bytes()
    assert (
        sha256(response.content).hexdigest()
        == "29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54"
    )
    assert response["Content-Type"] == "application/pdf" and response["X-Robots-Tag"] == "noindex"
    assert (
        response["Content-Disposition"] == 'attachment; filename="BizAnalytic-Synthetic-Sample.pdf"'
    )
    assert client.head(sample["pdf_url"]).content == b""
    assert client.post(sample["pdf_url"]).status_code == 405
    assert client.get("/sample-report/shipments.csv").status_code == 404


@pytest.mark.parametrize("bad", ["report.pdf", "report.json"])
@pytest.mark.parametrize("missing", [True, False])
def test_incomplete_or_changed_pair_is_unavailable(client, settings, tmp_path, bad, missing):
    source = settings.BASE_DIR / "docs/samples/p6b-v2/B"
    root = tmp_path / "docs/samples/p6b-v2/B"
    root.mkdir(parents=True)
    for name in ("report.pdf", "report.json"):
        if name != bad:
            (root / name).write_bytes((source / name).read_bytes())
        elif not missing:
            (root / name).write_bytes(b"invalid artifact")
    settings.BASE_DIR = tmp_path
    assert client.get("/sample-report/").context["sample_report"] is None
    assert client.get(reverse("public:sample_pdf")).status_code == 404
