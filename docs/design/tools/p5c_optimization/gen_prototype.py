"""Generate templates/optimization/allocation_prototype.html from real optimization-1 evidence.

Every figure comes from the evidence written by run_optimization.py and is only formatted here:
decimal strings are parsed with Decimal and rounded once, half-even. Nothing is solved, summed or
re-evaluated. Basis points are shown as percentages (divided by 100 for display only). Every label,
reference and source value passes through html.escape. Form field names in the wizard are design
proposals: the backend owns scenario-1 construction and validation.

Usage: python -I docs/design/tools/p5c_optimization/gen_prototype.py <out.html> <evidence_dir>
"""

import json
import os
import sys
from decimal import ROUND_HALF_EVEN
from decimal import Decimal as D
from html import escape

OUT, SRC = sys.argv[1:3]


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return json.load(f)


SCR, OPT, INF = (load(f"evidence_{n}.json") for n in ("screening", "optimal", "infeasible"))
E_S, E_O, E_I = SCR["evidence"], OPT["evidence"], INF["evidence"]
CUR = escape(E_S["pins"]["context"]["options"]["currency"])
SYMBOL = {"USD": "$"}
GROUPS = E_S["screening"]["groups"]  # every exact group with its definition


# ---------- formatting only ----------
def q(value, places):
    return D(str(value)).quantize(D(1).scaleb(-places), ROUND_HALF_EVEN)


def num(value):
    return f"{int(value):,}"


def money(value, places=2, signed=False):
    v = q(value, places)
    sign = "−" if v < 0 else ("+" if signed and v > 0 else "")
    return f"{sign}{SYMBOL.get(CUR, CUR + ' ')}{abs(v):,.{places}f}"


def signed_int(value):
    v = int(value)
    return f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):,}"


def pct_fraction(value, places=1):
    return f"{q(D(str(value)) * 100, places)}%"


def pct_value(value, places=2, signed=False):
    v = q(value, places)
    sign = "−" if v < 0 else ("+" if signed and v > 0 else "")
    return f"{sign}{abs(v):.{places}f}%"


def bps(value, places=2):
    return f"{q(D(str(value)) / 100, places)}%"


NEW_CARRIER = '<span class="d-block small bz-text-muted fw-normal">New carrier</span>'
NA_TEXT = '<span class="bz-text-muted"><span aria-hidden="true">—</span><span class="visually-hidden">Not applicable</span></span>'
UNAVAILABLE = '<span class="bz-unavailable">Not available</span>'


def day(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]} {d}, {y}"


def place(end):
    country, region, postal, city = end
    return ", ".join(escape(p) for p in (city, region, postal) if p)


def lane(key):
    return f'{place(key[0])} <span aria-hidden="true">→</span><span class="visually-hidden"> to </span> {place(key[1])}'


def group_label(key):
    """Readable projection of an exact group: the approved P7D label fields from `definition`.

    Display only. Selection always uses the canonical group key, never this text."""
    d = GROUPS[key]["definition"]
    bits = [escape(d["mode"].replace("_", " ").capitalize())]
    if d.get("load_type"):
        bits.append(escape(d["load_type"].replace("_", " ")))
    if d.get("weight_lb"):
        bits.append(f"{num(D(d['weight_lb']))} lb")
    if d.get("distance_mi"):
        bits.append(f"{num(D(d['distance_mi']))} mi")
    for field, unit in (("volume_ft3", "ft³"), ("pallet_count", "pallets")):
        if d.get(field):
            bits.append(f"{num(D(d[field]))} {unit}")
    for field in ("commodity", "rate_type", "contract_rate_basis"):
        if d.get(field):
            bits.append(escape(str(d[field])))
    return lane(d["lane"]), " · ".join(bits)


def short(key):
    return f'<span class="bz-cap-id" title="{escape(key)}">Group {escape(key[:8])}…</span>'


def short_name(key):
    return place(GROUPS[key]["definition"]["lane"][1])


VIOLATION = {
    "demand": "Demand not fully covered",
    "capacity": "Lane capacity exceeded",
    "minimum": "Commitment not met",
    "share": "Maximum dependency exceeded",
    "total": "Network capacity exceeded",
    "target": "Service target not met",
    "eligibility": "Ineligible carrier used",
    "qualification": "Carrier below qualification",
}
FIELD = {
    "cost": "Rate per shipment",
    "capacity": "Lane capacity",
    "total": "Network capacity",
    "target": "On-time target",
    "share": "Maximum dependency",
}
OUTCOME = {
    "optimal": ("Optimal · proven by the solver", "bz-chip-success"),
    "feasible": ("Feasible · optimality not proven", "bz-chip-warning"),
    "infeasible": ("Infeasible", "bz-chip-danger"),
    "time_limit": ("Time limit · no validated plan", "bz-chip-danger"),
    "screening": ("Screening only", "bz-chip-info"),
    "insufficient_evidence": ("Insufficient evidence", "bz-chip-neutral"),
}
LEVEL = {
    1: "Historical screening (level 1)",
    2: "Conditional scenario (level 2)",
    3: "Independently supported (level 3)",
}


def by_demand(cohorts):
    """Presentation order only: largest planned demand first."""
    return sorted(cohorts.items(), key=lambda kv: (-kv[1]["demand"], kv[0]))


# Canonical offer source tokens (scenario-1) with display labels. The form posts the token unchanged.
SOURCE = {
    "quote": "Carrier quote",
    "contract": "Contract rate",
    "hypothesis": "Hypothesis (rate not yet quoted)",
}


def source_options(current):
    return "".join(
        f'<option value="{token}"{" selected" if token == current else ""}>{label}</option>'
        for token, label in SOURCE.items()
    )


def hypothesis_note(r, v):
    """A rate variation turns the changed offer into a hypothesis; read it from the case inputs."""
    if v["field"] != "cost":
        return ""
    offer = r["inputs"]["cohorts"][v["cohort"]]["offers"][v["carrier"]]
    return f" · source: {SOURCE[offer['source']]}"


def chip(outcome):
    text, cls = OUTCOME[outcome]
    return f'<span class="bz-chip {cls}">{text}</span>'


