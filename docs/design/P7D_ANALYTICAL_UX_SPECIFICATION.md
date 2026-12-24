# P7D analytical UX specification

P7D-CL · Claude Code · branch `frontend/p7d-reports-opportunities` from verified develop `3f7a369bd62e6a2b375269cbf1a85ea52f67953a` (includes the P7C technical integration `bdf4927`).

**Update 2026-12-23.** The owner accepted this baseline (P7D-D1). The branch is reconciled with develop `27d49d4`, which adds P8B's `advisory:inquiry` and `advisory:received` routes and changes none of the routes below. Backend requests B-01–B-16 are authorized; the [dependency matrix](P7D_BACKEND_HANDOFF.md#contract-dependency-matrix-stage-a) tracks them.

This is the WP1 plan, written before implementation. It is the reference for the analytical journey, the mode boundaries and the page and component plan. The report document itself is specified separately in the [report presentation specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md). Gaps that need Codex are in the [backend handoff](P7D_BACKEND_HANDOFF.md).

## 1. Inventory

Everything below was read from the code at the baseline SHA. No route, view, form, model, setting or status code is changed by P7D.

### 1.1 Routes, templates and contexts

| Route (namespace:name) | Methods | Template the view names | Context the view supplies | Access |
|---|---|---|---|---|
| `ingestion:version` (ready) | GET/HEAD | `p5a_ingestion/version.html` (P7C override) | H05 `analysis_available`, `analysis_start_url` | Owner; real environments |
| `analytics:history` | GET/HEAD | `p5b/history.html` | `workspace`, `runs` (Page 25, `?page`), `versions` (Page 25 of READY versions, `?versions`) | `private`: local/test only, verified owner |
| `analytics:start` | GET/HEAD, POST | `p5b/start.html` | `workspace`, `version` (DatasetVersion), `form` (RunForm, one required `confirm` checkbox). 400 on an invalid POST. GET calls `services.snapshot(version)`, which only builds an in-memory dict and raises 404 when the version is ineligible | `private` |
| `analytics:detail` | GET/HEAD | `p5b/detail.html` | `workspace`, `run` (state, failure_code, context), `metrics` (evidence scalars, complete only), `limitations`. **Commercial sandbox:** JSON `{analysis, state}` until complete, then 302 to `commerce:offer` (JSON) | `private` |
| `optimization:history` | GET/HEAD | `p5c/history.html` | `jobs` (Page 20), `analyses` (Page 20) | `private` |
| `optimization:readiness` | POST | redirect | — | `private` |
| `optimization:create` | GET/POST | `p5c/create.html` | `analysis`, `form` (ScenarioForm: `configuration` JSON textarea, hidden `revision`, `confirm`), `review` flag. Two-step: `action=review`, then `action=submit` with the signed revision | `private` |
| `optimization:detail` | GET/HEAD | `p5c/detail.html` | `job`, `evidence` (raw execution evidence), `input_json`, `groups` (Page 20 of raw screening groups) | `private` |
| `opportunities:history` | GET/HEAD | `p5d/history.html` | `jobs`, `analyses` (Pages of 20) | `private` |
| `opportunities:start` | GET/POST | `p5d/start.html` | `analysis`, `form` (GenerateForm: `executions`, `terms`, `service`, `dependency` in basis points) | `private` |
| `opportunities:detail` | GET/HEAD | `p5d/detail.html` | `job`, `items` (Page 20 of findings with overlaid review `status`) | `private` |
| `opportunities:finding` | GET/HEAD | `p5d/finding.html` | `job`, `item` (raw finding), `status`, `events` (20), `form` (ReviewForm) | `private` |
| `opportunities:review` | POST | redirect, 400 re-render | as finding | `private` |
| `interpretation:*` | GET/POST | `p6a/*.html` | raw facts with the private source map | `private`; P7D does **not** restyle or copy it (privacy, see §6) |
| `reports:history` | GET/HEAD | `p6b/history.html` (P7B override) | `reports`, `analyses` (empty in commercial sandbox) | `private` |
| `reports:generate` | GET/POST | `p6b/generate.html` | `analysis`, `form` (GenerateForm: `kind`, and when advanced is allowed `executions`, `generation`, `interpretation`) | `private` |
| `reports:detail` | GET/HEAD | `p6b/detail.html` | `workspace`, `document` (report-1 snapshot), `report_id`, `download` (true for advanced) | `private` plus `require_access`; re-authorizes pins |
| `reports:download` | GET/HEAD | PDF attachment, 503 text on renderer error | — | `private` plus `require_access(ADVANCED)` |
| `commerce:*` | JSON | none (P8C) | see [P8A handoff](../contracts/P8A_FRONTEND_HANDOFF.md) | `COMMERCE_SANDBOX` and local/test |

### 1.2 Feature gates

