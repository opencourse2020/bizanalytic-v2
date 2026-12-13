from xml.etree.ElementTree import Element, SubElement, tostring

from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_safe

# Editorial metadata selects only trusted, checked-in article templates.
ARTICLES = (
    {
        "slug": "comparing-carriers-on-comparable-loads",
        "title": "Comparing carriers fairly: why overall averages mislead",
        "excerpt": "A carrier's average cost per shipment describes your load mix as much as its "
        "pricing. Compare like with like, and say when the data is too thin.",
        "meta_description": "Why average cost per shipment by carrier misleads, and how to "
        "compare carriers on comparable loads.",
        "category": "Carrier analysis",
        "status": "draft",
        "published_on": None,
        "related": "logiflex",
        "body_template": "blog/articles/comparing-carriers-on-comparable-loads.html",
    },
    {
        "slug": "fuel-surcharge-is-not-a-fuel-bill",
        "title": "A fuel surcharge is not a fuel bill",
        "excerpt": "The fuel line on a freight invoice is a pricing mechanism, not a measure of "
        "fuel used. What it can and cannot tell you.",
        "meta_description": "What a freight fuel surcharge measures, what it cannot tell you "
        "about fuel efficiency, and why charge components belong apart.",
        "category": "Charge components",
        "status": "draft",
        "published_on": None,
        "related": "freight",
        "body_template": "blog/articles/fuel-surcharge-is-not-a-fuel-bill.html",
    },
)


def indexable():
    return settings.ENVIRONMENT == "production" and settings.PUBLIC_INDEXING_ENABLED


def site_context(request):
    return {
        "public_site": {
            "indexable": indexable(),
            "canonical_origin": settings.PUBLIC_CANONICAL_ORIGIN,
            "contact_email": settings.PUBLIC_CONTACT_EMAIL,
        }
    }


@require_safe
def page(request, template, **context):
    return render(request, f"public/{template}.html", context)


@require_safe
def blog_index(request):
    published = sorted(
        (a for a in ARTICLES if a["status"] == "published"),
        key=lambda a: a["published_on"],
        reverse=True,
    )
    return page(request, "blog_index", articles=published)


@require_safe
def blog_article(request, slug):
    for article in ARTICLES:
        if article["status"] == "published" and article["slug"] == slug:
            return page(request, "blog_article", article=article)
    raise Http404


@require_safe
def robots(request):
    rules = "User-agent: *\nDisallow: /\n"
    if indexable():
        rules = (
            "User-agent: *\nAllow: /\nDisallow: /account/\nDisallow: /workspace/\nDisallow: /admin/\n"
            f"Sitemap: {settings.PUBLIC_CANONICAL_ORIGIN}{reverse('core:sitemap')}\n"
        )
    return HttpResponse(rules, content_type="text/plain")


@require_safe
def sitemap(request):
    if not indexable():
        raise Http404
    routes = [
        "core:home",
        "public:logiflex",
        "public:freight_advisory",
        "public:ecommerce_advisory",
        "public:pricing",
        "public:about",
        "public:blog_index",
        "public:contact",
    ]
    paths = [reverse(name) for name in routes]
    paths.extend(
        reverse("public:blog_article", args=[a["slug"]])
        for a in ARTICLES
        if a["status"] == "published"
    )
    root = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in paths:
        SubElement(SubElement(root, "url"), "loc").text = settings.PUBLIC_CANONICAL_ORIGIN + path
    return HttpResponse(
        tostring(root, encoding="utf-8", xml_declaration=True), content_type="application/xml"
    )


def indexing_headers(get_response):
    def middleware(request):
        response = get_response(request)
        if not indexable():
            response["X-Robots-Tag"] = "noindex"
        return response

    return middleware