def slack(value):
    if value is None:
        return NA_TEXT
    if value < 0:
        return f'<span class="bz-chip bz-chip-danger">Breach {signed_int(value)}</span>'
    return num(value)


def variation_value(v):
    f, val = v["field"], v["value"]
    if f == "cost":
        return money(val)
    if f in ("target", "share"):
        return bps(val)
    return f"{num(val)} shipments"


# ---------- state 1: readiness ----------
sc = E_S["screening"]
# Approved P7D order (server-side in production): observed carrier gross, then eligible rows,
# then canonical key. Orders by observed exposure only; it ranks no saving or feasibility.
ordered = sorted(
    GROUPS,
    key=lambda k: (
        -sum(D(c["gross"]) for c in GROUPS[k]["carriers"].values()),
        -GROUPS[k]["rows"],
        k,
    ),
)
PAGE = 10
PAGE_SIZES = (10, 20, 30)
page1 = ordered[:PAGE]
pages = (len(ordered) + PAGE - 1) // PAGE
SELECTED = set(E_O["screening"]["selected"])
# Production reads this from the server-side draft; the prototype counts the selected groups' rows.
SELECTED_ROWS = sum(GROUPS[k]["rows"] for k in SELECTED)

ready_rows = []
for i, key in enumerate(page1):
    g = GROUPS[key]
    where, what = group_label(key)
    carriers = g["carriers"]
    multi = len(carriers) > 1
    checked = " checked" if key in SELECTED else ""
    note = (
        ""
        if multi
        else '<span class="d-block small bz-text-muted">One carrier label. Selectable only with separately supplied alternatives.</span>'
    )
    gap = (
        (
            f'<span class="d-block small">Spread between carrier means: {money(g["historical_gap"])} '
            '<span class="bz-text-muted">(descriptive, not a saving)</span></span>'
        )
        if g["historical_gap"] is not None
        else ""
    )
    ready_rows.append(
        f'<tbody class="bz-group">'
        f'<tr><th scope="rowgroup" colspan="2">'
        f'<div class="form-check mb-0"><input class="form-check-input" type="checkbox" name="cohort" value="{escape(key)}" id="rd_g{i}"{checked}>'
        f'<label class="form-check-label" for="rd_g{i}"><span class="fw-semibold">{where}</span>'
        f'<span class="d-block small bz-text-muted fw-normal">{what}</span></label></div>{note}{short(key)}</th>'
        f'<td class="text-end">{num(g["rows"])}</td><td colspan="2">{gap}</td></tr>'
        + "".join(
            f'<tr class="bz-alt-row"><td></td><th scope="row" class="fw-normal">{escape(c)}</th>'
            f'<td class="text-end">{num(s["rows"])}</td><td class="text-end text-nowrap">{money(s["mean"])}</td>'
            f'<td class="text-end text-nowrap">{money(s["gross"])}</td></tr>'
            for c, s in sorted(carriers.items())
        )
        + "</tbody>"
    )

hist_period = f"{day(E_S['pins']['context']['options']['period_start'])} – {day(E_S['pins']['context']['options']['period_end'])}"
limits_s = "".join(f"<li>{escape(t)}</li>" for t in E_S["limitations"])

readiness = f"""
        <ol class="bz-stepper" aria-label="Carrier allocation steps">
          <li class="current" aria-current="step"><span class="bz-step-num" aria-hidden="true">1</span> Shipment groups</li>
          <li><span class="bz-step-num" aria-hidden="true">2</span> Configure scenario</li>
          <li><span class="bz-step-num" aria-hidden="true">3</span> Results</li>
        </ol>
        <div class="d-flex flex-wrap align-items-center gap-2 mb-3">{chip(E_S["outcome"])} <span class="bz-chip bz-chip-neutral">{LEVEL[E_S["level"]]}</span></div>
        <div class="row g-3 mb-3">
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Accepted shipments</div><div class="bz-kpi-value">{num(sc["accepted"])}</div><div class="small bz-text-muted">{hist_period}</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">In an exact shipment group</div><div class="bz-kpi-value">{num(sc["eligible"])}</div><div class="small bz-text-muted">{num(sc["excluded_rows"])} shipments could not be matched</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Groups with carrier alternatives</div><div class="bz-kpi-value">{num(sc["alternative_cohorts"])}</div><div class="small bz-text-muted">of {num(len(GROUPS))} exact groups</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Historical observed charges</div><div class="bz-kpi-value">{money(sc["historical_gross"])}</div><div class="small bz-text-muted">{num(sc["financial_rows"])} shipments, {hist_period}. History, not a modeled cost.</div></div></div>
        </div>
        <div class="bz-callout small mb-4">
          <p class="mb-1"><strong>Screening describes history. It does not recommend an allocation.</strong> Observed carrier costs say nothing about current rates or availability.</p>
          <p class="mb-0">A shipment joins a group only when lane, mode, equipment, weight, distance and the other matching characteristics are identical, with an identified carrier and an all-in charge. {num(sc["excluded_rows"])} shipments missed one of these and stay out of every group.</p>
        </div>
        <form class="bz-card p-3 p-md-4" method="post" novalidate>
          {{% csrf_token %}}
          <div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-2">
            <div><h2 class="h5 mb-1" id="rdGroupsTitle">Exact shipment groups</h2>
            <p class="small bz-text-muted mb-0">Largest observed charges first, then most shipments. The order reflects history only, not savings or feasibility. Select the groups to plan.</p></div>
            <p class="small mb-0" aria-live="polite"><strong>{num(len(SELECTED))} groups · {num(SELECTED_ROWS)} shipments selected</strong> across all pages</p>
          </div>
          <div class="table-responsive"><table class="table bz-table bz-data-table bz-alloc-table align-middle mb-2" aria-labelledby="rdGroupsTitle">
            <thead><tr><th scope="col" colspan="2">Group and carrier label</th><th scope="col" class="text-end">Shipments</th><th scope="col" class="text-end">Mean charge</th><th scope="col" class="text-end">Observed charges</th></tr></thead>
            {"".join(ready_rows)}
          </table></div>
          <nav aria-label="Shipment group pages" class="d-flex flex-wrap justify-content-between align-items-center gap-2">
            <div class="d-flex flex-wrap align-items-center gap-2">
              <label for="rdPageSize" class="small mb-0">Groups per page</label>
              <select id="rdPageSize" name="page_size" class="form-select form-select-sm w-auto">{"".join(f'<option value="{n}"{" selected" if n == PAGE else ""}>{n}</option>' for n in PAGE_SIZES)}</select>
              <p class="small bz-text-muted mb-0">Page 1 of {pages} · {num(len(GROUPS))} groups · paging never changes which shipments are analyzed</p>
            </div>
            <ul class="pagination mb-0">
              <li class="page-item disabled"><span class="page-link">Previous</span></li>
              <li class="page-item active" aria-current="page"><span class="page-link">1</span></li>
              <li class="page-item"><a class="page-link" href="#readiness">2</a></li>
              <li class="page-item"><a class="page-link" href="#readiness">Next</a></li>
            </ul>
          </nav>
          <div class="d-flex flex-wrap gap-2 mt-3">
            <a href="#configure" class="btn btn-bz-primary" data-bz-view-tab="alloc" data-bz-view-value="configure">Configure a scenario for {num(len(SELECTED))} groups</a>
          </div>
        </form>
        <h3 class="h6 mt-4 mb-1">Limitations</h3>
        <ul class="small bz-limitations mb-0">{limits_s}</ul>"""


