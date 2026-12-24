# P7D backend handoff

P7D-CL-FINAL · Claude Code → Codex · branch `frontend/p7d-reports-opportunities`, reconciled with develop `27d49d43c19a486a61c7199292759c77a6046c85` (P8B included). First written on `3f7a369`; updated 2026-12-23 with the owner's dispositions. **Stage B is integrated: start with the [Stage B result](#stage-b-result).** The rest is the history of the requests.

P7D changed no backend model, view, service, form, middleware, migration, setting, CI file, CSRF, authentication or feature gate. Every item below is a **request** for an additive backend adapter or context value. Each one names the frontend component that already consumes it, or is ready to. Nothing here asks to change analytics, optimization, opportunity rules, formulas, evidence selection, report assembly, entitlements or providers. Where an item touches a frozen area, it says so and needs the owner first.

Related: [analytical UX specification](P7D_ANALYTICAL_UX_SPECIFICATION.md), [report presentation specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md), [component catalog](COMPONENT_CATALOG.md#p7d-analytical-and-report-components).

## Summary

| ID | Request | Area | Consumer (ready) | Blocks |
|---|---|---|---|---|
| B-01 | HTML context for `analytics:detail` in commercial mode | analytics view | `components/analysis/processing.html`, `run_failure.html` | Styled commercial processing and failure states |
| B-02 | Commercial context on `analytics:start` | analytics view, P8C | `p5b/start.html` | Saying what the commercial analysis will unlock |
| B-03 | `retry_available` on a failed or stale run | analytics service | `p5b/detail.html` failed state | Precise retry wording |
| B-04 | Display text for tool evidence values | optimization, opportunities | `p5c/detail.html`, `p5d/finding.html` | Formatted amounts on local tool pages |
| B-05 | Structured report presentation projection | reports (additive) | `report/kpi_grid`, `compare_table`, `bar_chart` | CR-01, CR-04 (charts), CR-05 (tables), CR-06 in the report |
| B-06 | Section type metadata | reports (additive) | `p6b/detail.html`, pdf-2 | CR-09 appendix ordering |
| B-07 | Backend scenario-1 payload builder | optimization (D-043, D-053) | wizard components | Guided scenario entry |
| B-08 | Exact percentage to basis-point conversion | optimization form | `optimization/percent_field.html` | Guided entry |
| B-09 | Readable cohort labels with canonical IDs | optimization | `optimization/group_picker.html` | Guided entry, readable screening |
| B-10 | Backend source choices | optimization form | `optimization/source_choice.html` | Guided entry |
| B-11 | Server pagination 10/20/30 with private drafts | optimization | `group_picker.html` pager | Guided entry |
| B-12 | Exact case navigation from a finding | optimization, opportunities | `optimization/case_return.html` | Finding → case → back |
| B-13 | HTML 503 page for PDF renderer errors | reports view | `report/unavailable.html` state `pdf_unavailable` | Styled PDF failure |
| B-14 | Accessible citation names | reports (additive) | `report/section.html` | Meaningful link names |
| B-15 | Opportunity presentation labels | opportunities | `p5d/finding.html` | Readable values, coverage and overlap |
| B-16 | P6A detail prints the private source map | interpretation view | none (not restyled) | Restyling P6A safely |

## Stage B result

2026-12-24 · backend `1488ab6b97641e7a52e5158a99ea7765b63d4c53` · frontend `4edea800728ad7b9188d3e040899973fbb4c3434`

B-01–B-16 are integrated and tested. [Disposition matrix](P7D_FINAL_FRONTEND_REPORT.md#b-01b-16-disposition) Your contracts were followed without a backend change.

**1. PDF corrections.** R1–R10 in the [visual review](P7D_COMMERCIAL_REPORT_VISUAL_REVIEW.md#corrections-proposed-to-codex). R1–R7 should come before the first customer report. Please also decide whether pdf-2 is revised or a pdf-3 follows, since reports already sealed with pdf-2 would change.

**2. Interface requests.** None of these blocks acceptance.

| # | Request | Effect today |
|---|---|---|
| C1 | After a refused guided entry, return the submitted values | The customer has to type the entry again; the page says so |
| C2 | Send guided form errors as a list, not as formset text | Messages can contain internal formatting |
| C3 | Add lane names to the review data for every lane in the plan | Lanes on another page show "Lane on another page" and a link; above 30 lanes some stay unnamed |
| C4 | Add display text for percent of baseline, reviewed percentages, KPI numerators and denominators, and the amounts on `opportunities:detail` | The template places or rounds decimals, or shows the stored value |
| C5 | Return the finding with an "unavailable" note when its pinned case can't be opened | The whole page is 404 |
| C6 | Give each register finding and cited entry a period and an entity name, in a later projection | Identical rows and citations (V11) |
| C7 | Fill variation forms with the saved values after a review | They open empty |
| C8 | Give findings with equal priority a stable order between generations | "Observed freight increase" rows can swap |
| C9 | Return the HTML error page for a bad page number on the optimization result | Plain text |

**3. Contract text.** `guided_url` is described but is not in the page context. The template builds the same route itself.

## Contract dependency matrix (Stage A)

This table is the Stage A request, kept as history. "Not started" and "Component built" no longer apply.

**CR numbering.** This document now uses the numbering in the owner's P7D-CL-FINAL assignment: CR-04 is charts, CR-05 is carrier and lane tables, CR-08 is evidence and traceability, CR-09 is the technical appendix and consolidation of repetition. The P6B completion report and the 2026-12-17 P7D entries use the older list (CR-04 tables, CR-05 charts, CR-08 appendix, CR-09 repetition). [Mapping](P7D_REPORT_PRESENTATION_SPECIFICATION.md#41-numbering)

**Integration status words.** *Ready*: the template consumes the value as soon as it exists. *Component built*: reviewable, not wired, and may need the frontend change named. *Not started*: waits for the contract. No row is simulated, and no placeholder data reaches a production-facing page.

| ID | Owner disposition | Template or component | Required backend context | Integration status | Required test | Outstanding dependency |
|---|---|---|---|---|---|---|
| B-01 | Authorized (D3) | `p5b/detail.html`, `analysis/processing`, `analysis/run_failure` | HTML response for browsers in commercial mode: `workspace`, `run.state`, `run.failure_code`, server-built next URL. JSON kept for its existing consumers | Component built; the template already renders all four states outside commercial mode | HTML and JSON negotiation; polling reloads on a state change; no next action before the server supplies it | Codex: how the response is negotiated, and the context names |
| B-02 | Authorized (D3) | `p5b/start.html` | Server-authorized commercial context for the exact version | Not started; the page promises nothing commercial, and a test asserts it | Allowance available, exhausted and not configured | Codex: context names. The offer itself stays with P8C |
| B-03 | Authorized (D3) | `p5b/detail.html` | `retry_available` boolean | Not started; the failed state always links to the confirmed POST, which the server decides | Retry shown only when true; an active run is reused | Codex |
| B-04 | Authorized (D3) | `p5c/detail.html`, `p5d/finding.html` | Display strings from the revision-3 formatter beside raw values | Ready to replace the "(stored)" values | No more than the standard's decimals; raw value unchanged | Codex |
| B-05 | Authorized (D4), versioned and immutable | `report/kpi_grid` (CR-01), `report/bar_chart` (CR-04), `report/compare_table` (CR-05), opportunity register (CR-06), action plan (CR-07) | The projection; see [B-05](#b-05-structured-report-presentation-projection) for the owner's required KPI fields | Component built, with known gaps: the KPI card has no unit, currency, numerator, denominator or limitations and takes one evidence reference; the chart cannot draw signed values. I will extend both to the real contract in Stage B | Zero, missing, partial and signed values; no parsing; old reports without a projection still render | Codex: published schema and version identifier |
| B-06 | Authorized (D4) | `p6b/detail.html`, `report/contents`, `report/section` | Section type for each section | Not started; sections render in stored order | Appendix grouped last; historical reports unchanged | Codex |
| B-07 | Authorized (D6), existing access only | `p5c/create.html`, `optimization/wizard_steps` | Server builder from posted fields to scenario-1, the existing validator, signed revision | Component built; temporary JSON entry remains | Review then submit; stale review; tampered revision; invalid field | Codex: form field names |
| B-08 | Authorized (D6) | `optimization/percent_field` | Bound form fields; exact conversion on the server | Component built | 95.25 accepted; 95.251 and 100.01 rejected; zero, not applicable and omitted distinct | Codex |
| B-09 | Authorized (D6) | `optimization/group_picker` | Rows with `group_id` and readable labels | Component built | Only `group_id` posted; long labels at 375 px | Codex |
| B-10 | Authorized (D6), existing source values | `optimization/source_choice` | Bound choice field: quote, contract, hypothesis | Component built | Tokens posted unchanged; unknown token rejected | Codex |
| B-11 | Authorized (D6) | `optimization/group_picker` pager | Page sizes 10/20/30, server URLs, private saved selections | Component built | Selections survive page changes, with and without JavaScript | Codex: where the draft is kept and when it expires |
| B-12 | Authorized (D6), pinned references only | `optimization/case_return`, `p5d/finding.html`, `p5c/detail.html` | Exact execution and case, server-built return URL, unavailable state | Component built; `#case-N` anchors exist. No link is guessed today | Pinned case opens; foreign, missing or incompatible reference shows a generic state; never the latest run | Codex |
| B-13 | Authorized (D3) | `report/unavailable` state `pdf_unavailable` | HTML 503 with a link to the web report | Component built | Status stays 503; web report reachable | Codex: template name |
| B-14 | Authorized (D3) | `report/section.html` | Optional citation title | Ready for one small template change | Link name includes the evidence title; old reports keep "Evidence F1" | Codex |
| B-15 | Authorized (D3) | `p5d/finding.html`, `opportunity/basis` | Labels and units for values, coverage and overlap | Ready to replace raw keys | No private reference printed | Codex |
| B-16 | Authorized (D3), **privacy protection only** | none; `p6a` pages are not restyled | Projection without the private source map | No frontend work planned | Private map absent from the HTML | Codex |
| Advisory | Authorized (D11), limited | `p6b/detail.html` closing panel, `components/advisory_cta.html` | None new: `advisory:inquiry` with `service=freight` and an optional exact report ID is on develop | Interface stable; wiring is Stage B (B7). Today the panel links to the public Freight Advisory page and shares nothing | Unchecked consent; foreign report rejected; fallback when the route is absent | None |

## B-01 Commercial analysis status context

**Now.** With `COMMERCE_SANDBOX`, `analytics:detail` returns JSON `{"analysis": N, "state": "running"}` until complete, then redirects to `commerce:offer` (JSON). Verified on real routes: `/workspace/1/analytics/runs/2/` returned `application/json` with `{"analysis": 2, "state": "running"}`; run 3 redirected.

**Request.** For `Accept: text/html`, render the P7D status template with `run` (state, failure_code) and a server-built `next_url` (offer or authorized report) once complete. Keep the JSON for API callers. The template already polls only on queued and running, and only fetches `text/html`.

## B-02 Commercial preparation context

`analytics:start` renders the same confirmation page in both modes. In commercial mode it should also receive `commercial_mode`, and from P8C, what the free diagnostic or paid analysis will unlock. Until then the page promises nothing commercial; a test asserts this.

## B-03 Retry eligibility

A failed run's only retry is the confirmed POST on the preparation page. `services.start` retries failed or stale runs and reuses active ones. A `retry_available` boolean (or the reuse/retry decision as a read-only helper) lets the page say "Start again" or "This analysis is still being processed" without guessing.

## B-04 Display text for tool evidence

Tool pages show stored values with a "(stored)" label because the evidence has no display text: screening shows `15150.000000 USD`, an opportunity amount shows `50.0000 USD`. Supply display strings from the same Numerical Presentation Standard formatter the reports use, next to the raw values. The raw values stay as evidence.

## B-05 Structured report presentation projection

**Why.** Report lines are display strings. CR-01, CR-04 and CR-05 need values the frontend may not parse. (D4 authorizes this projection.) This is an **additive** projection computed by the backend from the sealed snapshot's evidence, delivered beside `document`. It is not a change to report-1.

**Proposed shape** (the components already accept it). The values are illustrative, drawn from the synthetic seed; they are not product figures:

```json
{
  "kpis": [{"label": "Gross observed freight charges", "display": "$15,150.00", "status": "available",
            "status_label": "Available", "coverage_display": "101 of 101 accepted", "ref": "analytics-network-1"}],
  "comparisons": {
    "carrier": {"caption": "Carriers by gross observed charges",
                "columns": [{"label": "Gross observed", "unit_label": "USD"}],
                "rows": [{"label": "Carrier 93", "ref": "analytics-carrier-1",
                          "cells": [{"display": "$193.00", "status": "available"}]}],
                "shown": 10, "available": 101, "omitted": 91, "note": "Observed gross charges only."}
  },
  "series": {"monthly_gross": {"title": "Monthly gross observed charges", "unit_label": "USD",
             "points": [{"label": "2026-09", "display": "$15,150.00", "scale": 100, "status": "available"}],
             "note": "Missing months are not zero."}},
  "opportunities": [{"title": "…", "priority_label": "Review next · Medium", "classification_label": "Conditional reduction",
                     "display": "50.00 USD · scenario total", "ref": "opportunity-…"}]
}
```

**Owner requirements added on 2026-12-23 (D4, D5).** These replace anything narrower in the proposed shape. Codex names the fields; the frontend follows the published schema.

The six KPIs, matched to the [metric registry](../contracts/ANALYTICAL_METRIC_REGISTRY.md). The mapping is my reading; **Codex to confirm**:

| KPI | Registry metric | Denominator to show |
|---|---|---|
| Accepted shipment count | `shipment_count` | None |
| Gross observed freight charges | `gross_charges` | None; coverage beside it |
| Financial data coverage | `financial_coverage` | Accepted shipments |
| Average eligible cost per shipment | `cost_per_shipment` | Eligible shipments |
| Weighted cost per mile | `cost_per_mile` | Eligible miles |
| On-time delivery rate | `on_time_rate` | Comparable planned and actual pairs, not accepted shipments |

- Each KPI carries display value, unit, currency, numerator and denominator where applicable, coverage, availability status, evidence references (more than one is possible) and limitations. Unavailable is distinct from zero.
- Charts cover cost, carrier, lane, service and time where evidence exists. Signed values need a backend-supplied direction and zero position as well as a magnitude, because the frontend does no arithmetic. A single 0–100 `scale` is not enough for them.
- Tables keep the ranking, scope, coverage and lane direction of the selected evidence.

Rules: `scale` is an integer 0–100 that the backend computes; labels are resolved by the backend, never aliases. Unavailable values carry a status and no scale. Nothing is summed across opportunities. The projection is versioned (for example `presentation-1`) and pinned to the snapshot.

## B-06 Section type metadata

Add `type` (`summary`, `analysis`, `interpretation`, `appendix`) to each section in a new report revision, or in the B-05 projection keyed by section index. Older snapshots keep their order.

## B-07 – B-12 Guided scenario wizard (D-043, D-053)

The local tool keeps the approved temporary JSON entry with review and then submit, plus a visible note: "Guided entry is waiting on the backend". The four wizard components are built and reviewable. They are not wired and never submit. JavaScript does not build JSON, and there is no second validator.

| ID | Request | Notes |
|---|---|---|
| B-07 | A server-side builder that turns wizard steps into the scenario-1 payload and runs the existing validator | The browser posts fields; the server owns the JSON, the digest and the signed `revision` |
| B-08 | Exact percentage conversion: `Decimal(text) × 100` to basis points; reject more than two decimals or values above 100 | `percent_field` shows a separate "Not applicable" control: zero, not applicable and omitted are three different inputs |
| B-09 | Readable cohort rows: `group_id` (the only value posted), directional `lane_label`, attribute pairs with "Not recorded", observed carrier rows in stable order | Screening currently prints the raw key and definition |
| B-10 | Source choices from the backend (`quote`, `contract`, `hypothesis` and their labels) | Tokens are posted unchanged |
| B-11 | Server pagination of cohort rows with page sizes 10/20/30 (default 10) and a private server-side draft of selections | The pager uses server URLs only |
| B-12 | From an authorized finding, the execution, the exact case index and a server-built `return_url`; keep the finding's classification visible | Case anchors `#case-N` already exist on `p5c/detail.html` |

## B-13 HTML 503 for PDF errors

`reports:download` returns plain text on a renderer error or when busy. Return an HTML page (status 503, same message) for browsers. `report/unavailable.html` state `pdf_unavailable` has the copy.

## B-14 Accessible citation names

Citations carry `label` (F1) and `target`. Link names are "Evidence F1". Add an optional `title` (the target entry's title, for example "Gross observed freight charges") so links can read "Evidence F1, Gross observed freight charges". This is an additive field in a new revision or in the projection.

## B-15 Opportunity presentation labels

`values` and `coverage` are rendered as stored, using their keys as labels. Overlap ids are linked as "Finding 1a2b…". Supply display labels and units for value keys, coverage as "eligible of accepted", and titles for overlap ids. References (population digest, scenario signature) stay private; the page never prints them.

## B-16 P6A detail privacy

`interpretation:detail` prints the private source map. P7D neither restyles nor copies it. Before any restyle, it needs a projection without private references.

## Observed, no request

- In commercial mode, the optimization and opportunity routes return 404. Reports created outside commerce return 404 because `reports.services.history` filters through `commerce.permitted_reports`. Recorded, not changed. The report page was not seen with a sandbox entitlement.
- The Playwright suites `tests/browser_p7b.py` and `tests/browser_p8b.py` were not run: Playwright is not installed here. Codex can run them with the P7D templates.
