# P7D backend handoff

P7D-CL · Claude Code → Codex · branch `frontend/p7d-reports-opportunities` from `3f7a369`. Local work for owner review.

P7D changed no backend model, view, service, form, middleware, migration, setting, CI file, CSRF, authentication or feature gate. Every item below is a **request** for an additive backend adapter or context value. Each one names the frontend component that already consumes it, or is ready to. Nothing here asks to change analytics, optimization, opportunity rules, formulas, evidence selection, report assembly, entitlements or providers. Where an item touches a frozen area, it says so and needs the owner first.

Related: [analytical UX specification](P7D_ANALYTICAL_UX_SPECIFICATION.md), [report presentation specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md), [component catalog](COMPONENT_CATALOG.md#p7d-analytical-and-report-components).

## Summary

| ID | Request | Area | Consumer (ready) | Blocks |
|---|---|---|---|---|
| B-01 | HTML context for `analytics:detail` in commercial mode | analytics view | `components/analysis/processing.html`, `run_failure.html` | Styled commercial processing and failure states |
| B-02 | Commercial context on `analytics:start` | analytics view, P8C | `p5b/start.html` | Saying what the commercial analysis will unlock |
| B-03 | `retry_available` on a failed or stale run | analytics service | `p5b/detail.html` failed state | Precise retry wording |
| B-04 | Display text for tool evidence values | optimization, opportunities | `p5c/detail.html`, `p5d/finding.html` | Formatted amounts on local tool pages |
| B-05 | Structured report presentation projection | reports (additive) | `report/kpi_grid`, `compare_table`, `bar_chart` | CR-01, CR-04, CR-05, CR-06 in the report |
| B-06 | Section type metadata | reports (additive) | `p6b/detail.html`, pdf-2 | CR-08 appendix ordering |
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

**Why.** Report lines are display strings. CR-01, CR-04 and CR-05 need values the frontend may not parse. This is an **additive** projection computed by the backend from the sealed snapshot's evidence, delivered beside `document`. It is not a change to report-1.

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
- The Playwright suite `tests/browser_p7b.py` was not run: Playwright is not installed here. Codex can run it with the P7D templates.
