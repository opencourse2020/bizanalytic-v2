"""Generate templates/reports/report_prototype.html from real evidence-1 output (synthetic inputs).

Every figure is read from the engine's evidence and only formatted here: decimal strings are
parsed with Decimal and rounded once, half-even, for presentation. Nothing is recalculated.
Usage: python -I docs/design/tools/p5b_report/gen_report.py <out.html> <evidence_q3.json> <evidence_screen.json>
"""

import json
import sys
from decimal import ROUND_HALF_EVEN
from decimal import Decimal as D
from html import escape

OUT, Q3, SCREEN = sys.argv[1:4]
E = json.load(open(Q3, encoding="utf-8"))
S = json.load(open(SCREEN, encoding="utf-8"))
M = E["scalars"]
CTX = E["context"]
OPT = CTX["options"]
CUR = escape(OPT["currency"])
SYMBOL = {"USD": "$", "CAD": "CA$", "EUR": "€", "GBP": "£", "MXN": "MX$"}

# Frontend copy keyed by metric ID. The ID stays visible for traceability (Codex to confirm names).
LABELS = {
    "raw_count": "Source rows",
    "excluded_count": "Excluded rows",
    "shipment_count": "Accepted shipments",
    "financial_count": "Shipments with eligible charges",
    "financial_coverage": "Charge coverage",
    "gross_charges": "Gross observed charges",
    "cost_per_shipment": "Gross charges per shipment",
    "median_cost": "Median shipment charge",
    "min_cost": "Lowest shipment charge",
    "max_cost": "Highest shipment charge",
    "cost_sd": "Spread of shipment charges (population SD)",
    "base_charges": "Base freight charges",
    "fuel_charges": "Fuel surcharges",
    "accessorial_charges": "Accessorial charges",
    "other_charges": "Other surcharges",
    "fuel_exposure": "Fuel surcharge share of gross (same rows)",
    "accessorial_exposure": "Accessorial share of gross (same rows)",
    "accessorial_incidence": "Shipments with an accessorial charge",
    "cost_per_mile": "Gross charges per mile",
    "cost_per_pound": "Gross charges per pound",
    "cost_per_pallet": "Gross charges per pallet",
    "cost_per_cubic_foot": "Gross charges per cubic foot",
    "completion_rate": "Completion rate",
    "completion_coverage": "Status coverage",
    "completed_count": "Delivered shipments",
    "status_conflict_count": "Status conflicts",
    "timeliness_count": "Shipments with a planned and actual delivery pair",
    "on_time_rate": "On-time rate",
    "late_rate": "Late rate",
    "mean_delay": "Mean delay",
    "median_delay": "Median delay",
    "contract_candidates": "Contract-rate candidates",
    "contract_difference": "Contract-rate difference",
    "carrier_active_count": "Carrier labels",
    "carrier_top_share": "Largest carrier's shipment share",
    "carrier_hhi": "Carrier concentration (shipment-based HHI)",
    "lane_active_count": "Directed lanes",
    "lane_top_share": "Largest lane's shipment share",
    "lane_hhi": "Lane concentration (shipment-based HHI)",
}
NEGATIVE = [
    ("reported", "Reported freight cost"),
    ("base", "Base freight cost"),
    ("fuel", "Fuel surcharge"),
    ("accessorial", "Accessorial cost"),
    ("other", "Other surcharge"),
]


def q(value, places):
    return D(value).quantize(D(1).scaleb(-places), ROUND_HALF_EVEN)


def num(value):
    return f"{int(value):,}"


def money(value, places=2, signed=False):
    v = q(value, places)
    sign = "−" if v < 0 else ("+" if signed and v > 0 else "")
    return f"{sign}{SYMBOL.get(CUR, CUR + ' ')}{abs(v):,.{places}f}"


def pct(value, places=1, signed=False):
    v = q(D(value) * 100, places)
    sign = "−" if v < 0 else ("+" if signed and v > 0 else "")
    return f"{sign}{abs(v):.{places}f}%"


def percent_value(value, places=1, signed=False):
    """monthly-1 `percent` is already a percentage (100 * delta / before)."""
    v = q(D(value), places)
    sign = "−" if v < 0 else ("+" if signed and v > 0 else "")
    return f"{sign}{abs(v):.{places}f}%"


def points(value):
    v = q(D(value) * 100, 1)
    return f"{'−' if v < 0 else '+' if v > 0 else ''}{abs(v):.1f} pts"


def fmt(m, places=None):
    """Present one metric result. None is never shown as zero."""
    v = m["value"]
    if v is None:
        return '<span class="bz-unavailable">Not available</span>'
    unit = m["unit"]
    if unit == "currency":
        return money(v, 2 if places is None else places)
    if unit.startswith("currency/"):
        per = {"mile": "mi", "pound": "lb", "pallet": "pallet", "cubic_foot": "ft³"}[
            unit.split("/")[1]
        ]
        return f"{money(v, 3 if per == 'lb' else 2)} per {per}"
    if unit == "fraction":
        return pct(v)
    if unit.startswith("index"):
        return f"{q(v, 3)}"
    return num(v)


def reason(m):
    return escape(m["limitations"][-1]) if m["value"] is None else ""


def coverage(m):
    if m["status"] == "available":
        return f"All {num(m['accepted'])}"
    return f"{num(m['eligible'])} of {num(m['accepted'])}"


def mid(key):
    return f'<span class="bz-cap-id">{escape(key)}</span>'


def row(key, m=None, note=""):
    m = m or M[key]
    detail = reason(m) or escape(note)
    return (
        f'<tr><th scope="row">{escape(LABELS.get(key, key))}{mid(key)}</th><td class="text-end text-nowrap">{fmt(m)}</td>'
        f'<td class="text-nowrap">{coverage(m)}</td><td class="small bz-text-muted bz-note-cell">{detail}</td></tr>'
    )


def metric_table(keys, caption, notes=None):
    notes = notes or {}
    body = "".join(row(k, note=notes.get(k, "")) for k in keys)
    return f"""<div class="table-responsive"><table class="table bz-table bz-data-table bz-metric-table align-middle mb-0">
            <caption class="visually-hidden">{caption}</caption>
            <thead><tr><th scope="col">Measure</th><th scope="col" class="text-end">Value</th><th scope="col">Shipments counted</th><th scope="col">Note</th></tr></thead>
            <tbody>{body}</tbody></table></div>"""