# ---------- state 2: guided configuration ----------
base = E_O["results"][0]["inputs"]
variations = [r["variation"] for r in E_O["results"][1:]]
uid = iter(range(10000))


def fid(prefix="cf"):
    return f"{prefix}{next(uid)}"


def text_field(label, value, name, kind="text", help_text="", required=True, extra=""):
    i = fid()
    req = ' <span class="bz-chip bz-chip-neutral">Required</span>' if required else ""
    helper = f'<div class="form-text" id="{i}h">{help_text}</div>' if help_text else ""
    described = f' aria-describedby="{i}h"' if help_text else ""
    return (
        f'<div class="bz-field"><label for="{i}">{label}{req}</label>'
        f'<input type="{kind}" id="{i}" name="{name}" class="form-control" value="{escape(str(value))}"{described}{" required" if required else ""}{extra}>{helper}</div>'
    )


def optional_limit(legend, value, name, unit, help_text, as_percent=False):
    """An explicit choice between 'Not applicable' and a value (maps to the literal na)."""
    i = fid()
    na = value == "na"
    shown = "" if na else (q(D(value) / 100, 2) if as_percent else value)
    return (
        f'<fieldset class="bz-limit"><legend class="small fw-semibold mb-1">{legend}</legend>'
        f'<div class="form-check"><input class="form-check-input" type="radio" name="{name}_mode" id="{i}n" value="na"{" checked" if na else ""}>'
        f'<label class="form-check-label" for="{i}n">Not applicable</label></div>'
        f'<div class="form-check d-flex flex-wrap align-items-center gap-2"><input class="form-check-input" type="radio" name="{name}_mode" id="{i}v" value="limit"{"" if na else " checked"}>'
        f'<label class="form-check-label" for="{i}v">Limit</label>'
        f'<input type="number" class="form-control form-control-sm bz-limit-input" id="{i}x" name="{name}" value="{shown}" min="0"'
        f'{" step=0.01 max=100" if as_percent else " step=1"} aria-label="{legend} value, {unit}" aria-describedby="{i}h"{" disabled" if na else ""}>'
        f'<span class="small bz-text-muted">{unit}</span></div>'
        f'<div class="form-text" id="{i}h">{help_text}</div></fieldset>'
    )


CURRENT = ' aria-current="step"'
steps = [
    "Shipment groups",
    "Plan scope",
    "Demand and service",
    "Carrier offers",
    "Network capacity",
    "Sensitivities",
    "Review and confirm",
]
stepper = "".join(
    f'<li class="{"done" if n < 6 else "current"}"{CURRENT if n == 6 else ""}>'
    f'<span class="bz-step-num" aria-hidden="true">{n + 1}</span> {s}</li>'
    for n, s in enumerate(steps)
)

