# Decision register

## P7D Stage B reconciliation under the recorded D1–D12 and G01–G06 approvals

The pre-release renderer audit found internal synthetic pdf-2 review outputs and no retained delivery pinned to that version in the audited V2 resources. Stage B therefore refined pdf-2 and archived its predecessor. The published sample remains the approved p6b-v2/B pair. Both feature freezes continue. Final P7D acceptance has not been recorded.

**Proposed, awaiting owner decision.** An evidence-linked deterministic Key Findings panel could supplement the existing executive dashboard. New period/entity metadata (C6) and changes to cross-generation tie ordering (C8) need separate approval. The latter can affect selection at the presentation cap. [Scope and dispositions](docs/architecture/P7D_FINAL_ACCEPTANCE_REPORT.md)

## P8B closed after integrated verification

PR #13 integrated the accepted advisory backend at `65c6ca5a00f40bdc9c325b5ec85947d35c2d76da`. All 497 PostgreSQL tests and the worker smoke passed on develop. P8C owns presentation. P9/P10 retain the production prerequisites, including support-managed consent withdrawal. Both feature freezes remain active. [P8B closeout](docs/architecture/P8B_CLOSEOUT_REPORT.md)

Approved means explicitly directed by the owner. Proposed means not yet authorized for implementation. Record changes as new entries referencing superseded decisions.

| ID | Status | Decision | Rationale / follow-up |
|---|---|---|---|
| D-001 | Approved | Greenfield V2 frontend and backend; preserve operational V1 | Avoid disruption and inherited debt |
| D-002 | Approved | Codex backend/deployment; Claude Code frontend | Separate responsibilities and coordinate contracts |
| D-003 | Approved | Test V2 on same VPS under temporary domain, then switch after approval | Capacity and isolation assessment required before deployment |
| D-004 | Owner-reported | main and docs/p0-knowledge-extraction branches established | Verify local and remote state |
| D-005 | Approved | P0 read-only extraction with WP1 review and final approval gate | Owner directed WP1 only and expressly requires approval before WP2. AGENTS.md requires approval before P1. |
| D-006 | Proposed | Django modular monolith, Bootstrap 5, PostgreSQL, Redis, Celery | Confirm in P2 |
| D-007 | Superseded | Organization-based accounts and structured opportunity intelligence | D-017 establishes a single-owner workspace and a basic evidence-based opportunity register. |
| D-008 | Proposed | v2.bizanalytic.com staging address | Owner to confirm temporary domain |
| D-009 | Proposed | develop integration branch and phase-specific branches | Confirm before parallel implementation |
| D-010 | Partially resolved | Pricing, entitlements, canonical data schema, analytics methods | D-017 sets product boundaries. Exact pricing and allowance values, schema and detailed methods belong to later phases. |
| D-011 | Open | Migration scope, VPS resources, billing and email isolation | Require evidence and later deployment authorization |
| D-012 | Approved | Consolidate WP1 and WP2 and conclude P0 with a greenfield product handoff | Owner direction in P0-C-FINAL supersedes D-005's work-package sequence. The P1 owner approval gate remains. |
| D-013 | Approved | Close P0 and record the approved documentation in a local commit | The owner approved the final P0 package and placed P1 on hold pending separate authorization. |
| D-014 | Approved | Prepare the P1-S product requirements and scope package | The attached owner brief authorizes documentation. P1 product approval and P2 authorization are separate. |
| D-015 | Superseded | Shipper-first LogiFlex with a free diagnostic, one-time advanced report and two scoped advisory offerings | D-017 records the final owner-approved launch scope and related decisions. |
| D-016 | Approved | Close P1 and record the approved requirements package in a local commit | The owner approved the package. Individual open decisions and P2 authorization remain separate. |
| D-017 | Approved | Close P1 and adopt product decisions PD-01–PD-11, including the modifications to PD-02 and PD-06 | P1-S-FINAL is the explicit owner approval. See the [approved decision register](docs/product/OWNER_DECISIONS.md). |
| D-018 | Approved with conditions | Authorize P2 after Git integration and creation of the appropriate implementation branch | P1-S-FINAL supplies phase authorization. A documentation commit, push or merge requires separate authorization. |

### P2-C · 2026-12-07

| ID | Status | Decision and alternative | Consequence |
|---|---|---|---|
| D-019 | Owner authorized implementation | D-018 conditions met. P1 closeout is integrated into develop and the existing backend/p2-foundation branch. | D-025 records P2 acceptance and the P3/P4 start conditions. |
| D-020 | Implemented for review | Refine D-006 with Python 3.12, Django 5.2 LTS, Psycopg 3, PostgreSQL, Celery/Redis and uv.lock. Two apps share one deployable project. | Avoid distributed services and overlapping dependency files. Use Django templates with Bootstrap 5 in P3. |
| D-021 | Implemented for review | AbstractUser, canonical lowercase email in place of username, Django auth and BigAutoField keys. | One sign-in identifier. Database enforces uniqueness. IDs convey no privileges. Review international email handling in P4. |
| D-022 | Design for review | Apply PD-03 through shared tables scoped by workspace. Defer memberships and avoid per-tenant schemas. | P4 must enforce ownership in queries, tasks, files and admin. See [ownership](docs/architecture/DATA_OWNERSHIP.md). |
| D-023 | Implemented for review | Private filesystem storage with no public URLs, JSON-only jobs, one broker queue, liveness only. | Validate deployment isolation, HSTS scope, worker capacity and dependency monitoring before staging. |
| D-024 | Owner authorized and locally verified | P2-C-PYTHON-UPGRADE replaces the Python 3.12 portion of D-020. Move the 3.12.0 baseline to standard CPython 3.13.18 for the approved runtime series and its security fixes. Pin the exact patch in `.python-version` for local development and CI. | uv 0.13.13 supplies the managed build. All locked package versions were retained and all 22 tests passed with PostgreSQL, including deployment settings checks. Real Redis delivery, local HTTP and actionlint passed. |
| D-025 | Approved | P2-C-FINAL accepts and closes P2. All reported local acceptance checks passed. The owner authorizes P3 and P4 after successful Git integration and required GitHub Actions verification on `develop`. | Remote verification of the integrated baseline is pending. Production-specific verification is deferred to P9/P10. Codex and Claude Code will use separate Git worktrees with [frontend/backend integration contract v1](docs/contracts/FRONTEND_BACKEND_CONTRACT.md) as their shared baseline. |