def kpi(key, sub=""):
    m = M[key]
    cov = "" if m["status"] == "available" or m["value"] is None else f"{coverage(m)} shipments"
    sub = sub or cov or reason(m)
    return f"""<div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100">
              <div class="bz-kpi-label">{LABELS[key]}</div>
              <div class="bz-kpi-value">{fmt(m)}</div>
              <div class="small bz-text-muted">{sub}</div>{mid(key)}
            </div></div>"""


def place(end):
    country, region, postal, city = end
    return ", ".join(escape(p) for p in (city, region, postal, country) if p)


def lane(key):
    return f'{place(key[0])} <span aria-hidden="true">→</span><span class="visually-hidden"> to </span> {place(key[1])}'


def lane_name(key):
    return f"{key[0][3]} to {key[1][3]}"


def month(key):
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    y, m = key.split("-")
    return f"{names[int(m) - 1]} {y}"


def day(iso):
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    y, m, d = iso.split("-")
    return f"{names[int(m) - 1]} {int(d)}, {y}"


def truncation(dim, noun):
    c = E["group_coverage"][dim]
    shown = (
        f"All {num(c['groups'])} {noun} shown"
        if c["shown"] == c["groups"]
        else f"First {num(c['shown'])} of {num(c['groups'])} {noun} shown, in key order"
    )
    return f"{shown} · {num(c['identified'])} of {num(M['shipment_count']['value'])} shipments identified"


# ---------- visuals ----------
# Charts restate figures that the tables beside them already show. The only arithmetic here is
# geometry: a bar's length is its value divided by the largest value on the same scale. Bars grow
# from zero, are never stacked or summed, and a value that is not available draws no bar.
def plain(m, places=None):
    """Text form of a figure for labels and tooltips; None never becomes a number."""
    return "Not available" if m["value"] is None else fmt(m, places)


def ratio(value, top):
    return f"{(D(value) / top).quantize(D('0.0001'), ROUND_HALF_EVEN)}" if top else "0"


def viz_head(title, sub, legend=""):
    return (
        f'<div class="bz-viz-head"><div><p class="bz-viz-title">{title}</p><p class="bz-viz-sub">{sub}</p></div>{legend}</div>'
    )


def legend(*keys):
    items = "".join(f'<li class="bz-viz-key{cls}" style="--bz-viz-c: var({var})">{label}</li>' for label, var, cls in keys)
    return f'<ul class="bz-viz-legend" aria-label="Legend">{items}</ul>'


SERIES = (("Share of shipments", "--bz-chart-1", ""), ("Share of gross charges", "--bz-chart-2", ""))


def paired_bars(rows, title, sub, note):
    """rows: (label html, plain label, shipment_share metric, gross_share metric). One shared 0–top scale."""
    top = max((D(m["value"]) for _, _, a, b in rows for m in (a, b) if m["value"] is not None), default=D(0))
    out = []
    for label, name, ship, gross in rows:
        bars = []
        for (series, var, _), m in zip(SERIES, (ship, gross)):
            if m["value"] is None:
                bars.append(f'<div class="bz-bar"><span class="bz-viz-na">{series}: not available</span></div>')
                continue
            tip = escape(f"{name} · {series.lower()}: {plain(m)}", quote=True)
            bars.append(
                f'<div class="bz-bar" data-bz-tip="{tip}"><span class="bz-bar-fill" style="--v: {ratio(m["value"], top)}; --bz-viz-c: var({var})"></span>'
                f'<span class="bz-bar-value">{plain(m)}</span></div>'
            )
        out.append(f'<li class="bz-bars-row"><span class="bz-bars-label">{label}</span><div class="bz-bars-track">{"".join(bars)}</div></li>')
    return f"""<figure class="bz-viz" aria-hidden="true">
          {viz_head(title, sub, legend(*SERIES))}
          <ul class="bz-bars">{"".join(out)}</ul>
          <p class="bz-viz-note">{note}</p>
        </figure>"""


def month_columns():
    series = E["series"]["month"]
    top = max((D(s["metrics"]["gross_charges"]["value"]) for s in series if s["metrics"]["gross_charges"]["value"] is not None), default=D(0))
    cols, labels = [], []
    for s in series:
        m = s["metrics"]["gross_charges"]
        if m["value"] is None:
            cols.append('<div class="bz-col"><span class="bz-viz-na">Not available</span></div>')
        else:
            tip = escape(f"{month(s['key'])} · gross observed charges: {plain(m)} · {plain(s['metrics']['shipment_count'])} shipments", quote=True)
            cols.append(
                f'<div class="bz-col" data-bz-tip="{tip}"><span class="bz-col-value">{plain(m, 0)}</span>'
                f'<span class="bz-col-bar" style="--v: {ratio(m["value"], top)}; --bz-viz-c: var(--bz-chart-2)"></span></div>'
            )
        labels.append(f"<span>{month(s['key'])}</span>")
    return f"""<figure class="bz-viz bz-viz-narrow" aria-hidden="true">
          {viz_head("Gross observed charges by shipment month", "Columns start at zero. The table below gives every figure.")}
          <div class="bz-cols">{"".join(cols)}</div>
          <div class="bz-col-labels">{"".join(labels)}</div>
        </figure>"""


def quartile_strips():
    strips = []
    for unit, title in DIST:
        rate = M[f"cost_per_{unit}"]
        p25, med, p75, mean = (M[f"shipment_{unit}_{s}"] for s in ("p25", "median", "p75", "mean"))
        if rate["value"] is None or any(m["value"] is None for m in (p25, med, p75, mean)):
            continue
        top = max(D(m["value"]) for m in (rate, p75, mean))
        top_m = max((rate, p75, mean), key=lambda m: D(m["value"]))
        tip = escape(f"Middle half of shipments: {plain(p25)} to {plain(p75)} · median {plain(med)} · mean {plain(mean)} · rate {plain(rate)}", quote=True)
        strips.append(f"""<div class="bz-qstrip">
            <div class="bz-qstrip-head"><span class="bz-qstrip-name">{LABELS["cost_per_" + unit]}</span><span class="bz-qstrip-range">Middle half of shipments: {plain(p25)} – {plain(p75)}</span></div>
            <div class="bz-qstrip-track" data-bz-tip="{tip}">
              <span class="bz-qstrip-band" style="--a: {ratio(p25["value"], top)}; --b: {ratio(p75["value"], top)}"></span>
              <span class="bz-qstrip-median" style="--x: {ratio(med["value"], top)}"></span>
              <span class="bz-qstrip-mean" style="--x: {ratio(mean["value"], top)}"></span>
              <span class="bz-qstrip-rate" style="--x: {ratio(rate["value"], top)}"></span>
            </div>
            <div class="bz-qstrip-axis"><span>0</span><span>{plain(top_m)}</span></div>
          </div>""")
    if not strips:
        return ""
    keys = legend(
        ("Middle half (25th–75th pct.)", "--bz-chart-1", " bz-viz-key-band"),
        ("Median", "--bz-navy-900", " bz-viz-key-tick"),
        ("Mean", "--bz-chart-2", " bz-viz-key-dot"),
        ("Rate (weighted)", "--bz-chart-1", " bz-viz-key-diamond"),
    )
    return f"""<figure class="bz-viz" aria-hidden="true">
          {viz_head("Where shipments sit", "Each strip has its own scale, from zero to its largest figure.", keys)}
          <div class="bz-qstrips">{"".join(strips)}</div>
        </figure>"""