demand_blocks, offer_blocks = [], []
for gi, (key, g) in enumerate(by_demand(base["cohorts"])):
    where, what = group_label(key)
    service_on = g["service"] != "na"
    sid = fid()
    demand_blocks.append(f"""
            <fieldset class="bz-card p-3 mb-3">
              <legend class="h6 mb-1">{where}</legend>
              <p class="small bz-text-muted mb-3">{what} {short(key)}</p>
              <input type="hidden" name="g{gi}_cohort" value="{escape(key)}">
              <div class="row g-3">
                <div class="col-sm-6">{text_field("Planned shipments", g["demand"], f"g{gi}_demand", "number", "Shipments you plan in this period. Not taken from history.", extra=' min="0" step="1"')}</div>
                <div class="col-sm-6">{text_field("Service terms", g["terms"], f"g{gi}_terms", help_text="The delivery promise every offer must meet.")}</div>
              </div>
              <fieldset class="mt-1"><legend class="small fw-semibold mb-1">Service requirement</legend>
                <div class="bz-choice-list">
                  <label class="bz-choice"><input type="radio" class="form-check-input" name="g{gi}_service" value="on_time"{" checked" if service_on else ""}> <span><strong>On-time rate</strong><span class="d-block small bz-text-muted">Set a target and a minimum carrier qualification. Each offer then needs an expected on-time rate.</span></span></label>
                  <label class="bz-choice"><input type="radio" class="form-check-input" name="g{gi}_service" value="na"{"" if service_on else " checked"}> <span><strong>Not applicable</strong><span class="d-block small bz-text-muted">No service target, qualification or carrier on-time rate for this group.</span></span></label>
                </div>
              </fieldset>
              {f'<div class="row g-3 mt-1"><div class="col-sm-6">{text_field("On-time target (%)", q(D(g["target"]) / 100, 2), f"g{gi}_target", "number", "Weighted expectation across the group, not a delivery guarantee.", extra=" min=0 max=100 step=0.01")}</div><div class="col-sm-6">{text_field("Minimum carrier on-time rate (%)", q(D(g["qualification"]) / 100, 2), f"g{gi}_qualification", "number", "Carriers below this receive no shipments.", extra=" min=0 max=100 step=0.01")}</div></div>' if service_on else ""}
            </fieldset>""")

    cards = []
    for ci, (carrier, a) in enumerate(g["offers"].items()):
        seen = E_O["results"][0]["observed_labels"][key][carrier]
        p = f"g{gi}o{ci}"
        badge = (
            '<span class="bz-chip bz-chip-neutral">Seen in history</span>'
            if seen
            else '<span class="bz-chip bz-chip-info">New carrier · no history</span>'
        )
        quality = (
            ""
            if a["quality"] == "na"
            else f'<div class="col-sm-6 col-lg-4">{text_field("Expected on-time rate (%)", q(D(a["quality"]) / 100, 2), f"{p}_quality", "number", "As supplied by you or the carrier. Not measured by BizAnalytic.", extra=" min=0 max=100 step=0.01")}</div>'
        )
        cards.append(f"""
              <fieldset class="bz-card bz-offer p-3 mb-3">
                <legend class="h6 mb-0 d-flex flex-wrap align-items-center gap-2">{escape(carrier)} {badge}</legend>
                <div class="form-check my-2"><input class="form-check-input" type="checkbox" id="{p}_el" name="{p}_eligible"{" checked" if a["eligible"] else ""}><label class="form-check-label" for="{p}_el">Eligible for this lane and its service terms</label></div>
                <div class="row g-3">
                  <div class="col-sm-6 col-lg-4">{text_field(f"Rate per shipment ({CUR}, all-in)", a["cost"], f"{p}_cost", help_text="Up to four decimal places.", extra=' inputmode="decimal"')}</div>
                  <div class="col-sm-6 col-lg-4"><div class="bz-field"><label for="{p}_source">Rate source <span class="bz-chip bz-chip-neutral">Required</span></label><select id="{p}_source" name="{p}_source" class="form-select" aria-describedby="{p}_sourceh" required>{source_options(a["source"])}</select><div class="form-text" id="{p}_sourceh">A hypothesis keeps the result conditional. A quote or contract alone does not make it independently supported.</div></div></div>
                  <div class="col-sm-12 col-lg-4">{text_field("Rate reference", a["reference"], f"{p}_reference", help_text="Quote, contract or note that documents the rate and eligibility.")}</div>
                  <div class="col-sm-6 col-lg-4">{text_field("Valid from", a["effective"], f"{p}_effective", "date", "Must start on or before the plan.")}</div>
                  <div class="col-sm-6 col-lg-4">{text_field("Valid until", a["expiry"], f"{p}_expiry", "date", "Must end on or after the plan.")}</div>
                  <div class="col-sm-6 col-lg-4">{text_field("Current shipments (baseline)", a["baseline"], f"{p}_baseline", "number", "Today's allocation. Group baselines must add up to planned shipments.", extra=' min="0" step="1"')}</div>
                  {quality}
                </div>
                <div class="bz-limit-grid mt-2">
                  {optional_limit("Lane capacity", a["capacity"], f"{p}_capacity", "shipments", "Most shipments this carrier can take in this group.")}
                  {optional_limit("Commitment", a["minimum"], f"{p}_minimum", "shipments", "Contractual minimum this carrier must receive.")}
                  {optional_limit("Maximum dependency", a["share"], f"{p}_share", "% of the group", "Highest share of the group this carrier may carry.", as_percent=True)}
                </div>
              </fieldset>""")
    offer_blocks.append(f"""
            <details class="bz-offer-group mb-3"{" open" if gi == 0 else ""}>
              <summary class="fw-semibold">{where} <span class="small bz-text-muted fw-normal">· {num(len(g["offers"]))} carrier offers · {num(g["demand"])} planned shipments</span></summary>
              <div class="pt-3">{"".join(cards)}
                <button type="button" class="btn btn-bz-ghost btn-sm">Add a carrier offer</button>
              </div>
            </details>""")

network_rows = "".join(
    f'<div class="col-sm-6 col-lg-3">{optional_limit(escape(c), v, f"total_{i}", "shipments", "Across all selected groups.")}</div>'
    for i, (c, v) in enumerate(base["totals"].items())
)

sens_rows = "".join(
    f"<tr><td>{num(n + 1)}</td><td>{short_name(v['cohort']) if v['cohort'] != 'na' else 'All groups'}</td>"
    f"<td>{escape(v['carrier']) if v['carrier'] != 'na' else 'All carriers'}</td><td>{FIELD[v['field']]}</td>"
    f'<td class="text-end text-nowrap">{variation_value(v)}</td><td>{escape(v["assumption"])}</td></tr>'
    for n, v in enumerate(variations)
)