For deployment, provision the same pinned patch in the dedicated V2 environment and rehearse the locked install, migrations, web and worker checks on the target OS during P10. Track CPython security releases. For each approved patch update, change `.python-version`, confirm managed build availability and lock compatibility, and rerun the foundation suite and target-platform checks before promotion. A change of Python minor series requires a separate compatibility review.

### P4-C · 2026-12-07

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D-026 | Owner confirmed | Keep the integrated CPython 3.13.18 baseline for P4. | D-024 runtime and dependency lock remain in force. |
| D-027 | Implemented for review | Confirm a signed, expiring signup link with the registration password. Rotate links on resend and provision the single private workspace in the verification transaction. | Django continues to hash passwords and drive reset and session logic. PostgreSQL enforces one workspace per owner. |
| D-028 | Implemented for review | Use PostgreSQL identity attempt counters, local email after commit, scoped private storage and permissioned support actions. Require password confirmation for closure and retain related records. | P9/P10 validate proxy and mail operations. Retention, unverified support recovery and email changes remain open. See the [P4 contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md). |
| D-029 | Approved | P4-C-FINAL accepts P4 and the accounts/workspace contract. The accepted evidence includes CPython 3.13.18, Django 5.2.20, 39 passing tests, PostgreSQL migrations and actual Redis/Celery worker execution. | Integrate P4 into `develop` after hosted CI passes. P5A is authorized after integration and CI and starts with the P5A-C prompt. P3 continues independently. Production email, proxy configuration and operational maintenance go to P9/P10. Retention and deletion policy await approval during launch preparation. |

### P5A-C · 2026-12-07

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D-030 | Approved under D-033 | Use relational `shipment-v1`, a private workspace source and an immutable finalized version. Freeze currency for a dataset at first finalization. Require explicit grain, payer, period, mapping and semantic confirmations. | New source or reprocessing creates a draft version. Exclude every member of a duplicate ID group pending explicit partial acceptance and block mixed-currency sources. See the [canonical contract](docs/contracts/CANONICAL_SHIPMENT_SCHEMA.md). |
| D-031 | Approved under D-033 | Keep reported, inclusive total, base and separate freight charge values distinct. Do not sum components or infer FX. Retain negative adjustments and exclude them from gross charge metrics. Confirmed inclusive charges establish all-in eligibility. Unknown, exclusive and component-only amounts lack all-in eligibility. | P5B consumes eligible observations, publishes coverage and discloses adjustments separately. Gross observed charges must be labeled distinctly from net expenditure. |
| D-032 | Approved under D-033 | Use the standard CSV parser, openpyxl and defusedxml for bounded workbook ingestion. Validate via the existing Celery/Redis worker with PostgreSQL locking and persisted job identifiers. | No numerical analytics, optimization or UI redesign was introduced. File limits are accepted provisionally until P9/P10 capacity testing. Retention remains open. |
| D-033 | Approved | P5A-C-FINAL accepts `shipment-v1`, the current currency set and canonical units, immutable finalized versions, explicit acceptance of duplicate exclusions and the strict directed lane eligibility rule. The owner accepts all 69 local tests, PostgreSQL migrations and real Redis/Celery processing. | P5B is authorized after integration into `develop` and successful hosted CI. Begin implementation with the P5B-C prompt. P3 continues independently. |

### P5B-C · 2026-12-07

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D-034 | Owner authorized implementation | P5A passed [integration CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47852428827) at `2a730ab`. P5B-C authorizes local deterministic analytics. | Preserve D-033 and the separate frontend worktree. Owner review precedes publication or P5C. |
| D-035 | Approved under D-037 | Use versioned Decimal metrics, matched exposure sums, identified shipment concentration, exact peer groups, separate IQR and MAD rules and adjacent shipment months. | Use [metrics-1](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md) with provisional screening thresholds and detail limits. Gross omits signed adjustments. No net, tariff or causal claims. |
| D-036 | Approved under D-037 | Pin one immutable completed JSONB snapshot per request signature. Use the existing Redis worker and local/test-only HTML views. | Reuse identical requests and retry stale work with new attempt IDs. Preserve [evidence](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) for later authorized consumers. Defer production access to entitlement integration. |
| D-037 | Approved | P5B-C-FINAL accepts metrics-1, evidence-1 and analytics interface v1, including financial semantics, weighted aggregation and exact peer matching. The owner accepted 101 tests including 69 regressions, PostgreSQL migrations, database protection of completed evidence and real Redis/Celery execution without added dependencies. | Evaluate provisional IQR/MAD screening coverage in the pilot. Label shipment-based HHI explicitly. Expenditure-based HHI remains a possible enhancement. Completion rate does not measure carrier failure. |
| D-038 | Approved boundaries | Keep the current grouped limits provisionally. Compare months only within one immutable version and withhold contract differences without commercial equivalence. | Address commercially prioritized top-N projections before final report release. P5C requires complete inputs and independently confirmed operational feasibility. Production analytics remains disabled pending approved reporting and entitlement integration. |