| Gate | Source | Effect on P7D |
|---|---|---|
| `private_tools_available()` | `ENVIRONMENT in ("local", "test")` | Every analytical, optimization, opportunity, interpretation and report route is 404 elsewhere |
| `commerce.services.enabled()` | `COMMERCE_SANDBOX` and local/test | Analytics detail becomes JSON and redirects to the JSON offer; report history hides the analyses list; navigation hides raw analytical and opportunity links |
| `require_access(DIAGNOSTIC)` | private tools | Diagnostic reports |
| `require_access(ADVANCED)` | private tools and (commerce sandbox or `REPORTS_VERIFY_ADVANCED=1`) | Advanced reports and the PDF |
| `app_features` (context processor) | `analytics`, `reports`, `opportunities` | Navigation only. A flag shows a link; it never grants access |

### 1.3 Report kinds

| Kind | Title in the document | PDF | Interpretation | Optional evidence |
|---|---|---|---|---|
| `diagnostic` | Freight diagnostic | No | None (database constraint) | None; one "Opportunity preview" next step |
| `advanced` | Advanced freight report | Yes, `reports:download` | Pinned completed interpretation or offline rule-based fallback, with `interpretation_origin` and `interpretation_reason` | Up to four optimization executions, one opportunity generation |

## 2. Capability boundaries

The journey has five distinct surfaces. They must never look alike.

| Surface | Who sees it | What P7D shows |
|---|---|---|
| **Local/test tools** (analytics history, optimization, opportunity review, report generation, interpretation) | Verified owners in local and test environments only | Styled tool pages with a persistent "Local review tool" label. Raw evidence stays behind server rendering; nothing here is a customer product page |
| **Free diagnostic** | Commercial sandbox: one lifetime diagnostic per verified workspace | The authorized diagnostic report. No PDF, no interpretation, no optional evidence. P8C owns the offer and allowance presentation |
| **Advanced authorized report** | Commercial sandbox after verified payment, or local verification with `REPORTS_VERIFY_ADVANCED=1` | The full report-1 document, PDF link, interpretation origin, citations, optimization and opportunity evidence inside the report |
| **Public synthetic sample** | Anyone, noindex | Unchanged in P7D. The P7A page and the `p6b-v2/B` pair keep their identities |
| **Production** | Nobody yet | Every route above is 404. Production commerce and external AI stay disabled |

In commercial mode, opportunities appear **only** inside an authorized advanced report. P7D adds no standalone customer opportunity destination (P8A accepted boundary).

## 3. Journey

```mermaid
flowchart LR
  V[Ready version\ningestion:version] -->|H05 link| S[Preparation\nanalytics:start GET]
  S -->|confirm + CSRF POST| D[Processing\nanalytics:detail]
  D -->|local/test: complete| E[Evidence summary\n+ next tools]
  D -->|commercial: complete| O[Offer JSON\nP8C]
  O --> R[Authorized report\nreports:detail]
  E --> G[Create report\nreports:generate] --> R
  R --> A[Advisory next action\npublic:freight_advisory]
```

1. **Finalized version.** The ready page shows the H05 "Prepare analysis" link only when the server supplies it.
2. **Preparation (WP2).** A confirmation page names the exact dataset, version, records, period, currency, charge basis, readiness and what the data supports. GET creates nothing. One native CSRF form, one required checkbox, one submit button.
3. **Explicit confirmation.** The POST starts or reuses the analysis. An invalid POST re-renders with a 400 and an error summary.
4. **Processing.** Local/test: a styled queued/running page with bounded polling and a manual refresh, and a failed page whose only retry is the same confirmed POST on the preparation page. Commercial sandbox: the backend returns JSON here; a styled page needs backend context (handoff B-01).
5. **Offer or authorized report.** The offer is P8C. Local/test reaches the report through `reports:generate`.
6. **Evidence.** The report renders sections, citations and the evidence appendix from the snapshot only.
7. **Advisory next action.** A quiet link to Freight Advisory at the end of the report. No upsell, no price, no figures.

## 4. Page plan

| Page | Template (project override) | Work package | Notes |
|---|---|---|---|
| Analysis preparation | `templates/p5b/start.html` | WP2 | Replaces the unstyled page. Uses `version` only. Keeps `confirm` and a native POST; the confirm button is the first visible form button (`tests/browser_p7b.py`) |
| Analysis status and evidence summary | `templates/p5b/detail.html` | WP2 | Queued, running, failed, complete. Bounded polling through its own `[data-bz-poll-state][data-bz-poll-url]` hook; the P7C `data-bz-poll` block is untouched |
| Analyses history | `templates/p5b/history.html` | WP2 | Ready versions and runs, two pagers |
| Report | `templates/p6b/detail.html` | WP3 | Shared report components. Must also render with only `document` and `workspace` (P6B test) |
| Create report | `templates/p6b/generate.html` | WP3 | Local/test; kind choice and optional evidence as delivered by the form |
| Optimization history, create, detail | `templates/p5c/*.html` | WP5 | The guided form (`guided.html`) is the main entry; the JSON form remains for exact input. Review, then submit |
| Opportunity history, start, detail, finding | `templates/p5d/*.html` | WP6 | Classification, priority, strength, effort, scope, coverage, assumptions, validation, overlap, review status apart from outcome |