CONFIRM = "I confirm the scope, rates, eligibility, service definitions, assumptions and all inapplicable constraints"
configure = f"""
        <ol class="bz-stepper" aria-label="Scenario steps">{stepper}</ol>
        <div class="bz-callout small mb-4">
          <p class="mb-1"><strong>All steps are shown at once for design review.</strong> P7D shows one step at a time and keeps entries when you go back.</p>
          <p class="mb-0">You enter business values. BizAnalytic builds and checks the scenario on the server; checks in this form only help you catch mistakes early.</p>
        </div>
        <form class="bz-scenario-form" method="post" novalidate>
          {{% csrf_token %}}
          <section aria-labelledby="cfScopeTitle" class="mb-4">
            <h2 class="h5" id="cfScopeTitle">Step 2 · Plan scope</h2>
            <div class="bz-card p-3 p-md-4">
              <div class="row g-3">
                <div class="col-sm-6 col-lg-3">{text_field("Plan starts", base["start"], "start", "date")}</div>
                <div class="col-sm-6 col-lg-3">{text_field("Plan ends", base["end"], "end", "date", "Inclusive.")}</div>
                <div class="col-sm-6 col-lg-3"><div class="bz-field"><span class="d-block fw-semibold small mb-1">Currency</span><p class="mb-0">{CUR}, from the analysis</p></div></div>
                <div class="col-sm-6 col-lg-3"><div class="bz-field"><span class="d-block fw-semibold small mb-1">Costs and units</span><p class="mb-0">All-in charges per shipment</p></div></div>
              </div>
              <div class="bz-field"><label for="cfAssume">Assumptions <span class="bz-chip bz-chip-neutral">Required</span></label><textarea id="cfAssume" name="assumptions" class="form-control" rows="2" required aria-describedby="cfAssumeH">{escape(base["assumptions"])}</textarea><div class="form-text" id="cfAssumeH">State what you assume, including that transition and implementation costs are not included.</div></div>
              {text_field("Source of these inputs", base["provenance"], "provenance", help_text="For example the request for quotation or procurement file.")}
            </div>
          </section>

          <section aria-labelledby="cfDemandTitle" class="mb-4">
            <h2 class="h5" id="cfDemandTitle">Step 3 · Demand and service</h2>
            {"".join(demand_blocks)}
          </section>

          <section aria-labelledby="cfOfferTitle" class="mb-4">
            <h2 class="h5" id="cfOfferTitle">Step 4 · Carrier offers</h2>
            <p class="small bz-text-muted">Each carrier needs its own eligibility and a comparable all-in rate for the whole plan, including a carrier you have not used before. History, the lowest past charge and similar names do not count as current terms.</p>
            {"".join(offer_blocks)}
          </section>

          <section aria-labelledby="cfNetTitle" class="mb-4">
            <h2 class="h5" id="cfNetTitle">Step 5 · Network capacity</h2>
            <div class="bz-card p-3 p-md-4"><div class="row g-3">{network_rows}</div></div>
          </section>

          <section aria-labelledby="cfSensTitle" class="mb-4">
            <h2 class="h5" id="cfSensTitle">Step 6 · Sensitivities <span class="small fw-normal bz-text-muted">({num(len(variations))} of 4)</span></h2>
            <p class="small bz-text-muted">Each sensitivity changes one value and is solved on its own. A changed rate becomes a hypothesis.</p>
            <div class="table-responsive"><table class="table bz-table bz-data-table align-middle small mb-2">
              <caption class="visually-hidden">Sensitivities to solve</caption>
              <thead><tr><th scope="col">#</th><th scope="col">Group</th><th scope="col">Carrier</th><th scope="col">Changes</th><th scope="col" class="text-end">To</th><th scope="col">Assumption</th></tr></thead>
              <tbody>{sens_rows}</tbody></table></div>
            <button type="button" class="btn btn-bz-ghost btn-sm" disabled>Add a sensitivity (limit reached)</button>
          </section>

          <section aria-labelledby="cfReviewTitle" class="mb-2">
            <h2 class="h5" id="cfReviewTitle">Step 7 · Review and confirm</h2>
            <div class="bz-card p-3 p-md-4">
              <dl class="row small mb-3 bz-run-scope">
                <dt class="col-sm-4">Plan</dt><dd class="col-sm-8">{day(base["start"])} – {day(base["end"])} · {CUR}, all-in charges per shipment</dd>
                <dt class="col-sm-4">Groups</dt><dd class="col-sm-8">{num(len(base["cohorts"]))} groups · {num(sum(len(g["offers"]) for g in base["cohorts"].values()))} carrier offers</dd>
                <dt class="col-sm-4">Sensitivities</dt><dd class="col-sm-8">{num(len(variations))}</dd>
              </dl>
              <div class="form-check mb-3"><input class="form-check-input" type="checkbox" id="cfConfirm" name="confirm" required><label class="form-check-label" for="cfConfirm">{CONFIRM}</label></div>
              <input type="hidden" name="revision" value="">
              <div class="d-flex flex-wrap gap-2">
                <button type="submit" name="action" value="review" class="btn btn-bz-outline">Check inputs again</button>
                <button type="submit" name="action" value="submit" class="btn btn-bz-primary">Run scenario</button>
              </div>
              <p class="small bz-text-muted mt-2 mb-0">Changing any value sends you back to review. A changed scenario is saved as a new version.</p>
            </div>
          </section>
        </form>"""


# ---------- state 3 and 4: results ----------
def scope_block(e, r):
    s = e["screening"]
    return f"""<dl class="row small mb-0 bz-run-scope">
              <dt class="col-sm-4">Plan</dt><dd class="col-sm-8">{day(r["inputs"]["start"])} – {day(r["inputs"]["end"])} · {CUR}, all-in charges per shipment</dd>
              <dt class="col-sm-4">Evidence level</dt><dd class="col-sm-8">{LEVEL[r["level"]]}</dd>
              <dt class="col-sm-4">History used</dt><dd class="col-sm-8">{num(s["selected_rows"])} shipments in {num(len(s["selected"]))} selected groups, of {num(s["eligible"])} in exact groups and {num(s["accepted"])} accepted · {num(len(s["excluded_cohorts"]))} groups not selected · {num(s["excluded_rows"])} shipments in no group</dd>
              <dt class="col-sm-4">Solver</dt><dd class="col-sm-8">{escape(e["pins"]["solver"]["backend"])} {escape(e["pins"]["solver"]["cbc"])} via {escape(e["pins"]["solver"]["library"])} {escape(e["pins"]["solver"]["version"])} · {num(e["pins"]["limits"]["seconds"])}-second limit · zero optimality gap</dd>
              <dt class="col-sm-4">Definitions</dt><dd class="col-sm-8">Model <code>{escape(e["constraint_version"])}</code> · evidence <code>{escape(e["pins"]["schema"])}</code> · inputs <code>{escape(e["pins"]["input_version"])}</code></dd>
            </dl>"""


