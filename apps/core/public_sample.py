"""Serve the two F7-approved synthetic assets from the packaged application tree."""

import json
from hashlib import sha256

from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_safe

JSON_HASH = "ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1"
PDF_HASH = "ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147"


def approved_pair():
    root = settings.BASE_DIR / "docs" / "samples" / "p6b-v1" / "B"
    try:
        with (root / "report.json").open("rb") as stream:
            raw = stream.read(122336 + 1)
        with (root / "report.pdf").open("rb") as stream:
            pdf = stream.read(121714 + 1)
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