Project templates win over app templates (`DIRS` before `APP_DIRS`), so each page is overridden one by one and extends `layouts/app.html`. The app `base.html` files are not overridden: the app templates fill `{% block content %}`, which in the app layout is the whole shell.

## 5. Component plan

New components live under `templates/components/analysis/`, `templates/components/report/`, `templates/components/optimization/` and `templates/components/opportunity/`. Styles go in `static/css/pages/analysis.css`, loaded by these pages only. All components are catalogued in the [component catalog](COMPONENT_CATALOG.md#p7d-analytical-and-report-components).

| Component | Consumes | Notes |
|---|---|---|
| `analysis/tool_banner` | nothing | "Local review tool" label for local/test tool pages |
| `analysis/version_facts` | `version` | Dataset, version, records, period, currency, charge basis, source label |
| `analysis/run_state` | `state`, label | Queued, running, complete, failed chip |
| `analysis/run_failure` | `failure_code` | Safe message map; unknown codes get a generic message; the raw code is never shown |
| `analysis/processing` | poll URL, state | Spinner, polite status region, bounded polling, manual refresh |
| `report/identity` | `document` | Kind, title, period and currency, scope, dataset version, provenance |
| `report/origin` | `interpretation_origin`, `interpretation_reason` | Origin chip and the mapped customer explanation |
| `report/contents` | `document.sections` | Numbered section navigation |
| `report/section` | section, its entries and their citations | Escaped lines; anchors from `entry.ref` verbatim; F-number links to `#{{ target }}` with spelled-out accessible names and a script-revealed link back to the citing entry |
| `report/unavailable` | state | Unavailable, empty, partial and failed report states |
| `report/dashboard`, `report/kpi_grid`, `report/compare_table`, `report/bar_chart`, `report/opportunity_register` | `presentation` (presentation-1) | Live. Backend display text only; absent on earlier reports |
| `optimization/outcome`, `optimization/wizard_steps` | `outcome`, server `review` flag | Live. Proof status spelled out; steps reflect the server's review flag only |
| `optimization/attribute`, `attribute_value`, `field`, `group_carriers`, `group_pager`, `lane_name`, `percent`, `review_summary`, `case_return` | guided scenario context, `case_navigation` | Live in `p5c/guided.html`. Readable lanes, 10/20/30 server pager, ordinary percentages, saved draft, review, confirmation, exact case return |
| `opportunity/finding_card`, `classification`, `classification_note`, `basis`, `priority`, `strength`, `effort`, `review_status`, `rule_outcome` | finding dict, review status, rule outcome | As delivered; amounts shown with currency and basis, never summed. Overlap is rendered on the finding page from `overlap` ids |

## 6. Rules carried into every page

- **No calculation in the frontend.** No sums, shares, conversions or rounding. Values render as delivered.
- **No string parsing.** Report lines are display text. Charts and comparison tables read the structured projection.
- **Access is the server's.** Nothing is hidden with CSS to restrict access, and nothing is inferred from browser state. A link appears only when its route is the server's to give.
- **Private data stays private.** The P6A detail page prints the private source map; P7D does not restyle or copy it. Optimization and opportunity tool pages do not print raw dictionaries.
- **Escaping.** Every value is auto-escaped text. No `safe`, no AI HTML.
- **Three different absences.** Missing optional evidence, insufficient evidence and zero findings each keep their own copy.
- **Signed values** keep their sign; zero and adverse differences stay visible.
- **No annualization, no portfolio total, no realized savings.**

## 7. States

| State | Where | Treatment |
|---|---|---|
| Empty | histories, zero findings | Plain explanation and the next real action |
| Loading/processing | analysis, optimization, opportunity runs | Spinner, polite live region, bounded polling (12 × 5 s), manual refresh link |
| Validation (400) | preparation, generate, optimization, opportunity forms | Error summary with `role="alert"` and field errors |
| Partial | coverage lines as delivered | Coverage text stays beside the value |
| Failure | runs, PDF 503 | Mapped message, the only retry is the backend's confirmed POST |
| Insufficient data | measures | "Insufficient evidence" exactly as delivered |
| Access denied | all | The server's 404; P7D adds no client-side gate |
| Payment restriction | commercial | P8C |

## 8. Design quality (WP7)

- Hierarchy: page header, tool banner, cards; report uses a sticky contents rail on wide screens and a disclosure on narrow ones.
- Responsive: no horizontal page scroll at 375 px; long labels wrap (`overflow-wrap:anywhere`).
- Print: the report hides the app shell, contents rail and buttons, prints every section and the evidence appendix, and keeps citation labels.
- Keyboard and focus: native links, buttons and disclosures; anchors are focus targets (`tabindex="-1"`); visible focus ring from `base.css`.
- Progressive enhancement: every journey works with scripts off; polling and "back to reference" are additive.
- Reduced motion: P7D adds no animation; `base.css` already makes scrolling instant and animations near-instant under `prefers-reduced-motion`.
- Anchors clear the 66 px sticky top bar (`scroll-margin-top`), and the contents rail sticks below it.
