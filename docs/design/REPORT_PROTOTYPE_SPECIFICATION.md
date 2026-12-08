# Report prototype specification

Status: accepted under D-044 and D-045 (P3-CL-FINAL, 2026-12-08). This document describes how the report prototypes are generated and rendered. It is not a production report service.

## 1. Ownership

| Codex owns | Claude owns |
|---|---|
| Analytical calculations | Report presentation |
| Evidence assembly | Reusable HTML components |
| Production report generation | Visual hierarchy |
| PDF generation services | Charts |
| Report persistence | Responsive layouts |
| Authorization and entitlements | Print styles and accessibility |

The generators in `docs/design/tools/` are development utilities. They may consume approved backend evidence and format synthetic report prototypes. They must never become an independent production analytics engine (D-045).

## 2. Generator architecture

Both generators work in two stages: a runner that calls the approved backend code, and a formatter that only turns evidence into HTML.

```text
synthetic records ──► runner (backend code, read-only) ──► evidence JSON (not committed)
                                                              │
                                                              ▼
                                          formatter (format only, escape all) ──► prototype template
```

| Tool | Runner calls | Evidence | Output |
|---|---|---|---|
| `tools/p5b_report/` | `apps.analytics.engine.analyze` on seeded synthetic shipments | evidence-1 with metrics-1 and monthly-1 (`evidence_q3.json`, `evidence_screen.json`) | `templates/reports/report_prototype.html` |
| `tools/p5c_optimization/` | `analyze`, then `services.pin`, `inputs.cases` and `services.compute`, using an in-memory `ready_shipments` stand-in | optimization-1 (`evidence_screening.json`, `evidence_optimal.json`, `evidence_infeasible.json`) | `templates/optimization/allocation_prototype.html` |

Runner rules:
- Import backend modules read-only. Change no model, view, setting or contract.
- Use no database. The P5C runner replaces only the shipment read.
- Use fixed seeds. A second run must reproduce the evidence and the template byte for byte. This was confirmed on 2026-12-08 for both tools.
- Write only to the output folder given.

Formatter rules:
- Run with `python -I`, the standard library only.
- Never solve, sum, re-weight or re-derive a figure.
- Keep the presentation order (by demand, by shipments) separate from the evidence.

## 3. Rendering rules

### Numbers

| Rule | Detail |
|---|---|
| Parse | Decimal strings go through `Decimal`, never `float`. |
| Round once | Half-even, at display precision only. Two displayed figures may differ by a cent from the difference of their rounded parts; that is expected. |
| Currency | The symbol comes from the evidence currency, with a Unicode minus (−) for negatives. A sign is shown only where the figure is a change. |
| Fractions | metrics-1 `fraction` × 100, shown as a percentage. |
| monthly-1 `percent` | Already a percentage (`100 × delta / before`); never multiply again. |
| Changes in rates | Show the change in points; the relative change is "—". |
| Basis points (P5C) | Divide by 100 for display only. The backend owns conversion of entered percentages. |
| Per-unit rates | Pounds to three places; other units to two. |

### Missing and inapplicable values

- `null` renders "Not available" together with the backend's last `limitations` entry. It is never 0 or blank.
- P5C `na` renders "—" with visually hidden "Not applicable", and the table caption says so.
- Coverage reads "All N" or "eligible of accepted shipments".
- A metric with partial coverage shows its count beside the value.

### Denominators and labels

- `shipment_share` and `gross_share` are labelled "Share of all shipments".
- `*_top_share` and `*_hhi` are labelled "Share of identified shipments". The HHI is always called "shipment-based".
- Gross observed charges are never called spend or net expenditure. Negative adjustments appear in their own table and are never netted.
- Completion is separate from on-time performance; a completion rate is not a carrier failure rate.
- Display labels come from the `LABELS` map, adopted provisionally (D-046). The metric ID stays visible as a small code for traceability.

### Findings, differences and claims

- Screening findings are "For investigation". Each shows its method, threshold, deviation and cohort size.
- A matched-carrier gap is descriptive and "not a saving".
- P5C differences are "conditional", for one planning period, with the sign kept. Negative and zero differences are shown as they are.
- Transition and implementation costs are "not included, unknown", never zero.
- Modeled service is an expectation, not a guarantee.
- An infeasible baseline is shown before any difference, and no equivalent saving is claimed.
- No figure is annualized, projected or described as realized or recovered.