# ---------- sections ----------
period =f"{day(OPT['period_start'])} – {day(OPT['period_end'])}"
CHARGE = {
    "inclusive": "Reported cost includes all charges",
    "excludes": "Reported cost excludes some charges",
    "components": "Components only, no total",
    "unknown": "Charge basis not confirmed",
}[OPT["charge_basis"]]
CLOCK = {
    "none": "None declared",
    "calendar_date": "Calendar dates",
    "timestamp": "Timestamps",
    "duration": "Durations in hours",
}[OPT["delivery_clock"]]

scope = f"""<dl class="row small mb-0 bz-run-scope">
            <dt class="col-sm-4">Currency</dt><dd class="col-sm-8">{CUR}. One currency per dataset; nothing is converted.</dd>
            <dt class="col-sm-4">Reporting period</dt><dd class="col-sm-8">{period}, by shipment date</dd>
            <dt class="col-sm-4">Records</dt><dd class="col-sm-8">{num(M["raw_count"]["value"])} source rows · {num(M["shipment_count"]["value"])} accepted · {num(M["excluded_count"]["value"])} excluded at validation</dd>
            <dt class="col-sm-4">Charge basis</dt><dd class="col-sm-8">{CHARGE}</dd>
            <dt class="col-sm-4">Distance basis</dt><dd class="col-sm-8">{OPT["distance_basis"].capitalize()} miles</dd>
            <dt class="col-sm-4">Delivery clock</dt><dd class="col-sm-8">{CLOCK}</dd>
            <dt class="col-sm-4">Charge components</dt><dd class="col-sm-8">{"Confirmed distinct" if OPT["components_disjoint"] else "Not confirmed distinct"}</dd>
            <dt class="col-sm-4">Definitions</dt><dd class="col-sm-8">Metrics <code>{CTX["definitions"]}</code> · evidence <code>{CTX["evidence_schema"]}</code> · engine <code>{CTX["engine"]}</code></dd>
          </dl>"""

limitations = "".join(f"<li>{escape(t)}</li>" for t in E["limitations"])

neg_rows = []
for key, label in NEGATIVE:
    c, v = M[f"negative_{key}_count"], M[f"negative_{key}_value"]
    if c["value"] is None:
        cells = '<td class="text-end"><span class="bz-unavailable">Not available</span></td><td class="text-end"><span class="bz-unavailable">Not available</span></td>'
        note = "Field not mapped"
    else:
        cells = f'<td class="text-end">{num(c["value"])}</td><td class="text-end text-nowrap">{fmt(v)}</td>'
        note = f"Checked on {num(c['eligible'])} shipments"
    neg_rows.append(
        f'<tr><th scope="row">{label}<span class="bz-cap-id">negative_{key}_count · negative_{key}_value</span></th>{cells}<td class="small bz-text-muted bz-note-cell">{note}</td></tr>'
    )

charges = f"""<div class="row g-3">
          {kpi("gross_charges")}
          {kpi("cost_per_shipment")}
          {kpi("median_cost")}
          {kpi("financial_coverage", f"{num(M['financial_count']['value'])} of {num(M['shipment_count']['value'])} shipments")}
        </div>
        <p class="small bz-text-muted mt-3">Gross observed charges add up every confirmed all-in charge of zero or more. They are not net spend: adjustments are listed separately below and are never subtracted.</p>
        {metric_table(["min_cost", "max_cost", "cost_sd"], "Shipment charge range")}

        <h3 class="h6 mt-4">Negative adjustments</h3>
        <p class="small bz-text-muted">Reported negative amounts stay separate from gross charges. A shipment can appear in more than one row, so these rows are not added together.</p>
        <div class="table-responsive"><table class="table bz-table bz-data-table bz-metric-table align-middle mb-0">
          <caption class="visually-hidden">Negative adjustments by field</caption>
          <thead><tr><th scope="col">Field</th><th scope="col" class="text-end">Negative amounts</th><th scope="col" class="text-end">Signed total</th><th scope="col">Note</th></tr></thead>
          <tbody>{"".join(neg_rows)}</tbody></table></div>

        <h3 class="h6 mt-4">Charge components</h3>
        <p class="small bz-text-muted">Components are reported on their own and never added together to make a total. A share compares a component with gross charges on the same shipments only.</p>
        {metric_table(["base_charges", "fuel_charges", "fuel_exposure", "accessorial_charges", "accessorial_exposure", "accessorial_incidence", "other_charges"], "Charge components")}"""

DIST = [("mile", "Distance"), ("pound", "Weight"), ("pallet", "Pallets"), ("cubic_foot", "Volume")]
dist_rows = []
for unit, _title in DIST:
    rate = M[f"cost_per_{unit}"]
    stats = [M[f"shipment_{unit}_{s}"] for s in ("p25", "median", "p75", "mean")]
    if rate["value"] is None:
        dist_rows.append(
            f'<tr><th scope="row">{LABELS["cost_per_" + unit]}{mid("cost_per_" + unit)}</th><td colspan="5"><span class="bz-unavailable">Not available</span> <span class="small bz-text-muted">{reason(rate)}</span></td></tr>'
        )
        continue
    cells = "".join(f'<td class="text-end text-nowrap">{fmt(s)}</td>' for s in stats)
    dist_rows.append(
        f'<tr><th scope="row">{LABELS["cost_per_" + unit]}{mid("cost_per_" + unit)}</th><td class="text-end text-nowrap fw-semibold">{fmt(rate)}<span class="d-block small fw-normal bz-text-muted">{coverage(rate)} shipments</span></td>{cells}</tr>'
    )
