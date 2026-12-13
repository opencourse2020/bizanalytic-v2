"""Serve the two revision-3 approved synthetic assets from the packaged application tree."""

import json
from hashlib import sha256

from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_safe

JSON_HASH = "74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7"
PDF_HASH = "29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54"


def approved_pair():
    root = settings.BASE_DIR / "docs" / "samples" / "p6b-v2" / "B"
    try:
        with (root / "report.json").open("rb") as stream:
            raw = stream.read(120796 + 1)
        with (root / "report.pdf").open("rb") as stream:
            pdf = stream.read(121811 + 1)
    except OSError:
        return None
    if sha256(raw).hexdigest() != JSON_HASH or sha256(pdf).hexdigest() != PDF_HASH:
        return None
    document = json.loads(raw)
    required = {
        "sample_version": "public-sample-1",
        "version": "report-1",
        "pdf_version": "pdf-1",
        "kind": "advanced",
        "interpretation_origin": "fallback",
        "interpretation_reason": "disabled",
    }
    if document.get("synthetic") is not True or any(
        document.get(k) != v for k, v in required.items()
    ):
        return None
    return document, pdf


@require_safe
def sample_report(request):
    pair = approved_pair()
    sample = {**pair[0], "pdf_url": reverse("public:sample_pdf")} if pair else None
    return render(request, "public/sample_report.html", {"sample_report": sample})


@require_safe
def sample_pdf(request):
    pair = approved_pair()
    if pair is None:
        raise Http404
    response = HttpResponse(pair[1], content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="BizAnalytic-Synthetic-Sample.pdf"'
    response["X-Robots-Tag"] = "noindex"
    return response
