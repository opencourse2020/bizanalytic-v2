from django import template

from apps.reports.layout import reading_order
from apps.reports.numbers import amount
from apps.reports.presentation import ratio_operands

register = template.Library()
register.filter("reading_order", reading_order)


@register.filter
def business_percent(bps):
    return amount(bps, "bps")


@register.filter
def operands(kpi):
    if kpi.get("denominator") is None:
        return ()
    return ratio_operands(dict(kpi, id=kpi["metric"]))