efficiency = f"""<p class="small bz-text-muted">The rate divides total gross charges by total miles or pounds on the same shipments, so large shipments weigh more. The distribution gives each shipment one vote. Distance uses {OPT["distance_basis"]} miles.</p>
        {quartile_strips()}
        <div class="table-responsive"><table class="table bz-table bz-data-table bz-metric-table align-middle mb-0">
          <caption class="visually-hidden">Gross charges per unit</caption>
          <thead><tr><th scope="col" rowspan="2">Measure</th><th scope="col" rowspan="2" class="text-end">Rate</th><th scope="colgroup" colspan="4" class="text-center">Per-shipment distribution</th></tr>
          <tr><th scope="col" class="text-end">25th pct.</th><th scope="col" class="text-end">Median</th><th scope="col" class="text-end">75th pct.</th><th scope="col" class="text-end">Mean</th></tr></thead>
          <tbody>{"".join(dist_rows)}</tbody></table></div>"""

# ---------- months ----------
mrows = "".join(
    f'<tr><th scope="row">{month(s["key"])}</th><td class="text-end">{fmt(s["metrics"]["shipment_count"])}</td>'
    f'<td class="text-end text-nowrap">{fmt(s["metrics"]["gross_charges"])}</td>'
    f'<td class="text-end">{fmt(s["metrics"]["financial_coverage"])}</td>'
    f'<td class="text-end text-nowrap">{fmt(s["metrics"]["cost_per_shipment"])}</td>'
    f'<td class="text-end">{fmt(s["metrics"]["completion_rate"])}</td></tr>'
    for s in E["series"]["month"]
)
CHANGE_KEYS = [
    ("shipment_count", "Accepted shipments"),
    ("gross_charges", "Gross observed charges"),
    ("cost_per_shipment", "Gross charges per shipment"),
    ("cost_per_mile", "Gross charges per mile"),
    ("completion_rate", "Completion rate"),
    ("on_time_rate", "On-time rate"),
]
comps = []
for c in E["comparisons"]:
    head = f'<h3 class="h6 mb-2">{month(c["from"])} <span aria-hidden="true">→</span><span class="visually-hidden"> to </span> {month(c["to"])}</h3>'
    lims = "".join(f"<li>{escape(t)}</li>" for t in c["limitations"])
    if c["status"] != "available":
        comps.append(
            f'<div class="bz-card p-3 mb-3">{head}<p class="small mb-1"><span class="bz-unavailable">Not available</span> {escape(c["reason"])}</p><ul class="small bz-text-muted mb-0">{lims}</ul></div>'
        )
        continue
    trs = []
    for key, label in CHANGE_KEYS:
        ch = c["changes"][key]
        unit = ch["unit"]

        def show(v, unit=unit):
            return fmt({"value": v, "unit": unit})

        if ch["absolute"] is None:
            delta = f'<span class="bz-unavailable">Not available</span> <span class="small bz-text-muted">{escape(ch["reason"])}</span>'
            trs.append(
                f'<tr><th scope="row">{label}</th><td class="text-end">{show(ch["before"])}</td><td class="text-end">{show(ch["after"])}</td><td colspan="2">{delta}</td></tr>'
            )
            continue
        if unit == "fraction":
            absolute, relative = points(ch["absolute"]), '<span class="bz-text-muted">—</span>'
        else:
            absolute = (
                money(ch["absolute"], 2, signed=True)
                if unit.startswith("currency")
                else f"{'+' if int(ch['absolute']) > 0 else '−' if int(ch['absolute']) < 0 else ''}{abs(int(ch['absolute'])):,}"
            )
            if unit.startswith("currency/"):
                absolute = money(ch["absolute"], 3 if "pound" in unit else 2, signed=True)
            relative = (
                percent_value(ch["percent"], 1, signed=True)
                if ch["percent"] is not None
                else f'<span class="small bz-text-muted">{escape(ch["reason"] or "")}</span>'
            )
        trs.append(
            f'<tr><th scope="row">{label}</th><td class="text-end text-nowrap">{show(ch["before"])}</td><td class="text-end text-nowrap">{show(ch["after"])}</td><td class="text-end text-nowrap">{absolute}</td><td class="text-end text-nowrap">{relative}</td></tr>'
        )
    if "bridge" in c:
        bridge = (
            f'<p class="small mb-0">Of the change in gross charges, {money(c["bridge"]["volume"], 2, signed=True)} follows the change in shipment count at the earlier month\'s charge per shipment; '
            f"the remaining {money(c['bridge']['unit_and_mix'], 2, signed=True)} combines price, size and mix. This split describes the change; it does not explain its cause.</p>"
        )
    else:
        bridge = '<p class="small bz-text-muted mb-0">The split between shipment volume and price or mix is shown only when every shipment in both months has eligible charges.</p>'
    comps.append(f"""<div class="bz-card p-3 mb-3">{head}
          <div class="table-responsive"><table class="table bz-table bz-data-table align-middle small mb-2">
            <caption class="visually-hidden">Changes from {month(c["from"])} to {month(c["to"])}</caption>
            <thead><tr><th scope="col">Measure</th><th scope="col" class="text-end">{month(c["from"])}</th><th scope="col" class="text-end">{month(c["to"])}</th><th scope="col" class="text-end">Change</th><th scope="col" class="text-end">Change %</th></tr></thead>
            <tbody>{"".join(trs)}</tbody></table></div>
          {bridge}
          <ul class="small bz-text-muted mb-0 mt-2">{lims}</ul></div>""")
months = f"""{month_columns()}
        <div class="table-responsive"><table class="table bz-table bz-data-table align-middle">
          <caption class="small bz-text-muted">{truncation("month", "months")}. A month with no shipments is missing, not zero.</caption>
          <thead><tr><th scope="col">Shipment month</th><th scope="col" class="text-end">Accepted shipments</th><th scope="col" class="text-end">Gross observed charges</th><th scope="col" class="text-end">Charge coverage</th><th scope="col" class="text-end">Gross charges per shipment</th><th scope="col" class="text-end">Completion rate</th></tr></thead>
          <tbody>{mrows}</tbody></table></div>
        <h3 class="h6 mt-4 mb-2">Month-to-month changes</h3>
        <p class="small bz-text-muted">Only adjacent months within this version are compared. Changes describe what was observed; they are not savings or losses.</p>
        {"".join(comps)}"""

# ---------- carriers and lanes ----------
crow = []
for g in E["groups"]["carrier"]:
    m = g["metrics"]
    crow.append(
        f'<tr><th scope="row">{escape(g["key"])}</th><td class="text-end">{fmt(m["shipment_count"])}</td><td class="text-end">{fmt(m["shipment_share"])}</td>'
        f'<td class="text-end text-nowrap">{fmt(m["gross_charges"])}</td><td class="text-end">{fmt(m["gross_share"])}</td>'
        f'<td class="text-end">{fmt(m["financial_coverage"])}</td><td class="text-end text-nowrap">{fmt(m["cost_per_shipment"])}</td><td class="text-end">{fmt(m["completion_rate"])}</td></tr>'
    )