def allocation_table(r, tid):
    rows = []
    after = r.get("optimized")
    for key, g in by_demand(r["inputs"]["cohorts"]):
        where, what = group_label(key)
        b = r["baseline"]["cohorts"][key]
        o = after["cohorts"][key] if after else None
        if g["service"] == "na":
            service = '<span class="bz-text-muted">No service requirement declared</span>'
        else:
            target = bps(g["target"]) if g["target"] != "na" else "none"
            mod_b = bps(b["modeled_bps"]) if b["modeled_bps"] is not None else UNAVAILABLE
            mod_o = (
                (bps(o["modeled_bps"]) if o["modeled_bps"] is not None else UNAVAILABLE)
                if o
                else UNAVAILABLE
            )
            breach = (
                ' <span class="bz-chip bz-chip-danger">Baseline below target</span>'
                if b["service_slack_bps_shipments"] is not None
                and b["service_slack_bps_shipments"] < 0
                else ""
            )
            service = (
                f"Modeled on-time: baseline {mod_b}{breach} · scenario {mod_o} · target {target}"
            )
        rows.append(
            f'<tbody><tr class="bz-group-head"><th scope="rowgroup" colspan="{8 if after else 6}"><span class="fw-semibold">{where}</span>'
            f'<span class="d-block small fw-normal bz-text-muted">{what} · {num(g["demand"])} planned shipments · {service}</span></th></tr>'
        )
        for c, a in g["offers"].items():
            seen = r["observed_labels"][key][c]
            bb = b["allocations"][c]
            rate = (
                f'<span class="text-nowrap">{money(a["cost"])}</span>'
                f'<span class="d-block small bz-text-muted">{SOURCE[a["source"]]} · {escape(a["reference"])}</span>'
            )
            cells = [
                f'<th scope="row">{escape(c)}{"" if seen else NEW_CARRIER}</th>',
                f'<td class="bz-rate-cell">{rate}</td>',
                f'<td class="text-end">{num(bb["shipments"])}</td>',
            ]
            if after:
                oo = o["allocations"][c]
                ch = r["changes"][key][c]
                cells += [
                    f'<td class="text-end text-nowrap"><span class="fw-semibold">{num(oo["shipments"])}</span> <span class="small bz-text-muted">({signed_int(ch)})</span></td>',
                    f'<td class="text-end">{pct_fraction(oo["share"]) if oo["share"] is not None else UNAVAILABLE}</td>',
                ]
                src = oo
            else:
                cells += [
                    f'<td class="text-end">{pct_fraction(bb["share"]) if bb["share"] is not None else UNAVAILABLE}</td>'
                ]
                src = bb
            cells += [
                f'<td class="text-end">{slack(src["capacity_slack"])}</td>',
                f'<td class="text-end">{slack(src["minimum_slack"])}</td>',
                f'<td class="text-end">{slack(src["share_slack"])}</td>',
            ]
            rows.append("<tr>" + "".join(cells) + "</tr>")
        rows.append("</tbody>")
    which = "scenario" if after else "baseline"
    head = (
        (
            '<th scope="col" class="text-end">Baseline shipments</th><th scope="col" class="text-end">Scenario shipments (change)</th>'
            '<th scope="col" class="text-end">Scenario share</th>'
        )
        if after
        else '<th scope="col" class="text-end">Baseline shipments</th><th scope="col" class="text-end">Baseline share</th>'
    )
    return f"""<div class="table-responsive"><table class="table bz-table bz-data-table bz-alloc-table align-middle small mb-1" id="{tid}">
              <caption class="small bz-text-muted">Spare room on the {which} allocation. A breach means the allocation goes past a limit you set. A dash means no limit was set (not applicable).</caption>
              <thead><tr><th scope="col">Carrier</th><th scope="col">Rate and source</th>{head}<th scope="col" class="text-end">Capacity room</th><th scope="col" class="text-end">Above commitment</th><th scope="col" class="text-end">Dependency room</th></tr></thead>
              {"".join(rows)}</table></div>"""


def network_table(r):
    after = r.get("optimized")
    rows = []
    for c, total in r["inputs"]["totals"].items():
        b = r["baseline"]["network"][c]
        cells = [
            f'<th scope="row">{escape(c)}</th>',
            f'<td class="text-end">{num(total) if total != "na" else NA_TEXT}</td>',
            f'<td class="text-end">{num(b["used"])}</td>',
            f'<td class="text-end">{slack(b["slack"])}</td>',
        ]
        if after:
            o = after["network"][c]
            cells += [
                f'<td class="text-end fw-semibold">{num(o["used"])}</td>',
                f'<td class="text-end">{slack(o["slack"])}</td>',
            ]
        rows.append("<tr>" + "".join(cells) + "</tr>")
    extra = (
        '<th scope="col" class="text-end">Scenario use</th><th scope="col" class="text-end">Scenario room</th>'
        if after
        else ""
    )
    return f"""<div class="table-responsive"><table class="table bz-table bz-data-table bz-narrow-table align-middle small mb-0">
              <caption class="small bz-text-muted">A dash means no network limit was set (not applicable).</caption>
              <thead><tr><th scope="col">Carrier</th><th scope="col" class="text-end">Network capacity</th><th scope="col" class="text-end">Baseline use</th><th scope="col" class="text-end">Baseline room</th>{extra}</tr></thead>
              <tbody>{"".join(rows)}</tbody></table></div>"""


def violations(r):
    v = r["baseline"]["violations"]
    if not v:
        return '<span class="bz-chip bz-chip-success">Baseline meets every limit</span>'
    return "".join(
        f'<span class="bz-chip bz-chip-danger me-1">{VIOLATION.get(x, escape(x))}</span>' for x in v
    )


def difference_text(r):
    d = D(r["difference"])
    if d == 0:
        return f'{money(d)} <span class="small bz-text-muted">no modeled difference</span>'
    return money(d, signed=True)


R0 = E_O["results"][0]
pct = pct_value(R0["percent"], 2, signed=True) if R0["percent"] is not None else UNAVAILABLE
assume_o = escape(R0["inputs"]["assumptions"])
prov_o = escape(R0["inputs"]["provenance"])
limits_o = "".join(f"<li>{escape(t)}</li>" for t in E_O["limitations"])