### P5C-C · 2026-12-07

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D-039 | Owner authorized implementation | P5C-C follows approved P5B integration at `4065611` with passing hosted CI. | Work stays local on the backend branch pending review. |
| D-040 | Approved under D-042 | Use [allocation-1](docs/contracts/OPTIMIZATION_MODEL_SPECIFICATION.md), PuLP 3.3.2 and bundled CBC 2.10.3, exact integer cost scaling and independent constraint verification. | Review bounded sizes, four-place cost precision, service basis points and binary maintenance before release. |
| D-041 | Approved under D-042 | Use complete exact P5B cohorts, confirmed [scenarios](docs/contracts/OPTIMIZATION_SCENARIO_CONTRACT.md), offline independent review references and immutable [evidence](docs/contracts/OPTIMIZATION_EVIDENCE_CONTRACT.md). | User confirmation supports conditional modeling. P5D and P6 must preserve scope, feasibility and proof status. Production access remains disabled. |
| D-042 | Approved | P5C-C-FINAL approves allocation-1, scenario-1, optimization-1 and the optimization interface. Accept integer allocations, independent verification, four-decimal rates, exact peer matching and 144 passing tests with 101 regressions and 43 new tests. PostgreSQL migrations and actual CBC, Redis and Celery passed. | PuLP 3.3.2, CBC 2.10.3 and resource limits are provisional. Linux CI, solver maintenance, licensing and deployment verification remain release requirements. Evaluate cohort coverage in the pilot and hard worker interruption recovery in P9/P10. |
| D-043 | Approved boundaries | Level 2 is the normal self-service capability. Level 3 requires independently documented operational evidence. JSON entry is temporary. P7D must deliver a guided scenario configuration wizard. | Exclude transition costs unless separately supported. Preserve unknown implementation costs as unknown. Conditional differences never establish realized savings. Production access stays disabled pending approved reporting and entitlement integration. |
| D-049 | Approved under P5D-C-FINAL | Adopt [rules-1 and thresholds-1](docs/contracts/OPPORTUNITY_RULE_REGISTRY.md), including optional model input and explicit customer targets. | Validate the three-observation and 80% coverage defaults, sparse peer behavior and resource limits during pilots. |
| D-050 | Approved under P5D-C-FINAL | Use [opportunity-evidence-1](docs/contracts/OPPORTUNITY_EVIDENCE_CONTRACT.md) and [ordinal priorities](docs/contracts/OPPORTUNITY_PRIORITIZATION_SPECIFICATION.md). | Require documented matching costs for conditional net, preserve signed results and keep portfolio totals unavailable. Confirm the internal evidence review process before release. |
| D-051 | Approved under P5D-C-FINAL | Keep [review events and private interfaces](docs/contracts/OPPORTUNITY_INTERFACE_CONTRACT.md) separate from completed evidence. | No production exposure before reporting and entitlement integration. Verify operational recovery and capacity in P9/P10. |
| D-052 | Approved, effective after successful P5D integration | Freeze initial-release capabilities in P5A Data Intelligence, P5B Deterministic Analytics, P5C Mathematical Optimization and P5D Opportunity Intelligence. | Allow material correctness and security fixes, integration adapters, approved presentation projections, and release-blocking performance and reliability fixes. Require explicit owner approval for any new analytical rule, metric, optimization model or financial methodology. |
| D-053 | Approved future requirements | P7D uses the backend scenario-1 adapter and existing validator, exact Decimal conversion, readable labels with canonical IDs, backend quote/contract/hypothesis choices, server-side 10/20/30 pagination with default ten and private drafts, and exact authorized optimization case navigation. | [Coordination details](HANDOFF.md#2026-12-08--p5cp5d-contract-answers-for-claude-code-and-the-owner). Implementation belongs to P7D. |
| D-054 | Approved P5D closeout | Accept all ten rules, opportunities-1, opportunity-evidence-1, rules-1, thresholds-1, ordinal prioritization and private opportunity interface v1. Accept 172 local tests, PostgreSQL protection, actual Redis/Celery and immutable execution/case references. | Preserve methodological boundaries from D-049 through D-051. Hosted verification, integration and production qualification remain separate. [Deferred work](docs/architecture/P5D_COMPLETION_REPORT.md#owner-acceptance-and-release-boundaries). |

### P3-CL-FINAL · 2026-12-08

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D-044 | Approved | P3-CL-FINAL accepts the P3 design system and reusable components, the seventeen prototype pages, the revised homepage art direction, the hybrid pricing architecture, the approved motion and compact pricing cards, and the accessibility improvements. It also accepts the P4 identity and workspace alignment, the P5A ingestion alignment, and the P5B report prototype built from actual engine output on synthetic data. The accepted report covers seven run states, metric-specific coverage and unavailable states, separate charge components and negative adjustments, shipment-based HHI, separate completion and on-time performance, and evidence-based screening. | The documented limitations stay in force. Acceptance is not production readiness or WCAG certification. The P5C allocation prototype (`d5e4dac`) is a limited design checkpoint outside this list; P7D owns the production wizard. See the [P3 completion report](docs/design/P3_COMPLETION_REPORT.md). |
| D-045 | Approved boundaries | `docs/design/tools/p5b_report/` stays a development utility. It may consume approved backend evidence and format synthetic report prototypes. It must never become an independent analytics engine. | Codex owns analytical calculations, evidence assembly, production report generation, PDF generation services, report persistence, and authorization and entitlements. Claude owns report presentation, reusable HTML components, visual hierarchy, charts, responsive layouts, print styles and accessibility. See the [report prototype specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md). |
| D-046 | Approved | Adopt the frontend metric display labels provisionally, subject to backend semantic confirmation. Advanced reports may include grouped detail, statistical findings and supported monthly comparisons. Authorized workspace owners may see source row references from their own uploaded files. | Private provenance must never appear in public reports or in unnecessary external AI inputs. Codex owns commercially prioritized top-N projections; Claude owns their presentation and truncation disclosure. |
| D-047 | Approved | Actual synthetic analytical evidence progressively replaces older illustrative financial figures. Unsupported savings and annualized claims must not appear on production public pages. Free and advanced reports share reusable presentation components but consume separate server-authorized evidence projections. The public sample report needs a dedicated public layout. | P7A delivers consistent synthetic financial examples and the public sample report layout. The dashboard and opportunities prototypes keep labelled pre-contract figures until P7B and P5D/P7D replace them. |
| D-048 | Approved boundaries | Claude may restyle app-local backend templates during explicitly authorized integration phases, preserving routes, fields and business logic. Avoid unnecessary context processors. | Final prices, allowances, refund terms and advisory engagement terms remain deferred to P8. |

### P6A owner-approved decisions

| ID | Status | Decision | Rationale and release gate |
|---|---|---|---|
| D-055 | Approved under P6A-C-FINAL | Adopt facts-1 and projection-1 with opaque citations, full-population exposure ranking and private label resolution. | Review context coverage, sensitive aggregates and small cohorts. [Projection](docs/contracts/AI_EVIDENCE_PROJECTION_CONTRACT.md) |
| D-056 | Approved under P6A-C-FINAL | Use consulting-1, interpretation-1 and claims-1 with a bounded focus and lens per section, backend-rendered values and validated fallback. | Human review of relevance, actionability and uncertainty precedes release. [Validation](docs/contracts/AI_CLAIM_VALIDATION_SPECIFICATION.md) |
| D-057 | Approved under P6A-C-FINAL | Keep external operation disabled by default and evaluate the OpenAI Responses adapter under a single-attempt policy. | Approve model, pricing, privacy, vendor retention and operating budgets before any live trials. [Provider policy](docs/contracts/AI_PROVIDER_AND_COST_POLICY.md) |

### P6B decisions for owner review

| ID | Status | Decision | Rationale and release gate |
|---|---|---|---|
| D-058 | Owner-approved under P6B-C-FINAL | Adopt report-1 with immutable workspace-scoped diagnostic and advanced snapshots and a shared web/PDF presentation. | Proposal includes bounded diagnostic and advanced products under PD-02/06/07, pinned optional sources, distinct anchor namespaces, immutable earlier revisions and offline fallback. P8 would own entitlement-aware interpretation orchestration and controlled regeneration. [Commercial matrix](docs/contracts/REPORT_GENERATION_CONTRACT.md) |
| D-059 | Owner-approved under P6B-C-FINAL | Use ReportLab pdf-1 for private, on-demand advanced PDF attachments. | Proposal keeps synchronous in-memory rendering and a recoverable busy/error response. Validate fonts, tagging and concurrent deployment load before production. Separately request owner approval to release the versioned static synthetic JSON/PDF pair for P7A and for P7D visual refinement. [Sample publication boundary](docs/samples/p6b-v1/README.md) |

### P7A owner acceptance · 2026-12-12 (permanent IDs pending)

The owner approved these ten decisions under P7A-CL-CHECKPOINT after reviewing the [P7A completion report](docs/design/P7A_COMPLETION_REPORT.md), the [specification](docs/design/PUBLIC_WEBSITE_SPECIFICATION.md), the [route contract](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md) and the handoff. Codex's `backend/p6b-report-generation` branch may hold decision IDs that are not yet published, so no permanent `D-0xx` IDs are allocated here. The labels P7A-D1 to P7A-D10 are provisional; Codex and Claude reconcile them to permanent IDs at integration. Status: **frontend owner-approved, backend integration pending**. This is conditional acceptance, and P7A is not closed.

| Label | Status | Decision | Consequence and follow-up |
|---|---|---|---|
| P7A-D1 | Approved | Accept the completed P7A frontend implementation. | Conditional on backend integration and a browser re-check on real routes. |
| P7A-D2 | Approved | Approve the public routing contract. | Codex builds the adapter against the published frontend commit. |
| P7A-D3 | Approved | Public pages share `layouts/public.html`, separate from the workspace shell. Links resolve with `{% url ... as %}`, so unrouted pages are omitted, not linked. | — |
| P7A-D4 | Approved | Indexing architecture: off by default, explicit HTTPS canonical origin in production, `X-Robots-Tag: noindex` outside production, and sitemap exclusion of unpublished articles, the pending sample and pending legal pages. | Codex implements. Staging access protection is a P10 requirement. `robots.txt` is not an authorization or privacy mechanism. |
| P7A-D5 | Approved | The blog uses a lightweight in-code registry with template bodies. No CMS and no stored HTML. | Codex chooses the registry location. Each article needs owner approval to publish. |
| P7A-D6 | Approved | Advisory CTAs fall back to Contact until P8B adds `advisory:inquiry`. | The CTAs switch automatically once the route resolves. |
| P7A-D7 | Approved | CSS-only progressive enhancement: content and navigation never wait for JavaScript. | — |
| P7A-D8 | Approved | Provisional pricing wording: "$49 one-time purchase" replaces "$49 per dataset". The visible Provisional label stays. | Entitlement unit, free allowance, refunds, regeneration rights and dataset-version billing remain P8A decisions. |
| P7A-D9 | Approved | The public sample must use the canonical P6B sanitized synthetic sample. | The pending state stays until then. No alternative sample evidence. |
| P7A-D10 | Approved | Controlled Git publication: commit and push `frontend/p7a-public-website`, and verify hosted CI. | No merge into `develop` or `main` at this checkpoint. |

### D-012 · Revised P0 strategy

Use V1 as a read-only source of functional, commercial and analytical knowledge. Preserve prior evidence. End exhaustive legacy investigation and exclude legacy remediation. Design and implement V2 independently. Validate new V2 functionality against approved requirements and independent evidence. Detailed architecture belongs to P2, analytical design and validation to P5, AI and reporting validation to P6, and migration planning to P11. See the [approved completion report](docs/p0-discovery/final/P0_COMPLETION_REPORT.md) and the [open launch policies](docs/p0-discovery/final/08_OWNER_DECISIONS.md).

## New decision template
ID / date / status / owner approval reference:

Context and evidence:

Options and trade-offs:

Decision or recommendation:

Consequences, affected contracts and follow-up:

Supersedes:

## P6B final owner acceptance

P6B-C-FINAL confirms the following earlier P6B decisions and records final acceptance. The phase-local labels belong to P6B. D-058 and D-059 retain their permanent register entries.

| Earlier decision | Binding requirement | Final decision | Owner acceptance |
|---|---|---|---|
| P6B-D1 | Retain the reports application and immutable report-1 architecture | P6B-F1 | Accept D-058 report versioning |
| P6B-D2 | Use ReportLab provisionally | P6B-F2 | Accept D-059 ReportLab implementation |
| P6B-D3 | Verify server-side free and advanced separation | P6B-F3 | Accept server-side commercial feature separation |
| P6B-D4 | Clarify advanced orchestration with external AI disabled | P6B-F4 | Accept financial integrity and evidence selection |
| P6B-D5 | Create two reproducible synthetic datasets | P6B-F5 | Accept provisional resource safeguards |
| P6B-D6 | Generate a sanitized canonical public sample | P6B-F6 | Accept the reported 230 passing local regressions |
| P6B-D7 | Retain PDF functionality and defer commercial design to P7D | P6B-F7 | Accept the exact Dataset B JSON/PDF pair for P7A |
| P6B-D8 | Verify financial integrity, top-N selection, privacy and citations | P6B-F8 | Approve the P7D commercial refinement objectives |
| P6B-D9 | Retain synchronous PDF rendering provisionally | P6B-F9 | Authorize the Commercial Report Feature Freeze upon successful integrated CI |
| P6B-D10 | Defer payment, final entitlements and controlled regeneration to P8/P9 | P6B-F10 | Authorize controlled P6B Git publication and integration |

The freeze covers immutable report-1 and presentation revision 2, product boundaries, financial evidence semantics, evidence selection and traceability, exact source relationships, canonical sample version and identity, and web/PDF evidence consistency. Permitted subsequent work includes material correctness and security fixes, approved integration adapters, P7D presentation, P8 entitlements, approved controlled regeneration and P9/P10 performance, accessibility and release verification. New revisions preserve historical reports. Production access, deployment, public indexing and external AI require separate authorization.

The Commercial Report Feature Freeze is active. Hosted Foundation CI passed on the integrated develop revision `c3a20d9a78baf8841cf7de40c429358e1e89486a`. [Integration verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059617199)

## P7A backend integration checkpoint

P7A-I-C-FINAL retains P7A-D1 through P7A-D10 and authorizes publishing the combined integration branch for Claude’s review. P6B-F7 identifies the approved static JSON/PDF pair. The numerical presentation candidate requires separate acceptance. The public route and PDF adapter use the F7 bytes. Promotion to develop, publishing articles, activating indexing and production release each remain separate owner decisions. [Routing contract](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md)

## P6B numerical presentation correction

P6B-C-NUMERIC authorizes a local, display-only correction under the existing P6B decisions. Numerical formatting for new reports is implemented at revision 3 and verified against both synthetic datasets. D-058, D-059, D1–D10 and F1–F10 retain their existing approval scope. F7 continues to identify the exact original pair. Supplementary acceptance of the candidate and authorization for Git publication are pending. [Candidate hashes and verification](docs/architecture/P6B_NUMERICAL_PRESENTATION_REPORT.md)

## Supplementary owner approval

F11–F13 approve Numerical Presentation Standard revision 3 and the corrected Dataset B pair. The public release source is `docs/samples/p6b-v2/B/`. The original F7 artifacts are retained under `docs/samples/p6b-v1/B/` for historical verification. Both feature freezes remain active. Earlier review gates above are historical.

## P7A final owner decisions and delivery

The owner approved F11–F13 and P7A-F1–F3 and authorized F4–F6 subject to combined regression, actual-route browser verification and hosted CI. Codex implemented the bounded public template and browser checks under the owner's explicit assignment. The historical F7 pair is retained in `docs/samples/p6b-v1/B/`. New public delivery uses `docs/samples/p6b-v2/B/`. Both feature freezes remain active. Production activation, indexing enablement and subsequent phases remain separate decisions.

### P7B owner acceptance · 2026-12-13 (permanent IDs pending)

The owner approved these twelve decisions under P7B-CL-CHECKPOINT after reviewing the [P7B completion report](docs/design/P7B_COMPLETION_REPORT.md), the [backend handoff](docs/design/P7B_BACKEND_HANDOFF.md) and the screenshots. Codex's P8A work runs concurrently and may allocate decision IDs that are not yet published, so no permanent `D-0xx` IDs are allocated here. The labels P7B-D1 to P7B-D12 are provisional; Codex and Claude reconcile them to permanent IDs at integration. Status: **P7B FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING**. This is conditional frontend acceptance, not P7B closure.

| ID | Status | Decision | Conditions |
|---|---|---|---|
| P7B-D1 | Approved | Accept the P7B visual design and frontend architecture: identity layout, authenticated shell, account lifecycle templates, the decision-ordered dashboard with neutral fallback, and the history components. | Template overrides only; no redesign at integration. |
| P7B-D2 | Approved | Accept the 357 reported local passing tests. | These run through the Django test client, which sends no `Origin`. They do not show that browser form submissions work without the review override (see H0 and P7B-D11). |
| P7B-D3 | Approved | Codex corrects H0 in a security-compatible way (`private_page` referrer policy). | Must keep token-bearing URLs out of cross-origin referrers. |
| P7B-D4 | Approved | H1: feature availability context (`app_features`). | Same gates as the views it describes. |
| P7B-D5 | Approved | H2: dashboard context with separate attention and ready states. | Additive `dashboard.attention` and `dashboard.ready`. P7B-CL-FINAL adjusts the include arguments in `home.html`. |
| P7B-D6 | Approved | H3: report history and notices on the dashboard. | No entitlement inference before P8A. |
| P7B-D7 | Approved | H4 and H5 usability improvements: settings success messages, `workspace` in account views, dataset history status, styled 429. | Dataset status needs a P7B-CL-FINAL template addition. |
| P7B-D8 | Approved | Retain the P3 dashboard prototype as superseded historical evidence, with the unsupported savings figures removed. | Not a production template. |
| P7B-D9 | Approved | Keep `.claude/launch.json` local and uncommitted. | — |
| P7B-D10 | Approved | Claude commits and publishes `frontend/p7b-accounts-dashboard` for hosted CI. | No merge into `develop` or `main`. |
| P7B-D11 | Approved | Require real browser POST regression tests without security overrides. | Backend tests with a real `Origin` and with `Origin: null`; Claude repeats the browser POST flows with the override off once H0 lands. |
| P7B-D12 | Approved | Keep P7B open until backend integration and combined CI pass. | P7C is not authorized by this checkpoint. |

## P7B backend checkpoint

The owner approved the existing P7B-D1 through P7B-D12 records on the frontend branch. This checkpoint implements D3 through D7 and supplies backend browser evidence under D11. D12 keeps P7B open through combined integration and CI. The authoritative identifiers are preserved in Claude's [decision table at the reviewed revision](https://github.com/opencourse2020/bizanalytic-v2/blob/e5858ac82b4d09a3b41869bd65affb4da0686cc4/DECISIONS.md). [Backend checkpoint](docs/architecture/P7B_BACKEND_COMPLETION_REPORT.md)

## P7B supplementary owner decisions · 2026-12-16

| ID | Status | Decision |
|---|---|---|
| P7B-F1 | Approved | Accept H0 and the private-page referrer correction with CSRF enforcement. |
| P7B-F2 | Approved | Accept session-bound verification and token-specific response protection. |
| P7B-F3 | Approved | Accept H1–H5 backend behavior. |
| P7B-F4 | Approved | Approve the workspace dashboard contract. |
| P7B-F5 | Approved | Accept the 338-test local backend result. |
| P7B-F6 | Approved | Accept both actual-browser tests. |
| P7B-F7 | Approved | Accept the bounded dashboard query design. |
| P7B-F8 | Approved | Accept the separate P8A recovery evidence. |
| P7B-F9 | Approved | Defer full HTTPS lifecycle and deployment proxy checks to P9/P10. |
| P7B-F10 | Approved | Authorize backend publication, Git correction and the combined integration branch. |
| P7B-F11 | Approved | Authorize Claude Code to complete frontend reconciliation. |
| P7B-F12 | Approved | Keep P7B open until final owner acceptance and successful integrated CI. |
| P7B-F13 | Approved | Accept the December 16 baseline amendment and Git findings. |
| P7B-F14 | Approved | Integrate the approved frontend head in the correct development sequence and preserve PR 7. |
| P7B-F15 | Approved | Accept 386 passes and two failures as intermediate evidence only. |
| P7B-F16 | Approved | Assign both obsolete expectations and independent dashboard state rendering to Claude Code. |

## P7B final owner decisions

| Decision | Status | Owner instruction |
|---|---|---|
| P7B-A1 | Approved | Accept the reconciled frontend and independent dashboard states. |
| P7B-A2 | Approved | Accept both corrected regression expectations and the added authorization coverage. |
| P7B-A3 | Approved | Accept 422 passing PostgreSQL tests and successful implementation CI. |
| P7B-A4 | Approved | Accept the actual-route scenario matrix and bounded-query verification. |
| P7B-A5 | Approved | Accept the dashboard visual design. |
| P7B-A6 | Approved | Accept H0–H5 functional evidence subject to final browser regression. |
| P7B-A7 | Approved | Accept responsive and accessibility evidence within the documented limits. |
| P7B-A8 | Approved | Defer remaining production and accessibility checks to P9/P10. |
| P7B-A9 | Approved | Authorize controlled integration into develop after successful pre-merge verification. |
| P7B-A10 | Approved | Close P7B only after successful hosted CI on the integrated develop revision. |
| P7B-A11 | Approved | Preserve PR #7, the P8A implementation and both feature freezes. |
| P7B-A12 | Approved | Authorize P7C and P8A resumption after successful closure. |

## P8A commercial policy checkpoint

P8A-C authorizes local commercial infrastructure for the approved free diagnostic and one-time advanced product. The owner reported the United States in response to the merchant-country inquiry. The settlement bank and Stripe approval remain unconfirmed. The implementation uses configurable sandbox terms and pins each purchase to a workspace-owned immutable dataset version. Final price, allowance, currency, regeneration, reversals, duration, retention, tax, invoicing and live activation await explicit decisions. The local implementation and this record confer no new commercial approvals. [Decision checklist](docs/product/P8A_OWNER_DECISIONS.md)

## P8A final owner decisions · 2026-12-16

| Permanent ID | Status | Decision |
|---|---|---|
| D-060 | Approved | Accept P8A-A01–A12 and authorize controlled Git integration after acceptance and passing CI. |
| D-061 | Approved pilot terms and explicit deferrals | Adopt P8A-D01–D15. See the [commercial decision register](docs/product/P8A_OWNER_DECISIONS.md). |
| D-062 | Approved | Adopt P8A-G01–G10 as acceptance and production safeguards. Both feature freezes remain active. |

| Phase ID | Status | Owner disposition |
|---|---|---|
| P8A-A01 | Approved | Accept original implementation recovery and synchronization. |
| P8A-A02 | Approved | Accept the reported 438-test PostgreSQL baseline, subject to final regression. |
| P8A-A03 | Approved | Accept verified-payment architecture. |
| P8A-A04 | Approved | Accept version-specific entitlement architecture. |
| P8A-A05 | Approved | Accept transactional diagnostic consumption. |
| P8A-A06 | Approved | Accept asynchronous fulfillment and retry architecture. |
| P8A-A07 | Approved | Accept immutable report delivery. |
| P8A-A08 | Approved | Accept provisional refund and dispute safeguards. |
| P8A-A09 | Approved | Accept commercial frontend contracts. |
| P8A-A10 | Approved | Preserve both feature freezes. |
| P8A-A11 | Approved | Keep production commerce disabled. |
| P8A-A12 | Approved | Authorize controlled publication and integration subject to passing CI. |
| P8A-G01 | Approved | Verify recovery ancestry and the historical implementation fingerprint. |
| P8A-G02 | Approved | Keep GET and HEAD free from payment obligations, allowance consumption and fulfillment initiation. |
| P8A-G03 | Approved | Enforce entitlements across commercial routes, private reports, PDFs and raw evidence tools. |
| P8A-G04 | Approved | Preserve the canonical sample JSON and PDF byte for byte. |
| P8A-G05 | Approved | Preserve P7B dashboard behavior and independent P7C development. |
| P8A-G06 | Approved | Prevent chargeable AI before payment and keep external AI disabled. |
| P8A-G07 | Approved | Require separate external Stripe sandbox verification before production. |
| P8A-G08 | Approved | Defer production monitoring, scheduled reconciliation, capacity checks and bounded automated recovery to P9/P10. |
| P8A-G09 | Approved | Keep merchant, tax, refund, invoicing and retention requirements as production gates. |
| P8A-G10 | Approved | Require explicit owner authorization for production commerce activation. |

## P7C owner decisions · P7C-CL-FINAL · 2026-12-16

The owner reviewed and accepted the P7C-CL frontend under P7C-CL-FINAL, subject to the approved backend corrections, the shared H10 browser regression and controlled integration after P8A. This register records approvals. It does not mark P7C closed. Implementation status is tracked separately in the table of handoff dispositions below. No permanent `D-0xx` IDs are allocated here, because Codex's P8A records are not yet integrated.

| ID | Status | Decision |
|---|---|---|
| P7C-D1 | Approved | Ingestion journey, stepper and state presentation. |
| P7C-D2 | Approved | Charge-basis radio cards, reprocess disclosure and the coordinated H10 browser selectors. |
| P7C-D3 | Approved | Optimistic concurrency control for mapping submissions (backend, see H09). |
| P7C-D4 | Approved | Implement H01, H02, H03, H05 and H08. |
| P7C-D5 | Approved | Controlled publication and integration, subject to successful verification. P8A integrates first. |
| P7C-G01 | Approved | Preserve both feature freezes, except for the explicitly authorized H09 optimistic concurrency integrity correction. |
| P7C-G02 | Approved | Preserve the P8A implementation, its approved commercial restrictions and the historical record of PR #7. |
| P7C-G03 | Approved | Execute both shared Playwright regression tests without disabling or bypassing security controls. |
| P7C-G04 | Approved | Require successful hosted CI on the exact integration head and successful post-merge hosted CI on develop. |
| P7C-G05 | Approved | Keep production commerce disabled. No production deployment or integration into main is authorized. |

The approvals above are owner directions. They are not evidence that a safeguard has been met. Status of each safeguard on 2026-12-16:

| Safeguard | Status | Evidence |
|---|---|---|
| P7C-G01 | Holding | The P7C checkpoint `9485986` changes no frozen functionality. H09 is not yet implemented. |
| P7C-G02 | Holding | Codex's P8A branch and worktree are untouched. PR #7 history is unchanged. |
| P7C-G03 | **Not met** | `tests/browser_p7b.py` has not been executed, so no result exists yet. |
| P7C-G04 | **Not met** | No integration head exists, so there is no hosted CI on one, and no post-merge develop CI for P7C. |
| P7C-G05 | Holding | No commerce code is on this branch, nothing has been deployed, and `main` is untouched. |

**Status update after synchronization with develop `ad4b4eb` (merge `c11c15c`).** The branch now contains P8A's commerce code from develop, unchanged. G05 still holds: production commerce is disabled, nothing is deployed and `main` is untouched. G02 still holds: all P8A code, migrations, tests and decisions are preserved. G03 and G04 are still not met.

| Handoff | Disposition | Owner | Status on 2026-12-16 |
|---|---|---|---|
| P7C-H01 upload limits | Approved (D4) | Codex context, then Claude templates | Pending backend; frontend fallback in place |
| P7C-H02 styled 413 | Approved (D4); status stays 413 | Codex rendering, then Claude template | Pending backend |
| P7C-H03 `retry_available` | Approved (D4) | Codex context, then Claude templates | Pending backend; frontend fallback in place |
| P7C-H04 choice labels | Deferred to P9 | — | Frontend fallback retained |
| P7C-H05 analysis transition | Approved (D4); no auto-launch or commerce bypass | Codex context, then Claude templates | Pending backend; frontend fallback in place |
| P7C-H06 stale-form reset | Retain existing behaviour | — | No change |
| P7C-H07 capability names | Deferred to P9 | — | Frontend fallback retained |
| P7C-H08 version history metadata | Approved (D4) | Codex context, then Claude templates | Pending backend; page-1 fallback in place |
| P7C-H09 mapping concurrency | Approved narrowly scoped ingestion integrity correction (D3); the only feature-freeze exception | Codex | Pending backend; must not be implemented in JavaScript |
| P7C-H10 shared browser regression | Mandatory before integration | Codex runs; Claude supplied selectors | Selectors in the local checkpoint `9485986`; **not executed** |

Both feature freezes remain active. Production commerce stays disabled.

**Status update after Stage B (2026-12-17).** The frontend consumes Codex's backend `62e9b4c` for H01, H02, H03, H05, H08 and H09, and H06 is retained. H04 and H07 stay deferred to P9. Under D4 and Codex's frontend handoff, H05 replaces the Stage A commercial-mode rule ("no analysis link"): the ready page links to preparation only when the server's `analysis_available` and `analysis_start_url` allow it. G01, G02 and G05 still hold. G03 needs Codex's run of `tests/browser_p7b.py` on the Stage B SHA. G04 needs hosted CI on the integration head and post-merge CI on develop. [Stage B report](docs/design/P7C_CL_FINAL_COMPLETION_REPORT.md)

## P7C implementation record · 2026-12-17

The existing P7C-D1–D5 approvals were fulfilled through the reconciled frontend and backend, including the H09 locked revision transition. G01/G02 were verified against the P8A-inclusive base and canonical sample hashes. G03 passed in Chromium and Firefox on the published integration revision. G04 passed on the integration head, PR merge candidate and integrated technical develop. G05 remains enforced through the existing production settings and commercial gates. H04 and H07 remain deferred, and H06 retains explicit reconfirmation. [Decision dispositions and CI evidence](docs/architecture/P7C_CLOSEOUT_REPORT.md)

## P8B owner acceptance

The owner accepted the local P8B implementation and verification, approved P8B-P01–P08 with the recorded provisional settings and production-policy deferrals, and approved safeguards P8B-G01–G07. P8C owns final advisory presentation. Controlled publication and integration into develop require successful local, browser, exact implementation, merge-candidate and post-merge checks. [Approved register](docs/product/P8B_OWNER_DECISIONS.md)

## P7D owner decisions · P7D-CL-FINAL · 2026-12-23

This is the single record for these identifiers. Claude Code wrote it; Codex should amend this section instead of adding a second one. An approval is not evidence that the work is done. P7D is not closed, and no permanent `D-0xx` number is allocated here.

| ID | Status | Decision |
|---|---|---|
| P7D-D1 | Approved | Accept the P7D frontend baseline and its reported 502 local passing tests. |
| P7D-D2 | Approved | Reconcile against the current verified develop baseline that includes P8B. |
| P7D-D3 | Approved | Backend corrections B-01–B-04 and B-13–B-16. B-16 is restricted to privacy protection. |
| P7D-D4 | Approved | B-05 and B-06 through a versioned, immutable structured presentation projection. |
| P7D-D5 | Approved | Six executive KPIs: accepted shipment count, gross observed freight charges, financial data coverage, average eligible cost per shipment, weighted cost per mile, on-time delivery rate. |
| P7D-D6 | Approved | B-07–B-12 within the existing optimization and opportunity access restrictions. |
| P7D-D7 | Approved | Presentation-only refinement of executive summaries, action plans and technical appendices. |
| P7D-D8 | Approved | ReportLab pdf-2 for new eligible advanced reports, preserving pdf-1 compatibility. |
| P7D-D9 | Provisionally approved | Untagged PDFs with accessible HTML alternatives, navigation and language metadata. |
| P7D-D10 | Approved | New synthetic report candidates for internal review, without replacing the approved public sample. |
| P7D-D11 | Approved | Limited, consent-based P8B advisory link. P8C keeps ownership of advisory presentation. |
| P7D-D12 | Approved | Controlled Git publication and integration preparation. Final owner acceptance is mandatory before the combined P7D is merged into develop. |

| Safeguard | Requirement | Status at the end of frontend Stage B, 2026-12-24 |
|---|---|---|
| P7D-G01 | Preserve both feature freezes, immutable reports and financial integrity | Holding |
| P7D-G02 | Preserve P8A, P8B, PR #7 history and independent work | Holding |
| P7D-G03 | Actual entitlement and cross-workspace isolation tests | **Evidence delivered, owner to confirm:** offline entitlement, reversal and foreign-workspace tests in a real browser |
| P7D-G04 | Real browser regression, responsive, JavaScript-disabled testing and PDF visual inspection | **Evidence delivered, owner to confirm:** 18 Playwright tests, and all 67 candidate pages inspected. The inspection found layout corrections for Codex |
| P7D-G05 | Hosted CI on the exact head, and later post-merge CI | **Partly met.** [Hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51580773487) passed on the final frontend code. Post-merge CI doesn't exist yet |
| P7D-G06 | Production commerce and unauthorized external integrations stay disabled | Holding |

[Evidence and matrices](docs/design/P7D_FINAL_FRONTEND_REPORT.md#stage-b)

### P7D owner acceptance · 2026-12-27

**The owner accepts P7D as the technical base for P7E**, at exactly `76c49385d58cad97ac9d55609ace2ebf78e41bb7`, with two PDF layout faults to be fixed before release. The table above keeps its status of 2026-12-24; the table below is current.

| Safeguard | Status on 2026-12-27 |
|---|---|
| P7D-G03 | **Confirmed by the owner** on existing test evidence: paid access works, and unpaid customers, other workspaces and payments reversed before delivery are refused, including the PDF. The browser tests ran locally, not in hosted CI. A refund after delivery does not remove access automatically; that policy is still open |
| P7D-G04 | **Confirmed by the owner, with the two faults below.** The focused visual review of the revised 22-page A and 39-page B PDFs and the private web report was completed on 2026-12-27 |
| P7D-G05 | **Met on 2026-12-27.** [Hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51625416723) passed on the accepted revision, and [post-merge CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/52045293424) passed on develop at `f32c780af0fd183aa3e112d9b4d08f95be47924e` |

**To fix before release.** Both faults came with `874cc442a487d16d4c1fe62ca62560d82cee2e54`. No appendix text is missing.

1. A5, B6 and B7: the column headings "Accepted shipment count" and "Shipment share" break inside words.
2. B35 and B36: the table heading repeats in the middle of the page, and entries F30 and F36 split across pages.

**Integration.** On 2026-12-27 the owner separately authorized the merge of the accepted revision into develop ([PR #15](https://github.com/opencourse2020/bizanalytic-v2/pull/15)), and the integration of the seven P7E-A documents afterwards. No production deployment, PDF fix or P7E implementation is authorized. The A1 evidence-richness **FAIL** and the **UNVERIFIED** provider checkout still block release.

## P7E owner decisions · P7E-A-CL-FINAL · 2026-12-27

This is the single short record for these identifiers. Claude Code wrote it on the owner's confirmation of 2026-12-27; amend this section instead of adding a second one. Conditions, reasons and tests are in the one [detailed table](docs/architecture/P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#5-owner-decisions). An approval covers the specification. It does not authorize implementation, does not show that a test passed, and allocates no permanent `D-0xx` number.

**Basis.** The owner's closeout document quotes an earlier instruction: "I approve all 13 owner decisions, the nine scoped freeze exceptions and the recommended amendments." That document gives no date for it, so its date is **UNVERIFIED**. The owner confirmed the 14 decisions and nine exceptions on 2026-12-27.

| ID | Status | Decision |
|---|---|---|
| P7E-D-01 | Approved | Verify and accept P7D, integrate it into develop under separate Git authority, then branch from verified develop. P7D acceptance is recorded in the P7D section above. |
| P7E-D-02 | Approved | Require the opportunity check for eligible new advanced purchases, with unchanged rules. No automatic optimization. Existing purchases preserved. |
| P7E-D-03 | Approved | M02 and M08, whole months, no missing charge, credits separate and disclosed. |
| P7E-D-04 | Approved | M05 with exact reconciliation per shipment. No tolerance. |
| P7E-D-05 | Approved with conditions | References for flagged shipments only, for authorized owners in private advanced web and PDF. Storage must permit the deletion policy. |
| P7E-D-06 | Approved | Show all five existing evidence groups as facts. |
| P7E-D-07 | Approved with conditions | Deterministic synthesis S01–S19 for new advanced reports. Logistics review before final wording. |
| P7E-D-08 | Approved | M10 order, headline and first actions, three independent lists. Display precision sets direction only. |
| P7E-D-09 | Approved | Intelligence block, advanced revision 5, `presentation-2`, `pdf-3`, with historical compatibility and rollback. |
| P7E-D-10 | Approved | Availability before purchase and an accepted snapshot. Review and refund handling before launch. Payment behavior unchanged. |
| P7E-D-11 | Approved (deferred) | No external AI activation. Interface kept for a later, separately authorized evaluation. |
| P7E-D-12 | Approved, closed | Prompt §4 is the governing earlier scope. OD-12 to OD-20 are not reconstructed. |
| P7E-D-13 | Approved (deferred) | Retention and deletion policy before production use of private references. No period or method selected. |
| P7E-D-14 | Approved as amended | One purchased report with a management summary, complete details by topic and a technical appendix, on web and PDF. No new exception. |
| P7E-D-15 | **Pending** | Shipment numbers for missing costs or open deliveries. Until decided: counts and source-file filters only. |

| Exceptions | Status |
|---|---|
| E-01, E-02, E-05, E-06, E-07, E-08, E-09 | Approved within their [exact scope](docs/architecture/P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#4-freeze-exceptions) |
| E-03, E-04 | Approved with conditions: storage and deletion policy; logistics review |
| E-10 (whole-dollar summary amounts) | **Pending** |

Both feature freezes remain active outside these nine exceptions. The A1 evidence-richness **FAIL** and the **UNVERIFIED** provider checkout remain release gates.