crow.append(
    f'<tr class="bz-row-unattributed"><th scope="row">No carrier label{mid("carrier_unidentified_count · carrier_unidentified_gross")}</th><td class="text-end">{fmt(M["carrier_unidentified_count"])}</td><td></td>'
    f'<td class="text-end text-nowrap">{fmt(M["carrier_unidentified_gross"])}</td><td colspan="4"></td></tr>'
)


def concentration(prefix, noun):
    return f"""<div class="row g-3 mt-1">
          {kpi(prefix + "_active_count", f"{coverage(M[prefix + '_active_count'])} shipments with a {noun}")}
          {kpi(prefix + "_top_share", "Share of identified shipments")}
          {kpi(prefix + "_hhi", "Shipment counts, not spend. 1 means one " + noun + " carries every shipment.")}
        </div>"""


carriers = f"""<p class="small bz-text-muted">Carrier names are the labels in your file. The same label is not proof of the same legal entity, and different service terms may sit behind one label. Rows are not added up: network figures appear above.</p>
        {paired_bars([(escape(g["key"]), g["key"], g["metrics"]["shipment_share"], g["metrics"]["gross_share"]) for g in E["groups"]["carrier"]], "Shipment share and charge share by carrier label", "Two bars per carrier on one scale. Shares are of all shipments and all gross charges.", f"Shipments with no carrier label ({fmt(M['carrier_unidentified_count'])}) are not drawn. The table gives every figure.")}
        <div class="table-responsive"><table class="table bz-table bz-data-table align-middle">
          <caption class="small bz-text-muted">{truncation("carrier", "carrier labels")}</caption>
          <thead><tr><th scope="col">Carrier label</th><th scope="col" class="text-end">Shipments</th><th scope="col" class="text-end">Share of all shipments</th><th scope="col" class="text-end">Gross observed charges</th><th scope="col" class="text-end">Share of all gross charges</th><th scope="col" class="text-end">Charge coverage</th><th scope="col" class="text-end">Gross charges per shipment</th><th scope="col" class="text-end">Completion rate</th></tr></thead>
          <tbody>{"".join(crow)}</tbody></table></div>
        <h3 class="h6 mt-2">Carrier concentration</h3>
        {concentration("carrier", "carrier label")}"""

lrow = []
for g in E["groups"]["lane"]:
    m = g["metrics"]
    lrow.append(
        f'<tr><th scope="row" class="bz-lane-cell">{lane(g["key"])}</th><td class="text-end">{fmt(m["shipment_count"])}</td><td class="text-end">{fmt(m["shipment_share"])}</td>'
        f'<td class="text-end text-nowrap">{fmt(m["gross_charges"])}</td><td class="text-end">{fmt(m["gross_share"])}</td>'
        f'<td class="text-end text-nowrap">{fmt(m["cost_per_mile"])}</td><td class="text-end">{fmt(m["carrier_active_count"])}</td><td class="text-end">{fmt(m["carrier_hhi"])}</td></tr>'
    )
lrow.append(
    f'<tr class="bz-row-unattributed"><th scope="row">Lane not identified{mid("lane_unidentified_count · lane_unidentified_gross")}</th><td class="text-end">{fmt(M["lane_unidentified_count"])}</td><td></td>'
    f'<td class="text-end text-nowrap">{fmt(M["lane_unidentified_gross"])}</td><td colspan="4"></td></tr>'
)
lanes = f"""<p class="small bz-text-muted">A lane runs from origin to destination, and each end needs a city, a country and a region or postal code. Shipments missing any of these are counted under "Lane not identified".</p>
        {paired_bars([(lane(g["key"]), lane_name(g["key"]), g["metrics"]["shipment_share"], g["metrics"]["gross_share"]) for g in E["groups"]["lane"]], "Shipment share and charge share by lane", "Two bars per lane on one scale. A longer gold bar means the lane takes more of the charges than of the shipments.", f"Shipments without an identified lane ({fmt(M['lane_unidentified_count'])}) are not drawn. The table gives every figure.")}
        <div class="table-responsive"><table class="table bz-table bz-data-table align-middle">
          <caption class="small bz-text-muted">{truncation("lane", "lanes")}</caption>
          <thead><tr><th scope="col">Lane</th><th scope="col" class="text-end">Shipments</th><th scope="col" class="text-end">Share of all shipments</th><th scope="col" class="text-end">Gross observed charges</th><th scope="col" class="text-end">Share of all gross charges</th><th scope="col" class="text-end">Gross charges per mile</th><th scope="col" class="text-end">Carrier labels</th><th scope="col" class="text-end">Carrier HHI (shipments)</th></tr></thead>
          <tbody>{"".join(lrow)}</tbody></table></div>
        <h3 class="h6 mt-2">Lane concentration</h3>
        {concentration("lane", "lane")}"""

# ---------- delivery ----------
tc = M["timeliness_count"]
delivery = f"""<div class="row g-3">
          {kpi("completion_rate", f"{num(M['completed_count']['value'])} delivered of {num(M['completion_rate']['eligible'])} with a recognized status")}
          {kpi("completion_coverage", f"{num(M['completion_coverage']['eligible'])} of {num(M['shipment_count']['value'])} shipments")}
          {kpi("status_conflict_count", "Not-delivered statuses with an actual delivery recorded")}
          {kpi("on_time_rate", f"{num(tc['value'])} of {num(tc['accepted'])} shipments have a planned and actual delivery pair")}
        </div>
        <div class="bz-callout mt-3">
          <p class="small mb-1"><strong>Completion is not on-time delivery.</strong> Completion counts delivered shipments among recognized statuses, including pending and cancelled ones. It does not measure carrier failure.</p>
          <p class="small mb-0">On-time delivery needs a planned and an actual delivery for the same shipment under one delivery clock. No delivery clock was confirmed for this version, so it is not available. The 0 above is a measured count, not a missing value.</p>
        </div>
        <div class="mt-3">{metric_table(["timeliness_count", "on_time_rate", "late_rate", "mean_delay", "median_delay"], "Timeliness measures")}</div>"""

