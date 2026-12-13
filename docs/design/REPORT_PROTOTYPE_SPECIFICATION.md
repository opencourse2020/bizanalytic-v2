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

## 7. AI interpretation presentation for P6B and P7D (P6A, 2026-12-08; owner direction 2026-12-09)

**Sources.**
- The owner's P6A update (2026-12-08) and the owner's P6A presentation decisions (2026-12-09). The decisions are the authority for this section.
- Codex's six P6A contracts, marked owner-approved under P6A-C-FINAL: architecture, projection-1 and facts-1, interpretation-1, claims-1, consulting-1, and private interpretation interface v1. They and the code are committed at `b527754` on `backend/p6a-ai-interpretation`, which is **not yet on develop** (develop is `095b061`). They were read without modification.
- The owner pointed to "P6A/P6B Frontend Integration Clarifications" in HANDOFF.md. On 2026-12-09 no such entry existed on develop, on the P6A branch or in the backend worktree. Facts below marked *observed at b527754* come from the code and are not yet confirmed by Codex.

Re-check this section when P6A is integrated. P6B owns production report assembly. P7D builds the presentation on the existing design system and report components. No standalone interpretation prototype, no frontend interpretation engine, no report persistence, PDF or billing work is made.

### How interpretation works, for the reader

- **What the provider does.** It only chooses, per section, one evidence focus from backend-generated options, plus a lens (investigate or validate).
- **What the backend writes.** Every observation, interpretation, conditional hypothesis, recommendation, role, validation step and limitation.
- **What the frontend does.** It renders the persisted snapshot as delivered. It never writes narrative, never calculates a figure, never regenerates a reference and never resolves an alias.

### Origin disclosure (top of the interpretation, and in each section header)

| `origin` | Label (owner-approved) | Disclosure line |
|---|---|---|
| `openai` | "AI-assisted interpretation" (info chip) | "An AI model chose which approved evidence to emphasize. All figures and wording come from BizAnalytic's validated rules." Used only for output that passed backend validation. |
| `fallback` | "Rule-based interpretation" (neutral chip) | "Written by BizAnalytic's deterministic rules. No AI model was used." Never labelled AI-generated or AI-assisted. |
| `fake` | "Development test output" (warning chip) | "Not live AI output. For local development and testing only." Never on production pages or the public sample report. |

Unknown origin values render a generic "Interpretation" label with no AI claim, never a guess.

### Interpretation status

A completed rule-based interpretation is a valid result. A failed execution is a different state, and an interpretation failure never marks the underlying analysis or report as failed. Codes are mapped to customer messages. The raw code, provider names and technical errors are never shown. Unknown codes get the generic message in each table. The codes are *observed at b527754* (`apps/interpretation/providers.py`, `tasks.py`, `lifecycle.py`, `services.py`); the contracts call them "safe codes" without listing them. The wording is proposed and needs Codex and owner confirmation.

**Completed, rule-based** (`state` complete, `origin` fallback, `evidence.reason`):

| Code | Proposed customer message |
|---|---|
| `disabled` | "AI assistance is not enabled. BizAnalytic's rules prepared this interpretation." |
| `input_limit` | "The selected evidence was too large for AI assistance. BizAnalytic's rules prepared this interpretation." |
| `timeout` | "AI assistance did not respond in time. BizAnalytic's rules prepared this interpretation." |
| `provider_unavailable` | "AI assistance was unavailable. BizAnalytic's rules prepared this interpretation." |
| `refused` | "AI assistance could not be used for this request. BizAnalytic's rules prepared this interpretation." |
| `invalid_output` | "The AI response did not pass BizAnalytic's checks and was discarded. BizAnalytic's rules prepared this interpretation." |
| other | "BizAnalytic's rules prepared this interpretation." |

**Failed execution** (`state` failed, `failure`):

| Code | Proposed customer message | Next step shown |
|---|---|---|
| `workspace_busy` | "Another interpretation is being prepared in this workspace." | Try again when it finishes |
| `queue_unavailable` | "The interpretation could not be started." | Try again in a few minutes |
| `processing_failure` | "The interpretation could not be completed. Your analysis is not affected." | Review the sources and try again |
| `authorization_changed` | "Access to the selected sources changed while the interpretation was being prepared." | Review the sources |
| `unsupported_size` | "This analysis is too large to interpret in the current version. Your analysis is not affected." | None |
| other | "The interpretation could not be completed. Your analysis is not affected." | Review the sources |

Queued and running use the existing progress pattern with "Refresh for updates". Retry is the backend's reconfirm-the-same-sources flow, never a frontend resubmission.

### The eight sections on existing components

The eight canonical sections render in the fixed backend order (`SECTIONS`, *observed at b527754*), all eight always present. Each section is a `section.bz-report-section` with an `h2` and the origin chip. Each has the same block order:
1. factual observations, with evidence references;
2. interpretation;
3. conditional hypothesis, in a `.bz-callout` labelled "Hypothesis, to be validated";
4. recommendation;
5. validation required;
6. suggested functional role;
7. limitations (`ul.bz-limitations`, verbatim).

The interpretive text sits in the existing `.bz-ai-panel`, apart from the evidence.

