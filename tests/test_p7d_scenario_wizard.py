import pytest
from django import forms
from django.test import Client
from django.urls import reverse

from apps.opportunities import services as opportunities
from apps.optimization import services, wizard
from apps.optimization.models import ScenarioDraft

from .test_p5a_workflow import customer
from .test_p5c_runs import ready as screening_fixture

ready = screening_fixture


@pytest.mark.parametrize(
    ("text", "expected"), [("0", 0), ("0.01", 1), ("80.15", 8015), ("100.00", 10000), ("na", "na")]
)
def test_percent(text, expected):
    assert wizard.Percent().clean(text) == expected


@pytest.mark.parametrize(
    "text", [None, "", "1.000", "1e1", "NaN", "+1", "-1", "100.01", "1000", "Infinity"]
)
def test_invalid_percent(text):
    with pytest.raises(forms.ValidationError):
        wizard.Percent().clean(text)


def formset(prefix, rows):
    data = {f"{prefix}-TOTAL_FORMS": str(len(rows)), f"{prefix}-INITIAL_FORMS": "0"}
    for i, row in enumerate(rows):
        data.update({f"{prefix}-{i}-{key}": str(v) for key, v in row.items()})
    return data


@pytest.mark.django_db(transaction=True)
def test_signed_guided_scope(ready, client):
    (user, ws, analysis), configuration = ready
    base = configuration["base"]
    key, g = next(iter(base["cohorts"].items()))
    screen = services.submit(user, ws, analysis)
    url = reverse("optimization:guided", args=[ws, screen.pk])
    assert client.get(url).status_code == 302
    client.force_login(user)
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(user)
    assert csrf.post(url, {}).status_code == 403
    assert client.get(url).context["groups"][0]["group_id"] == key
    assert not ScenarioDraft.objects.exists()

    def pct(n):
        return "na" if n == "na" else f"{n // 100}.{n % 100:02d}"

    offers = [
        dict(
            a,
            carrier=c,
            eligible="yes" if a["eligible"] else "no",
            share=pct(a["share"]),
            quality=pct(a["quality"]),
        )
        for c, a in g["offers"].items()
    ]
    data = dict(
        action="save_group",
        version=0,
        group_id=key,
        terms=g["terms"],
        demand=g["demand"],
        target=pct(g["target"]),
        qualification=pct(g["qualification"]),
        service=g["service"],
        **formset("offers", offers),
    )
    assert client.post(url, dict(data, group_id="another")).status_code == 400
    assert client.post(url, data).status_code == 302
    assert client.post(url, data).status_code == 409
    review = {k: base[k] for k in ("start", "end", "assumptions", "provenance")}
    review.update(
        version=1,
        action="review",
        **formset("variations", []),
        **formset("totals", [dict(carrier=c, capacity=v) for c, v in base["totals"].items()]),
    )
    assert client.post(url, review).status_code == 302
    page = client.get(url)
    assert page.context["reviewed"] == dict(base=base, variations=[])
    submission = dict(action="submit", version=2, revision=page.context["revision"], confirm="on")
    assert client.post(url, dict(submission, revision="other")).status_code == 400
    response = client.post(url, submission)
    assert response.status_code == 302
    assert client.get(response.url).context["job"].evidence["level"] == 2

    generated = client.get(response.url).context["job"]
    gen = opportunities.submit(user, ws, analysis, [generated.pk])
    gen.refresh_from_db()
    finding = next(item for item in gen.evidence["findings"] if item["scenario"])
    link = reverse("opportunities:finding", args=[ws, gen.pk, finding["id"]])
    found = client.get(link).context["case_navigation"]
    assert found["execution"] == generated.pk and found["url"].endswith("#case-0")
    assert (
        client.get(found["url"].partition("#")[0]).context["case_navigation"]["return_url"] == link
    )
    other, other_ws = customer("p7d-foreign")
    client.force_login(other)
    assert (
        client.get(reverse("optimization:guided", args=[other_ws.pk, screen.pk])).status_code == 404
    )
    assert client.get(found["url"].partition("#")[0]).status_code == 404


def test_screen_sort_and_pagination():
    lane = [["US", "TX", None, "Origin"], ["US", "CA", None, "Destination"]]
    groups = {
        str(i): {
            "rows": 1,
            "definition": {"lane": lane, "commodity": None},
            "carriers": {"A": {"rows": 1, "gross": str(i), "mean": str(i)}},
        }
        for i in range(31)
    }
    page, rows = wizard.group_page(groups, {"page": "2"}, "USD")
    assert page.paginator.count == 31 and [r["group_id"] for r in rows] == [
        str(i) for i in range(20, 10, -1)
    ]
    assert (
        rows[0]["lane_label"].startswith("Origin")
        and rows[0]["attributes"]["commodity"] == "Not recorded"
    )
    assert rows[0]["carriers"][0]["gross_display"] == "$20.00"
    with pytest.raises(wizard.Invalid):
        wizard.group_page(groups, {"page_size": "100"}, "USD")