# ---------- screening ----------
sc = E["screening"]
METHOD = {
    "iqr": ("IQR", "Outside the quartiles by more than 1.5 × the interquartile range"),
    "mad": ("MAD", "More than 3.5 robust deviations from the cohort median"),
}
OUTCOME = {
    "screened": "Screened",
    "small_sample": "Too few shipments in cohort",
    "zero_spread": "No variation in cohort",
}


def cohort_text(c):
    bits = [lane(c["lane"]), escape(c["mode"].replace("_", " "))]
    if c.get("load_type"):
        bits.append(escape(c["load_type"].replace("_", " ")))
    if c.get("weight_lb"):
        bits.append(f"{num(D(c['weight_lb']))} lb")
    if c.get("distance_mi"):
        bits.append(f"{num(D(c['distance_mi']))} mi")
    return " · ".join(bits)


def screening_summary(s, label):
    cov = s["coverage"]
    outcome = "".join(
        f'<tr><th scope="row">{METHOD[k.split("_")[0]][0]}</th><td>{OUTCOME["_".join(k.split("_")[1:])]}</td><td class="text-end">{num(v)}</td></tr>'
        for k, v in sorted(cov.items())
    )
    outcome_table = (
        (
            f'<table class="table bz-table bz-data-table bz-narrow-table small mb-0"><caption class="visually-hidden">Screening coverage by method</caption>'
            f'<thead><tr><th scope="col">Method</th><th scope="col">Outcome</th><th scope="col" class="text-end">Shipments</th></tr></thead><tbody>{outcome}</tbody></table>'
        )
        if cov
        else ""
    )
    return f"""<dl class="row small mb-2">
            <dt class="col-sm-5">Shipments in a peer cohort</dt><dd class="col-sm-7">{num(s["peer_rows"])}</dd>
            <dt class="col-sm-5">Shipments outside any cohort</dt><dd class="col-sm-7">{num(s["excluded_from_peers"])}</dd>
            <dt class="col-sm-5">Method flags</dt><dd class="col-sm-7">{num(s["flag_count"])} <span class="bz-text-muted">(a shipment can be flagged by both methods)</span></dd>
            <dt class="col-sm-5">Matched carrier cohorts</dt><dd class="col-sm-7">{num(s["matched_count"])}</dd>
          </dl>{outcome_table}"""


fr = []
for f in S["screening"]["findings"]:
    name, rule = METHOD[f["method"]]
    side = "upper" if D(f["observed"]) > D(f["reference"]["median"]) else "lower"
    fr.append(
        f'<tr><td><span class="bz-chip bz-chip-info">For investigation</span></td><td>{name}</td>'
        f'<td class="text-end">{num(f["source_row"])}</td><td class="text-end text-nowrap">{money(f["observed"])}</td><td class="text-end text-nowrap">{money(f["reference"]["median"])}</td>'
        f'<td class="text-end text-nowrap">{money(f["threshold"])} <span class="small bz-text-muted">{side}</span></td><td class="text-end text-nowrap">{money(f["deviation"], 2, signed=True)}</td><td class="text-end">{num(f["sample"])}</td></tr>'
    )
f0 = S["screening"]["findings"][0]
mc = S["screening"]["matched_carriers"][0]
means = "".join(
    f'<tr><th scope="row">{escape(k)}</th><td class="text-end">{num(mc["counts"][k])}</td><td class="text-end text-nowrap">{money(v)}</td></tr>'
    for k, v in mc["means"].items()
)
screening = f"""<p class="small bz-text-muted">Screening compares each shipment's gross charge with exactly matching shipments: the same lane, mode, load type, commodity, weight, distance, volume, pallets, rate type and rate basis. A flag is an observation to investigate. It is not a confirmed overcharge: skew, missing attributes and service terms can explain it.</p>
        {screening_summary(sc, "Q3")}
        <p class="small mt-2 mb-0"><span class="bz-unavailable">No findings</span> This version has no load type, so no shipment could join a matched cohort.</p>

        <div class="bz-card bz-layout-example p-3 p-md-4 mt-4">
          <p class="bz-section-label mb-1">Layout example · separate synthetic run</p>
          <p class="small bz-text-muted">Q3 version 2 has no peer cohorts, so this example comes from a separate synthetic run of {num(S["context"]["accepted"])} dedicated truckload shipments, to show how findings appear.</p>
          {screening_summary(S["screening"], "example")}
          <h3 class="h6 mt-3 mb-1">Flags in {cohort_text(f0["cohort"])}</h3>
          <div class="table-responsive"><table class="table bz-table bz-data-table align-middle small mb-2">
            <caption class="visually-hidden">Screening flags for investigation</caption>
            <thead><tr><th scope="col">Status</th><th scope="col">Method</th><th scope="col" class="text-end">Source row</th><th scope="col" class="text-end">Observed charge</th><th scope="col" class="text-end">Cohort median</th><th scope="col" class="text-end">Threshold crossed</th><th scope="col" class="text-end">Difference from median</th><th scope="col" class="text-end">Cohort size</th></tr></thead>
            <tbody>{"".join(fr)}</tbody></table></div>
          <dl class="small bz-method-legend mb-2">{"".join(f"<div><dt>{n}</dt><dd>{r}</dd></div>" for n, r in METHOD.values())}</dl>
          <p class="small bz-text-muted mb-3">{escape(f0["limitations"][0])}</p>
          <h3 class="h6 mb-1">Matched carriers in the same cohort</h3>
          <table class="table bz-table bz-data-table bz-narrow-table align-middle small mb-2">
            <caption class="visually-hidden">Mean gross charge by carrier label in one matched cohort</caption>
            <thead><tr><th scope="col">Carrier label</th><th scope="col" class="text-end">Shipments</th><th scope="col" class="text-end">Mean gross charge</th></tr></thead>
            <tbody>{means}</tbody></table>
          <p class="small mb-0">Highest mean minus lowest mean: <strong>{fmt(mc["gap"])}</strong>{mid("matched_cost_gap")}<span class="d-block bz-text-muted">{escape(mc["gap"]["limitations"][0])}. Contract terms and service requirements are not verified, so this gap is not a saving.</span></p>
        </div>"""

contract = metric_table(
    ["contract_candidates", "contract_difference"],
    "Contract rates",
    {"contract_candidates": "No shipment has a positive contract rate with a matching basis."},
)

# ---------- page ----------
TABS = [
    ("history", "Analyses"),
    ("start", "Start"),
    ("start-error", "Start — not confirmed"),
    ("queued", "Queued"),
    ("running", "Processing"),
    ("failed", "Failed"),
    ("complete", "Complete"),
]
switch = "\n".join(
    f'          <button type="button" class="btn btn-bz-outline btn-sm{" active" if v == "complete" else ""}" role="tab" aria-selected="{"true" if v == "complete" else "false"}" data-bz-view-tab="analysis" data-bz-view-value="{v}">{t}</button>'
    for v, t in TABS
)