| # | Section (`key`) | Heading | Evidence components reused | Must preserve |
|---|---|---|---|---|
| 1 | `executive` | Executive assessment | `.bz-kpi` row (gross observed charges, coverage, exclusions), `dl.bz-run-scope` | Gross is not net; coverage as "n of accepted"; cited management checks |
| 2 | `financial` | Financial intelligence | `bz-metric-table`, negative-adjustments table, month table | Signed values; adjustments separate and never netted; components never summed; available period changes only |
| 3 | `carrier` | Carrier intelligence | grouped `bz-data-table` with truncation line and `tr.bz-row-unattributed` | Shipment-based concentration; label identification; comparisons need commercial verification |
| 4 | `lane` | Lane intelligence | grouped table with `.bz-lane-cell` (direction kept, visually hidden "to") | Directional exposure, mix and matching limitations |
| 5 | `service` | Service intelligence | `bz-metric-table` plus the "Completion is not on-time delivery" callout | Completion apart from paired on-time; clock and status limitations; unavailable is not 0 |
| 6 | `prescriptive` | Prescriptive intelligence | `bz-alloc-table`, outcome and level chips, the conditional/transition-costs callout (P5C prototype) | Solver proof and baseline feasibility; signed case comparisons, including zero and adverse; commitments; validation |
| 7 | `opportunity` | Opportunity intelligence | opportunity presentation in section 6 above | Approved order, overlap, strength, classification and rule action. The portfolio total stays unavailable. |
| 8 | `actions` | Management action plan | `.bz-table` with columns for functional role, immediate investigation, and prerequisites before evaluation | Generic functional roles only (never named people); validation requirements; never "approved" or "implemented" |

The headings are the frontend's proposal. The backend supplies only the section keys.

### Missing, insufficient and zero

Three states that must never look alike. The signals are *observed at b527754*.

| State | Backend signal | Presentation |
|---|---|---|
| Missing optional evidence | Section `status` `no_selected_evidence`, empty references, explicit limitation; `projection.optimization_selected` or `opportunity_selected` false | "No evidence was selected for this section" plus the limitation. No citations, no figures, no zero. |
| Insufficient evidence | Section supported, but the focus fact has a null value and status `insufficient_data`, `unavailable`, `not_applicable` or `no_model` | The measure shows "Unavailable" or "Not applicable" with its status and limitation; the backend's "cannot support a quantified comparison" text is shown as delivered. Never 0. |
| Zero detected opportunities | `opportunity` section supported, `opportunity_selected` true, focus fact `finding_count` with value 0 | "0 opportunities detected" as a valid result, with the backend's coverage-review recommendation. |

### Evidence references and entity labels

- **References.** Backend-issued F-numbers (F1, F2 and so on) are shown as compact references, for example a superscript-sized link "F12" inside each observation. They are never renumbered or regenerated. They are local to one persisted interpretation, which is immutable, so web and PDF match.
- **Navigation.** Each reference is a native link to the matching entry in an "Authorized evidence" list at the end of the interpretation. Its accessible name is spelled out, for example "Evidence F12, gross observed charges". The frontend namespaces the anchor (`id="evidence-F12"`) to avoid clashes with other page IDs; the visible reference stays "F12". Each entry has a heading as the focus target and a "Back to <section>" link. No hover-only disclosure.
- **Entry content.** The metric or rule label, the exact value with sign, scale, unit and currency, the period, coverage, status and limitations.
- **Entity labels.** Carrier and lane names are the authorized, escaped names supplied by the backend. Provider aliases such as `carrier1` and `lane1` are never normal customer-facing labels, and the frontend does no alias resolution of its own.
- **Private mappings stay internal.** The private source map (scalar keys, comparison periods, screening counts, execution and case IDs, finding IDs, raw labels, signatures) is never read by the presentation layer and never appears in HTML, attributes or URLs.
- **Selection counts.** Show selected and omitted fact counts by category in the scope block, for example "48 facts selected, 12 omitted: carriers 3, lanes 5, months 4". Group totals and month coverage appear as delivered. Omission is never hidden.
- **Signed values and classifications** are rendered exactly as in sections 3 and 6. Solver proof, level and baseline feasibility travel with every modeled value.
- **One source for web and PDF.** P6B renders web and PDF from the same snapshot, with the same references, origin, status message, values, priorities and limitations. Print styles keep references and the evidence list.

### Public sample report

- The evidence is synthetic, and the interpretation is the backend's actual deterministic output on that evidence (`origin` fallback), not hand-written copy and never `fake`.
- It carries a persistent label: "Sample report · synthetic data · rule-based interpretation". It never implies live AI output or a real customer engagement.
- Building it waits for an authorized phase.

### Contract discrepancies to resolve before production integration

1. **No authorized display-name field.** Facts carry only the request-local alias (`entity`). Real carrier and lane labels exist only in the private source map, which also holds finding and execution IDs. P6B needs to supply an escaped display label per fact so the presentation never reads the private map.
2. **The temporary P6A detail page prints private data.** `p6a/detail.html` renders the whole private source entry and the raw fact dict for each reference. It is local and test only, but P7D must not follow this pattern.
3. **Reason disclosure.** The output contract says to show the reason to the reader; the owner's direction says not to expose technical provider errors. Proposed: show only the mapped message. Codex to confirm the granularity, for example whether `refused` and `invalid_output` may be told apart.
4. **Codes are not in the contracts.** The reason and failure codes exist only in code. They should be listed in the interface or output contract so a change is versioned.
5. **Section headings.** The backend supplies keys only. The owner confirmed the eight sections and order. The headings in the table above still need confirmation.
6. **Stalled work.** A job stalled for five minutes can be resubmitted, but no field says so. The frontend would have to infer it from timestamps. A backend flag is preferred.
7. **Per-rule outcomes.** The projection carries the finding count and detected findings, but not P5D's per-rule `not_triggered`, `not_applicable` or `insufficient_evidence` outcomes. The interpretation cannot say why a register is empty. Those outcomes stay in the opportunity presentation (section 6), outside the interpretation.

## 8. Regenerating

See the READMEs in [`tools/p5b_report`](tools/p5b_report/README.md) and [`tools/p5c_optimization`](tools/p5c_optimization/README.md). Evidence files stay out of Git.
