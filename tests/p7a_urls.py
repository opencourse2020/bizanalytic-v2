"""P7A harness URLconf: the project's real routes plus the proposed public routes.

Test and local preview use only. Settings never reference it. Codex owns the production adapter;
this module is the executable form of docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md, so the
templates can be rendered and browsed with their real named routes before the adapter lands.
"""

from django.http import Http404
from django.shortcuts import render
from django.urls import include, path
from django.views.decorators.http import require_safe
from django.views.generic import TemplateView

from config import urls as project_urls

# Demonstration drafts: original text, unpublished, no dates. Mirrors the proposed registry shape.
DRAFT_ARTICLES = [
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
]


def page(template_name):
    return require_safe(TemplateView.as_view(template_name=template_name))


@require_safe
def blog_index(request):
    return render(request, "public/blog_index.html", {"articles": DRAFT_ARTICLES})


@require_safe
def blog_article(request, slug):
    for article in DRAFT_ARTICLES:
        if article["slug"] == slug:
            return render(request, "public/blog_article.html", {"article": article})
    raise Http404("Unknown article")


public_patterns = (
    [
        path("logiflex/", page("public/logiflex.html"), name="logiflex"),
        path("freight-advisory/", page("public/freight_advisory.html"), name="freight_advisory"),
        path(
            "ecommerce-advisory/",
            page("public/ecommerce_advisory.html"),
            name="ecommerce_advisory",
        ),
        path("pricing/", page("public/pricing.html"), name="pricing"),
        path("sample-report/", page("public/sample_report.html"), name="sample_report"),
        path("about/", page("public/about.html"), name="about"),
        path("blog/", blog_index, name="blog_index"),
        path("blog/<slug:slug>/", blog_article, name="blog_article"),
        path("contact/", page("public/contact.html"), name="contact"),
        path("privacy/", page("public/privacy.html"), name="privacy"),
        path("terms/", page("public/terms.html"), name="terms"),
    ],
    "public",
)

urlpatterns = [
    # Shadows the temporary core/home.html view; reverse("core:home") still gives "/".
    path("", page("public/home.html")),
    path("", include(public_patterns)),
    # Keep the P7A fallback harness independent of the later advisory adapter.
    *(
        route
        for route in project_urls.urlpatterns
        if getattr(route, "namespace", None) != "advisory"
    ),
]