HEAD = f"""<div class="bz-version-head">
          <div>
            <p class="bz-version-kicker">Q3 shipments · version {CTX["number"]}</p>
            <h2 class="h5 mb-0">Analysis run 48 STATE</h2>
          </div>
          <div class="bz-version-links small"><a href="#history" data-bz-view-tab="analysis" data-bz-view-value="history">All analyses</a></div>
        </div>"""


def head(state, chip):
    return HEAD.replace("STATE", f'<span class="bz-chip {chip} ms-1">{state}</span>')


FAILURES = [
    (
        "queue_unavailable",
        "The analysis could not be queued. Nothing was calculated. Start it again.",
    ),
    (
        "authorization_changed",
        "Your access or this dataset changed while the analysis ran, so no results were saved. Review the request and start again.",
    ),
    (
        "processing_failed",
        "The analysis could not finish. Start it again, or contact support if it keeps failing.",
    ),
]
fail_rows = "".join(
    f'<tr><th scope="row"><code>{c}</code></th><td>{t}</td></tr>' for c, t in FAILURES
)

start_body = f"""<p class="small">Analysis uses only this finalized version: {num(CTX["accepted"])} accepted shipments, with {num(CTX["excluded"])} rows excluded at validation. If this version was already analyzed with the same definitions, its saved results open instead.</p>
            <form method="post" novalidate>
              {{% csrf_token %}}
              ERRORS
              <div class="form-check mb-3">
                <input class="form-check-input INVALID" type="checkbox" name="confirm" id="PFXconfirm" required DESCRIBED>
                <label class="form-check-label" for="PFXconfirm">Analyze this finalized version or reuse its existing evidence <span class="bz-chip bz-chip-neutral">Required</span></label>
                FIELDERR
              </div>
              <button type="button" class="btn btn-bz-primary" data-bz-view-tab="analysis" data-bz-view-value="queued">Start analysis</button>
            </form>"""


def start_form(error):
    body = start_body.replace("PFX", "err_" if error else "")
    if error:
        body = (
            body.replace(
                "ERRORS",
                '<div class="bz-form-error-summary mb-3" role="alert" tabindex="-1"><h3 class="h6 mb-1">Confirm the request to continue</h3><ul class="small mb-0"><li><a href="#err_confirm">This field is required.</a></li></ul></div>',
            )
            .replace("INVALID", "is-invalid")
            .replace("DESCRIBED", 'aria-invalid="true" aria-describedby="err_confirmError"')
            .replace(
                "FIELDERR",
                '<div id="err_confirmError" class="invalid-feedback d-block">This field is required.</div>',
            )
        )
    else:
        body = (
            body.replace("ERRORS", "")
            .replace(" INVALID", "")
            .replace(" DESCRIBED", "")
            .replace("FIELDERR", "")
        )
    return body