sens = []
for r in E_O["results"][1:]:
    v = r["variation"]
    if r["verified"]:
        diff = difference_text(r)
        rel = pct_value(r["percent"], 2, signed=True) if r["percent"] is not None else UNAVAILABLE
        costs = f'<td class="text-end text-nowrap">{money(r["baseline"]["cost"])}</td><td class="text-end text-nowrap">{money(r["optimized"]["cost"])}</td>'
    else:
        diff, rel = UNAVAILABLE, ""
        costs = f'<td class="text-end text-nowrap">{money(r["baseline"]["cost"])}</td><td>{UNAVAILABLE}</td>'
    rel_html = (
        f'<span class="d-block small bz-text-muted text-nowrap">{rel} of baseline</span>'
        if rel
        else ""
    )
    note = (
        '<span class="d-block small">Baseline breaks this limit, so the difference is a diagnostic comparison, not an equivalent saving.</span>'
        if r.get("comparison") == "infeasible_baseline"
        else ""
    )
    sens.append(
        f'<tr><th scope="row" class="fw-normal">{escape(v["assumption"])}'
        f'<span class="d-block small bz-text-muted">{FIELD[v["field"]]} → {variation_value(v)}{hypothesis_note(r, v)}</span></th>'
        f"<td>{chip(r['outcome'])}</td><td>{violations(r)}{note}</td>{costs}"
        f'<td class="text-end"><span class="text-nowrap fw-semibold">{diff}</span>{rel_html}</td></tr>'
    )

results = f"""
        <ol class="bz-stepper" aria-label="Carrier allocation steps">
          <li class="done"><span class="bz-step-num" aria-hidden="true">1</span> Shipment groups</li>
          <li class="done"><span class="bz-step-num" aria-hidden="true">2</span> Configure scenario</li>
          <li class="current" aria-current="step"><span class="bz-step-num" aria-hidden="true">3</span> Results</li>
        </ol>
        <div class="d-flex flex-wrap align-items-center gap-2 mb-3">{chip(R0["outcome"])} <span class="bz-chip bz-chip-neutral">{LEVEL[R0["level"]]}</span> <span class="small bz-text-muted">Scenario <code>{escape(OPT["scenario_signature"][:12])}</code></span></div>
        <div class="row g-3 mb-3">
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Modeled baseline cost</div><div class="bz-kpi-value">{money(R0["baseline"]["cost"])}</div><div class="small bz-text-muted">Today's allocation at your supplied rates</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Scenario cost</div><div class="bz-kpi-value">{money(R0["optimized"]["cost"])}</div><div class="small bz-text-muted">Same rates, demand and period</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Conditional difference</div><div class="bz-kpi-value">{difference_text(R0)}</div><div class="small bz-text-muted">{pct} of the modeled baseline · not a realized saving</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Baseline feasibility</div><div class="bz-kpi-value bz-kpi-text">{violations(R0)}</div><div class="small bz-text-muted">Checked against every limit you set</div></div></div>
        </div>
        <div class="bz-callout small mb-4">
          <p class="mb-1"><strong>This is a conditional model, not a saving.</strong> The difference holds only if the rates, capacities and planned shipments you supplied hold for {day(R0["inputs"]["start"])} – {day(R0["inputs"]["end"])}. It is not annualized and has not been realized.</p>
          <p class="mb-1"><strong>Transition and implementation costs: not included, unknown.</strong> They are not treated as zero.</p>
          <p class="mb-0"><strong>Modeled on-time rates are weighted expectations</strong> from the rates you entered, not a delivery guarantee.</p>
        </div>

        <section class="bz-card p-3 p-md-4 mb-4" aria-labelledby="okAllocTitle">
          <h2 class="h5" id="okAllocTitle">Carrier allocation before and after</h2>
          {allocation_table(R0, "okAlloc")}
        </section>

        <div class="row g-4 mb-4">
          <section class="col-12 col-xxl-6" aria-labelledby="okNetTitle"><div class="bz-card p-3 p-md-4 h-100">
            <h2 class="h5" id="okNetTitle">Network capacity use</h2>
            {network_table(R0)}
          </div></section>
          <section class="col-12 col-xxl-6" aria-labelledby="okScopeTitle"><div class="bz-card p-3 p-md-4 h-100">
            <h2 class="h5" id="okScopeTitle">Scope and coverage</h2>
            {scope_block(E_O, R0)}
            <p class="small mt-3 mb-0"><strong>Historical observed charges</strong> for all {num(E_O["screening"]["financial_rows"])} accepted shipments were {money(E_O["screening"]["historical_gross"])} ({hist_period}). That is a different period and population, so it is never compared with the modeled costs.</p>
          </div></section>
        </div>

        <section class="bz-card p-3 p-md-4 mb-4" aria-labelledby="okSensTitle">
          <h2 class="h5" id="okSensTitle">Sensitivities</h2>
          <p class="small bz-text-muted">Each line changes one input and is solved on its own. There are no probabilities. A negative difference means the scenario costs more than the modeled baseline.</p>
          <div class="table-responsive"><table class="table bz-table bz-data-table align-middle small mb-0">
            <caption class="visually-hidden">Sensitivity results</caption>
            <thead><tr><th scope="col">Assumption</th><th scope="col">Outcome</th><th scope="col">Baseline</th><th scope="col" class="text-end">Modeled baseline cost</th><th scope="col" class="text-end">Scenario cost</th><th scope="col" class="text-end">Conditional difference</th></tr></thead>
            <tbody>{"".join(sens)}</tbody></table></div>
        </section>

        <div class="row g-4">
          <section class="col-lg-6" aria-labelledby="okValTitle"><div class="bz-card p-3 p-md-4 h-100">
            <h2 class="h5" id="okValTitle">Before you act on this</h2>
            <p class="small">This is a <strong>{LEVEL[R0["level"]].lower()}</strong>: you confirmed the inputs, but nobody outside the application has checked them.</p>
            <ul class="small bz-limitations mb-2">
              <li>Confirm each rate, eligibility, capacity, commitment and service term with the carrier or contract.</li>
              <li>Estimate transition and implementation costs separately.</li>
              <li>An independently supported result (level 3) needs a reviewer to check these records outside the application. An operator then registers the review; no form does this.</li>
            </ul>
            <a href="advisory.html" class="btn btn-bz-outline btn-sm">Ask Freight Advisory to review the inputs</a>
          </div></section>
          <section class="col-lg-6" aria-labelledby="okLimTitle"><div class="bz-card p-3 p-md-4 h-100">
            <h2 class="h5" id="okLimTitle">Assumptions and limitations</h2>
            <p class="small mb-1"><strong>Your assumptions:</strong> {assume_o}</p>
            <p class="small"><strong>Inputs from:</strong> {prov_o}</p>
            <ul class="small bz-limitations mb-0">{limits_o}</ul>
          </div></section>
        </div>"""