### Grouped tables

- Every grouped table carries its truncation line, for example "First N of M … shown, in key order", plus identified shipments.
- Unattributed rows are kept.
- Top-N ordering by commercial priority is Codex's projection (D-046). The frontend only presents it and discloses the truncation.

### Labels and provenance

- Lanes render "City, Region, Postal, Country → …", with a visually hidden "to".
- P5C groups show a readable label from `definition`, with the canonical hash kept as a short code.
- Source row references appear only to authorized workspace owners, for their own files. They never appear in public reports or unnecessary external AI inputs (D-046).

### Safety

- Every label, key, reference, assumption, limitation and currency value passes through `html.escape`.
- No evidence string is ever rendered as markup, and AI output is never rendered as HTML.
- This has been verified with injection tests on both generators.

## 4. Report variants

Free and advanced reports share the presentation components, but each consumes a separate server-authorized evidence projection (D-047). The frontend never filters a full evidence document down to a free view.

The public sample report needs its own public layout in P7A. It must not reuse the authenticated advanced report with private provenance.

## 5. Accessibility and layout

- Tables use captions and `scope` attributes, and sit inside `.table-responsive`. That wrapper is positioned, so visually hidden text inside it cannot widen the page.
- Charts have a table alternative.
- Run states are announced in text, not only by colour.
- Verification covers 375, 768 and 1280 px: no horizontal overflow, one visible `h1`, and no failures in the heuristic contrast check.
- The checks are evidence, not WCAG certification.

## 6. Opportunity presentation requirements for P7D (P5D, 2026-12-08)

The source is the owner's P5D update and the four P5D contracts: rules-1, opportunity-evidence-1, the prioritization specification and private opportunity review v1. These records were read from Codex's local P5D commit, which is not yet integrated. P7D builds these presentations, and no standalone P5D prototype is made.

**Financial classification.** Each finding states one, in words, beside its amount. The amount's basis (`per_shipment` or `observed_total`) is always shown.

| Classification | Presentation |
|---|---|
| `observed_exposure` | "Observed exposure": accessorials seen in covered rows. Recoverability is unknown and is never called a recovery. |
| `descriptive_difference` | "Descriptive difference": a historical spread or monthly change, labelled per shipment or as the observed total. |
| `conditional_reduction` | "Conditional reduction": a positive modeled difference with a feasible baseline, for one scenario total. Net is unknown. |
| `conditional_net` | "Conditional net": the reduction less documented, complete implementation and transition costs for that scenario. |
| `unquantified` | "Unquantified": no claim amount. Underlying observations and signed differences can still be shown. |

**Never aggregate.**
- No total savings anywhere.
- The portfolio aggregate is always shown as unavailable, with the backend's reason.
- No sums across findings, scenarios or classifications, not even of the same kind.

**Preserve as delivered:**
- unknown values;
- signed scenario assessments, including zero, adverse and negative nets;
- evidence strength (Strong, Moderate, Limited), with no probability language;
- operational validation and its status;
- limitations and assumptions;
- effort as a provisional category;
- overlap relationships (nested, overlapping, independent, mutually exclusive, unknown), with links to each related finding.

**Priority and review.**
- Priority (High, Medium, Low, Investigate) is review order only, not a score or value.
- Review status (new, reviewed, dismissed) is shown apart from any implementation or realized benefit.
- A review is never approval, execution or proof of benefit.

**Outcomes by rule.** These are distinct states with distinct copy:
- detected;
- not triggered ("checked, nothing found");
- not applicable;
- insufficient evidence.

A completed generation with zero findings is a valid, successful result, not an empty or error state.

**Navigation.** "View supporting optimization" appears only on modeled findings with a validated private case reference (section 9 of the [P5C handoff](P5C_FRONTEND_HANDOFF_REPORT.md)). Labels, signatures and assumptions stay out of URLs.

## 7. Regenerating

See the READMEs in [`tools/p5b_report`](tools/p5b_report/README.md) and [`tools/p5c_optimization`](tools/p5c_optimization/README.md). Evidence files stay out of Git.
