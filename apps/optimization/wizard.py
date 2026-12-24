"""Customer input conversion for the existing scenario-1 validator."""

import re
from decimal import Decimal, localcontext

from django import forms
from django.core.paginator import EmptyPage, Paginator
from django.core.signing import Signer
from django.forms import formset_factory

from apps.analytics.evidence import identity
from apps.reports.numbers import amount
from apps.reports.presentation import entity_label

from .inputs import SOURCE_CHOICES, Invalid, cases, limits


class Percent(forms.CharField):
    def to_python(self, value):
        if value == "na":
            return value
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,2})?", value):
            raise forms.ValidationError("Enter 0 to 100 with up to two decimals, or explicit na.")
        bps = int(Decimal(value) * 100)
        if bps > 10000:
            raise forms.ValidationError("Percentage exceeds 100.")
        return bps


class Count(forms.CharField):
    def to_python(self, value):
        if value == "na":
            return value
        if (
            not isinstance(value, str)
            or not re.fullmatch(r"[0-9]{1,6}", value)
            or int(value) > 100000
        ):
            raise forms.ValidationError("Enter a bounded whole count or explicit na.")
        return int(value)


class CohortForm(forms.Form):
    demand = forms.IntegerField(min_value=0, max_value=100000)
    target = Percent()
    qualification = Percent()
    service = forms.ChoiceField(choices=[("na", "Not applicable"), ("on_time_bps", "On time")])
    terms = forms.CharField(max_length=240)


class OfferForm(forms.Form):
    carrier = forms.CharField(max_length=240)
    eligible = forms.TypedChoiceField(
        choices=[("yes", "Eligible"), ("no", "Ineligible")], coerce=lambda v: v == "yes"
    )
    cost = forms.RegexField(regex=r"\A[0-9]{1,6}(?:\.[0-9]{1,4})?\Z")
    source = forms.ChoiceField(choices=SOURCE_CHOICES)
    reference = forms.CharField(max_length=240)
    effective = forms.CharField(max_length=10)
    expiry = forms.CharField(max_length=10)
    capacity = Count()
    minimum = Count()
    share = Percent()
    quality = Percent()
    baseline = forms.IntegerField(min_value=0, max_value=100000)


class PlanForm(forms.Form):
    start = forms.CharField(max_length=10)
    end = forms.CharField(max_length=10)
    assumptions = forms.CharField(max_length=240)
    provenance = forms.CharField(max_length=240)


class TotalForm(forms.Form):
    carrier = forms.CharField(max_length=240)
    capacity = Count()


class VariationForm(forms.Form):
    cohort = forms.CharField(max_length=240)
    carrier = forms.CharField(max_length=240)
    field = forms.ChoiceField(
        choices=[(k, k.title()) for k in ("cost", "capacity", "total", "target", "share")]
    )
    value = forms.CharField(max_length=32)
    assumption = forms.CharField(max_length=240)

    def clean(self):
        fields = super().clean()
        if "value" in fields:
            if fields.get("field") in ("target", "share"):
                fields["value"] = Percent().clean(fields["value"])
            elif fields.get("field") in ("total", "capacity"):
                fields["value"] = Count().clean(fields["value"])
        return fields


class FormErrors(Invalid):
    def __init__(self, messages):
        self.messages = list(messages)
        super().__init__(" ".join(self.messages))


def rows(form, data, prefix, maximum, minimum=1):
    factory = formset_factory(
        form,
        extra=0,
        max_num=maximum,
        absolute_max=maximum,
        min_num=minimum,
        validate_max=True,
        validate_min=True,
    )
    bound = factory(data, prefix=prefix)
    if not bound.is_valid():
        messages = list(bound.non_form_errors())
        for index, form_errors in enumerate(bound.errors, 1):
            messages.extend(
                f"{prefix} {index}, {field}: {message}"
                for field, errors in form_errors.items()
                for message in errors
            )
        raise FormErrors(messages)
    return [row for row in bound.cleaned_data if row]


def fields(form, data):
    bound = form(data)
    if not bound.is_valid():
        raise FormErrors(
            f"{field}: {message}" for field, errors in bound.errors.items() for message in errors
        )
    return bound.cleaned_data


def keyed(entries, name):
    result = {}
    for row in entries:
        row = row.copy()
        key = row.pop(name)
        if key in result:
            raise Invalid("Duplicate carrier entry.")
        result[key] = row
    return result


def update_cohort(data, saved, key):
    budget = limits()
    offers = keyed(rows(OfferForm, data, "offers", budget["alternatives"]), "carrier")
    updated = {**saved, key: dict(fields(CohortForm, data), offers=offers)}
    if (
        len(updated) > budget["cohorts"]
        or sum(len(g["offers"]) for g in updated.values())
        > min(budget["alternatives"], budget["variables"])
        or sum(g["demand"] for g in updated.values()) > 100000
    ):
        raise Invalid("Combined draft exceeds the planning budget.")
    return updated


def payload(data, saved, currency):
    budget = limits()
    totals = keyed(rows(TotalForm, data, "totals", budget["alternatives"]), "carrier")
    result = dict(
        base=dict(
            fields(PlanForm, data),
            cohorts=saved,
            currency=currency,
            basis="inclusive",
            unit="shipments",
            totals={c: v["capacity"] for c, v in totals.items()},
        ),
        variations=rows(VariationForm, data, "variations", budget["variations"], 0),
    )
    cases(result, currency, budget)
    return result


def review_token(job, draft):
    return Signer(salt="optimization.guided.review").sign(
        identity([job.pk, job.scenario.signature, draft.revision, draft.reviewed])
    )


def group_page(groups, query, currency):
    size = query.get("page_size", "10")
    if size not in {"10", "20", "30"}:
        raise Invalid("Choose 10, 20 or 30 groups.")

    def order(item):
        key, g = item
        gross = sum(Decimal(c["gross"]) for c in g["carriers"].values())
        return -gross, -g["rows"], key

    with localcontext() as context:
        context.prec = 38
        ordered = sorted(groups.items(), key=order)
    try:
        page = Paginator(ordered, int(size)).page(int(query.get("page", "1")))
    except (ValueError, EmptyPage) as exc:
        raise Invalid("Unknown group page.") from exc
    projected = []
    for key, g in page:
        definition = g["definition"]
        projected.append(
            dict(
                group_id=key,
                lane_label=entity_label({"dimension": "lane", "label": definition["lane"]}),
                attributes={
                    k: v if v is not None else "Not recorded"
                    for k, v in definition.items()
                    if k != "lane"
                },
                eligible_count=g["rows"],
                carrier_count=len(g["carriers"]),
                carriers=[
                    dict(
                        label=c,
                        rows=v["rows"],
                        gross_display=amount(v["gross"], currency=currency),
                        mean_display=amount(v["mean"], "per_shipment", currency),
                    )
                    for c, v in sorted(g["carriers"].items())
                ],
            )
        )
    return page, projected