RI = E_I["results"][0]
diag = "".join(f"<li>{escape(t)}</li>" for t in RI["diagnostics"])
infeasible = f"""
        <ol class="bz-stepper" aria-label="Carrier allocation steps">
          <li class="done"><span class="bz-step-num" aria-hidden="true">1</span> Shipment groups</li>
          <li class="done"><span class="bz-step-num" aria-hidden="true">2</span> Configure scenario</li>
          <li class="current" aria-current="step"><span class="bz-step-num" aria-hidden="true">3</span> Results</li>
        </ol>
        <div class="d-flex flex-wrap align-items-center gap-2 mb-3">{chip(RI["outcome"])} <span class="bz-chip bz-chip-neutral">{LEVEL[RI["level"]]}</span> <span class="small bz-text-muted">Scenario <code>{escape(INF["scenario_signature"][:12])}</code></span></div>
        <div class="bz-form-error-summary mb-4" role="alert">
          <h2>No allocation meets all of these limits together</h2>
          <ul class="mb-2">{diag}</ul>
          <p class="small mb-0">No cost difference is reported. The model never relaxes a limit for you. Review the service target, capacities and commitments together, then run a new version.</p>
        </div>
        <div class="row g-3 mb-4">
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Modeled baseline cost</div><div class="bz-kpi-value">{money(RI["baseline"]["cost"])}</div><div class="small bz-text-muted">Today's allocation at your supplied rates</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Scenario cost</div><div class="bz-kpi-value">{UNAVAILABLE}</div><div class="small bz-text-muted">No feasible allocation</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Conditional difference</div><div class="bz-kpi-value">{UNAVAILABLE}</div><div class="small bz-text-muted">Nothing to compare</div></div></div>
          <div class="col-12 col-sm-6 col-lg-3"><div class="bz-kpi h-100"><div class="bz-kpi-label">Baseline feasibility</div><div class="bz-kpi-value bz-kpi-text">{violations(RI)}</div><div class="small bz-text-muted">Today's allocation breaks this limit too</div></div></div>
        </div>
        <section class="bz-card p-3 p-md-4 mb-4" aria-labelledby="infAllocTitle">
          <h2 class="h5" id="infAllocTitle">Baseline allocation and its limits</h2>
          {allocation_table(RI, "infAlloc")}
        </section>
        <div class="row g-4">
          <section class="col-12 col-xxl-6" aria-labelledby="infNetTitle"><div class="bz-card p-3 p-md-4 h-100">
            <h2 class="h5" id="infNetTitle">Network capacity use</h2>
            {network_table(RI)}
          </div></section>
          <section class="col-12 col-xxl-6" aria-labelledby="infScopeTitle"><div class="bz-card p-3 p-md-4 h-100">
            <h2 class="h5" id="infScopeTitle">Scope and coverage</h2>
            {scope_block(E_I, RI)}
            <div class="d-flex flex-wrap gap-2 mt-3"><a href="#configure" class="btn btn-bz-primary btn-sm" data-bz-view-tab="alloc" data-bz-view-value="configure">Edit inputs as a new version</a></div>
          </div></section>
        </div>"""


TABS = [
    ("readiness", "Shipment groups"),
    ("configure", "Configure scenario"),
    ("results", "Results · optimal"),
    ("infeasible", "Results · infeasible"),
]
DEFAULT = "results"
switch = "".join(
    f'<button type="button" class="btn btn-bz-outline btn-sm{" active" if v == DEFAULT else ""}" role="tab" aria-selected="{"true" if v == DEFAULT else "false"}" data-bz-view-tab="alloc" data-bz-view-value="{v}">{t}</button>'
    for v, t in TABS
)
panels = {
    "readiness": readiness,
    "configure": configure,
    "results": results,
    "infeasible": infeasible,
}
body = "".join(
    f'\n      <div data-bz-view-panel="alloc" data-bz-view-value="{v}"{"" if v == DEFAULT else " hidden"}>{panels[v]}\n      </div>\n'
    for v, _ in TABS
)

tpl = f"""{{% extends "layouts/base.html" %}}
{{% load static %}}
{{% block title %}}Carrier allocation — Q4 shipments — BizAnalytic{{% endblock %}}

{{% block content %}}
{{% comment %}}Generated from real optimization-1 evidence (P5C, D-042/D-043): apps.optimization.services.compute,
   engine.optimize and CBC on synthetic history and scenario inputs. Figures are formatted, never solved or recalculated.
   Wizard field names are proposals; the backend owns scenario-1 construction. Regenerate with docs/design/tools/p5c_optimization.{{% endcomment %}}
<div class="bz-app-shell">
  {{% include "components/app_sidebar.html" with active="reports" %}}

  <div class="bz-main">
    <header class="bz-topbar flex-wrap gap-2">
      <div class="d-flex align-items-center gap-3 min-w-0">
        {{% include "components/app_menu_button.html" %}}
        <nav class="bz-breadcrumb text-truncate" aria-label="Breadcrumb">
          <a href="report.html" class="d-none d-sm-inline">Analyses</a><span aria-hidden="true" class="d-none d-sm-inline"> / </span>
          <span aria-current="page">Carrier allocation</span>
        </nav>
      </div>
    </header>

    <main id="main-content" class="p-4 p-lg-5">
      <div class="d-flex flex-wrap align-items-start justify-content-between gap-3 mb-4">
        <div>
          <span class="bz-synthetic-tag mb-2 d-inline-flex">Synthetic example data</span>
          <h1 class="bz-h1">Carrier allocation</h1>
          <p class="bz-text-muted mb-0">Rhodes Freight Co. (synthetic) · Q4 shipments, version 3 · {CUR} · history {hist_period}</p>
        </div>
        <div class="bz-state-switch" role="tablist" aria-label="Preview carrier allocation state">
          {switch}
        </div>
      </div>
{body}
      <p class="small bz-text-muted mt-4">Every figure on this page comes from the P5C optimization services and the CBC solver run on synthetic shipments and synthetic rates for design review. Nothing here is a real customer result, quote or saving.</p>
    </main>
  </div>
</div>
{{% endblock %}}
"""
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(tpl)
print("written", len(tpl))