tpl = f"""{{% extends "layouts/base.html" %}}
{{% load static %}}
{{% block title %}}Analysis — Q3 shipments — BizAnalytic{{% endblock %}}

{{% block content %}}
{{% comment %}}Generated from real evidence-1 output of apps.analytics.engine on synthetic shipments (P5B, D-037).
   Every figure is formatted from the evidence, never recalculated. P7D renders the run's evidence instead. Regenerate with docs/design/tools/p5b_report.{{% endcomment %}}
<div class="bz-app-shell">
  {{% include "components/app_sidebar.html" with active="reports" %}}

  <div class="bz-main">
    <header class="bz-topbar flex-wrap gap-2">
      <div class="d-flex align-items-center gap-3 min-w-0">
        {{% include "components/app_menu_button.html" %}}
        <nav class="bz-breadcrumb text-truncate" aria-label="Breadcrumb">
          <a href="#" class="d-none d-sm-inline">Dashboard</a><span aria-hidden="true" class="d-none d-sm-inline"> / </span>
          <a href="#history" data-bz-view-tab="analysis" data-bz-view-value="history">Analyses</a> <span aria-hidden="true">/</span>
          <span aria-current="page">Q3 shipments · version {CTX["number"]}</span>
        </nav>
      </div>
    </header>

    <main id="main-content" class="p-4 p-lg-5">
      <div class="d-flex flex-wrap align-items-start justify-content-between gap-3 mb-3">
        <div>
          <span class="bz-synthetic-tag mb-2 d-inline-flex">Synthetic example data</span>
          <h1 class="bz-h1">Freight analysis</h1>
          <p class="bz-text-muted mb-0">Rhodes Freight Co. (synthetic) · Q3 shipments, version {CTX["number"]} · {CUR} · {period}</p>
        </div>
        <div class="bz-state-switch" role="tablist" aria-label="Preview analysis state">
{switch}
        </div>
      </div>

      <!-- history: analytics:history -->
      <div data-bz-view-panel="analysis" data-bz-view-value="history" hidden>
        <section class="bz-card p-4 mb-4" aria-labelledby="readyTitle">
          <h2 class="h5" id="readyTitle">Finalized versions</h2>
          <p class="small bz-text-muted">Only ready versions can be analyzed.</p>
          <ul class="bz-dataset-list mb-0">
            <li><a href="#start" data-bz-view-tab="analysis" data-bz-view-value="start">Q3 shipments · version 2</a></li>
            <li><a href="#start" data-bz-view-tab="analysis" data-bz-view-value="start">Q2 shipments · version 1</a></li>
          </ul>
        </section>
        <section class="bz-card p-4" aria-labelledby="runsTitle">
          <h2 class="h5" id="runsTitle">Analyses</h2>
          <div class="table-responsive"><table class="table bz-table bz-data-table align-middle mb-0">
            <caption class="visually-hidden">Analysis runs, newest first</caption>
            <thead><tr><th scope="col">Run</th><th scope="col">Version</th><th scope="col">State</th><th scope="col">Requested</th></tr></thead>
            <tbody>
              <tr><th scope="row"><a href="#complete" data-bz-view-tab="analysis" data-bz-view-value="complete">Analysis run 48</a></th><td>Q3 shipments · version 2</td><td><span class="bz-chip bz-chip-success">Complete</span></td><td class="text-nowrap">Oct 3, 2026</td></tr>
              <tr><th scope="row"><a href="#failed" data-bz-view-tab="analysis" data-bz-view-value="failed">Analysis run 41</a></th><td>Q2 shipments · version 1</td><td><span class="bz-chip bz-chip-danger">Failed</span></td><td class="text-nowrap">Jul 6, 2026</td></tr>
            </tbody></table></div>
        </section>
      </div>

      <!-- start: analytics:start (GET) -->
      <div data-bz-view-panel="analysis" data-bz-view-value="start" hidden>
        <section class="bz-card p-4" style="max-width: 40rem;" aria-labelledby="startTitle">
          <h2 class="h5" id="startTitle">Analyze Q3 shipments, version {CTX["number"]}</h2>
          {start_form(False)}
        </section>
      </div>

      <!-- start: analytics:start (POST without confirmation, HTTP 400) -->
      <div data-bz-view-panel="analysis" data-bz-view-value="start-error" hidden>
        <section class="bz-card p-4" style="max-width: 40rem;" aria-labelledby="startErrTitle">
          <h2 class="h5" id="startErrTitle">Analyze Q3 shipments, version {CTX["number"]}</h2>
          {start_form(True)}
        </section>
      </div>

      <!-- detail: queued -->
      <div data-bz-view-panel="analysis" data-bz-view-value="queued" hidden>
        {head("Queued", "bz-chip-info")}
        <div class="bz-card p-4" style="max-width: 40rem;">
          <div class="d-flex align-items-center gap-3 mb-2" role="status">
            <span class="bz-spinner" aria-hidden="true"></span>
            <p class="mb-0"><span class="t-shimmer" data-text="Waiting to start">Waiting to start</span></p>
          </div>
          <p class="small bz-text-muted mb-3">The analysis runs in the background, so you can leave this page. Reload it to check the status. If it has not started after five minutes, you can <a href="#start" data-bz-view-tab="analysis" data-bz-view-value="start">start it again</a>.</p>
          <a href="#running" class="btn btn-bz-outline btn-sm" data-bz-view-tab="analysis" data-bz-view-value="running">Reload status</a>
        </div>
      </div>

      <!-- detail: running -->
      <div data-bz-view-panel="analysis" data-bz-view-value="running" hidden>
        {head("Processing", "bz-chip-info")}
        <div class="bz-card p-4" style="max-width: 40rem;">
          <div class="d-flex align-items-center gap-3 mb-2" role="status">
            <span class="bz-spinner" aria-hidden="true"></span>
            <p class="mb-0"><span class="t-shimmer" data-text="Analyzing {num(CTX["accepted"])} shipments">Analyzing {num(CTX["accepted"])} shipments</span></p>
          </div>
          <p class="small bz-text-muted mb-3">Results appear here when the analysis is complete. If it has not finished after five minutes, you can <a href="#start" data-bz-view-tab="analysis" data-bz-view-value="start">start it again</a>.</p>
          <a href="#complete" class="btn btn-bz-outline btn-sm" data-bz-view-tab="analysis" data-bz-view-value="complete">Reload status</a>
        </div>
      </div>

      <!-- detail: failed (safe codes only, never exception text) -->
      <div data-bz-view-panel="analysis" data-bz-view-value="failed" hidden>
        {head("Failed", "bz-chip-danger")}
        <div class="bz-card p-4" style="max-width: 40rem;">
          <div class="alert alert-danger" role="alert">The analysis could not finish. Start it again, or contact support if it keeps failing.</div>
          <a href="#start" class="btn btn-bz-primary" data-bz-view-tab="analysis" data-bz-view-value="start">Review and start again</a>
          <details class="bz-map-group mt-4">
            <summary><span class="fw-semibold">Message for each failure code</span></summary>
            <table class="table bz-table bz-data-table small mb-0 mt-2"><caption class="visually-hidden">Message shown for each safe failure code</caption>
              <thead><tr><th scope="col">Code</th><th scope="col">Message</th></tr></thead><tbody>{fail_rows}</tbody></table>
          </details>
        </div>
      </div>

      <!-- detail: complete -->
      <div data-bz-view-panel="analysis" data-bz-view-value="complete">
        {head("Complete", "bz-chip-success")}

        <section class="bz-report-section" aria-labelledby="scopeTitle">
          <h2 id="scopeTitle">Scope</h2>
          <div class="row g-4">
            <div class="col-lg-7">{scope}</div>
            <div class="col-lg-5">
              <h3 class="h6">Limitations</h3>
              <ul class="small mb-0 bz-limitations">{limitations}</ul>
            </div>
          </div>
        </section>

        <section class="bz-report-section" aria-labelledby="chargesTitle">
          <h2 id="chargesTitle">Charges</h2>
          {charges}
        </section>

        <section class="bz-report-section" aria-labelledby="unitTitle">
          <h2 id="unitTitle">Charges per unit</h2>
          {efficiency}
        </section>

        <section class="bz-report-section" aria-labelledby="monthTitle">
          <h2 id="monthTitle">By shipment month</h2>
          {months}
        </section>

        <section class="bz-report-section" aria-labelledby="carrierTitle">
          <h2 id="carrierTitle">Carriers</h2>
          {carriers}
        </section>

        <section class="bz-report-section" aria-labelledby="laneTitle">
          <h2 id="laneTitle">Lanes</h2>
          {lanes}
        </section>

        <section class="bz-report-section" aria-labelledby="deliveryTitle">
          <h2 id="deliveryTitle">Delivery</h2>
          {delivery}
        </section>

        <section class="bz-report-section" aria-labelledby="screenTitle">
          <h2 id="screenTitle">Peer screening</h2>
          {screening}
        </section>

        <section class="bz-report-section" aria-labelledby="contractTitle">
          <h2 id="contractTitle">Contract rates</h2>
          {contract}
        </section>

        <section class="bz-card p-4 mt-4 bz-layout-example" aria-labelledby="laterTitle">
          <h2 class="h6" id="laterTitle">Not part of this analysis yet</h2>
          <p class="small bz-text-muted mb-0">Carrier allocation scenarios (P5C) run as a separate, conditional flow and are not part of this report. Opportunities, AI-assisted interpretation and PDF export depend on later backend contracts (P5D and P6). They will be added here once those contracts are approved.</p>
        </section>

        <div class="d-flex flex-wrap gap-3 mt-4 mb-2">
          <a href="advisory.html" class="btn btn-bz-outline">Request Freight Advisory on this data</a>
        </div>
      </div>

      <p class="small bz-text-muted mt-4">All figures on this page come from the analytics engine run on synthetic shipments for design review. They are not real customer results.</p>
    </main>
  </div>
</div>
{{% endblock %}}
"""
open(OUT, "w", encoding="utf-8", newline="\n").write(tpl)
print("written", len(tpl))
