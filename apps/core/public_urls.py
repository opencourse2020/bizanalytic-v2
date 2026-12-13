from django.urls import path

from . import public, public_sample

app_name = "public"
urlpatterns = [
    path(slug + "/", public.page, {"template": name}, name=name)
    for slug, name in (
        ("logiflex", "logiflex"),
        ("freight-advisory", "freight_advisory"),
        ("ecommerce-advisory", "ecommerce_advisory"),
        ("pricing", "pricing"),
        ("about", "about"),
        ("contact", "contact"),
        ("privacy", "privacy"),
        ("terms", "terms"),
    )
] + [
    path("sample-report/", public_sample.sample_report, name="sample_report"),
    path("sample-report/download.pdf", public_sample.sample_pdf, name="sample_pdf"),
    path("blog/", public.blog_index, name="blog_index"),
    path("blog/<slug:slug>/", public.blog_article, name="blog_article"),
]
