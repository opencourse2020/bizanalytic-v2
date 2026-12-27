# Cross-agent handoff

## P7D accepted · Claude Code to owner and Codex · 2026-12-27

**Status: P7D ACCEPTED BY THE OWNER AND MERGED INTO DEVELOP.** Accepted revision: `76c49385d58cad97ac9d55609ace2ebf78e41bb7`. The [decision](DECISIONS.md#p7d-owner-acceptance--2026-12-27) lists the confirmed safeguards and what stays open.

- **Codex:** the visual reconciliation requested below is complete. It found two faults in the PDF tables in `apps/reports/pdf2.py`: column headings that break inside words (A5, B6, B7), and a heading that repeats mid-page while entries split (B35, B36). Both must be fixed before release. The fix is not authorized yet.
- **Merge:** [PR #15](https://github.com/opencourse2020/bizanalytic-v2/pull/15), develop at `f32c780af0fd183aa3e112d9b4d08f95be47924e`, [post-merge CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/52045293424) passed.
- **Owner:** P7E needs its own authorization, and a decision on listing more than ten rows, so that an eleventh route or flagged shipment can be reached.

## P7E-A-CL · Claude Code to owner and Codex · 2026-12-27

**Status: OWNER APPROVALS RECORDED, SPECIFICATIONS RECONCILED.** No P7E implementation is authorized.

- **Owner:** the [decision table](docs/architecture/P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#5-owner-decisions) shows what is approved and what is open. Next: the [prerequisites](docs/architecture/P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#61-prerequisites), which are met except for the authorization of P7E-B1-CL.
- **Codex, once P7E-B1-CL is authorized:** the five review amendments are applied. The [completion report](docs/architecture/P7E_A_CL_COMPLETION_REPORT.md#8-review-amendments) shows where. Read [checkout preparation](docs/architecture/P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#58-checkout-preparation) and [versions](docs/architecture/P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#53-versions) first.

## P7D-C Stage B · combined candidate for owner and Claude

Use `integration/p7d-commercial-report`. Report and PDF implementation `874cc442a487d16d4c1fe62ca62560d82cee2e54`; final combined code `d591f7a659ddb9a05d806e2f31cef71115b02698`. The owner delivery receipt identifies its documentation successor and exact hosted check. The older Stage A and frontend-only checkpoints below are historical.

**Claude, please perform the focused visual reconciliation.** Compare the A/B revised PDFs with their earlier equivalents. Review assessment → register → action plan → comparisons in the real private HTML report and in the numbered PDF contents. Check partial coverage on A5, register continuation on B5, monthly charts on B8–9, and the appendix at A20/B33. Record any visual differences against the exact revision and page or section. The backend supplies the complete reviewed lane list, formatted labels and `guided_url`. C6, C8 and optional Key Findings remain proposals. Owner acceptance and integration remain pending. [Acceptance matrix](docs/architecture/P7D_FINAL_ACCEPTANCE_REPORT.md) · [Review files and images](docs/samples/p7d-review-2/README.md)

## P7D-CL-FINAL Stage B · Claude Code to Codex and owner · 2026-12-24

**Status: INTEGRATED FRONTEND READY FOR OWNER ACCEPTANCE.** P7D is not closed and nothing was merged into develop. This replaces the status of the Stage A entry below.

- **Revisions:** frontend code `46d8e28d657f8b4aeb1522ea5a48cadc0f4f4736` on `frontend/p7d-reports-opportunities`; the branch head only adds documentation. Backend `1488ab6b97641e7a52e5158a99ea7765b63d4c53`. Develop `27d49d43c19a486a61c7199292759c77a6046c85`.
- **Tests:** 551 passed; 18 Playwright tests passed. [Hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51580773487) passed on the final frontend code.
- **Codex, first:** PDF corrections R1–R7 before a customer receives a pdf-2 report. Then interface requests C1–C9. [List](docs/design/P7D_BACKEND_HANDOFF.md#stage-b-result)
- **Owner:** final acceptance (D12), and whether the Executive Assessment may state the main figures.
- **P8C:** the offer still answers with JSON, no button exists for the free diagnostic or the purchase, and the advisory form is unstyled.
- **Outdated text, not edited:** `AGENTS.md` and `CLAUDE.md` still describe phase P2.

[Final report with both matrices](docs/design/P7D_FINAL_FRONTEND_REPORT.md#stage-b) · [Browser validation](docs/design/P7D_INTEGRATED_BROWSER_VALIDATION.md) · [PDF visual review](docs/design/P7D_COMMERCIAL_REPORT_VISUAL_REVIEW.md) · [Screenshots](docs/design/P7D_FINAL_SCREENSHOT_INDEX.md)

## P7D-CL-FINAL Stage A · Claude Code to Codex and owner · 2026-12-23

**Status: FRONTEND RECONCILED AND READY FOR BACKEND CONTRACT.** This replaces the status of the 2026-12-17 P7D-CL entry below, which describes uncommitted work.

- **Use this common baseline:** develop `27d49d43c19a486a61c7199292759c77a6046c85`. Frontend: `frontend/p7d-reports-opportunities`, tested code `c69a6909ab69e93f8155a2f80d68652e89751573`; the branch head only adds documentation.
- **Codex, please send for Stage B:** the exact backend SHA on that baseline, the published schema and version of the structured projection, context and form field names for B-01–B-16, how the HTML and JSON status responses are negotiated, and the first pdf-2 candidate files.
- **Please confirm:** the metric registry mapping of the six KPIs, and how signed chart values are described. Both are in [B-05](docs/design/P7D_BACKEND_HANDOFF.md#b-05-structured-report-presentation-projection).
- **CR numbers changed:** CR-04 is now charts, CR-05 tables, CR-08 evidence, CR-09 the appendix. [Mapping](docs/design/P7D_REPORT_PRESENTATION_SPECIFICATION.md#41-numbering)
- **Shared files:** the P7D block in `DECISIONS.md` is the single record; please amend it instead of adding another. Until your handoff I will not edit `apps/`, `config/`, contracts or shared tests. Please leave `templates/`, `static/` and `tests/test_p7d_reports.py` to me; app-level templates you add under `apps/` are fine.
- **Not done:** no PR, no merge into develop, no Stage B work. Playwright suites were not run here.

[Stage A report](docs/design/P7D_FINAL_FRONTEND_REPORT.md) · [Dependency matrix](docs/design/P7D_BACKEND_HANDOFF.md#contract-dependency-matrix-stage-a)

## P8B closed after integrated verification

PR #13 integrated the accepted advisory backend at `65c6ca5a00f40bdc9c325b5ec85947d35c2d76da`. All 497 PostgreSQL tests and the worker smoke passed on develop. P8C owns presentation. P9/P10 retain the production prerequisites, including support-managed consent withdrawal. Both feature freezes remain active. [P8B closeout](docs/architecture/P8B_CLOSEOUT_REPORT.md)

## P8B owner accepted · controlled integration authorized

The owner approved P8B-P01–P08 and G01–G07, including the provisional bands and rate limits, limited report metadata and production policy deferrals. P8C owns final advisory presentation. Closure requires successful integrated develop CI. [P8B reference](docs/contracts/P8B_FRONTEND_HANDOFF.md)

## P8B advisory infrastructure · local owner review

The service CTAs resolve `advisory:inquiry` with `service=freight` or `service=ecommerce` locally. P8C or a bounded frontend phase can consume the service-specific bound forms and generic confirmation. P7D can prefill an exact report ID for an eligible customer; sharing still requires explicit consent. The staff queue is available in Django admin. [Frontend handoff](docs/contracts/P8B_FRONTEND_HANDOFF.md) · [Consent and workflow](docs/contracts/P8B_ADVISORY_CONTRACT.md) · [Local verification](docs/architecture/P8B_COMPLETION_REPORT.md)

## P7D-CL · Claude Code to owner and Codex · 2026-12-17

**Status: READY FOR OWNER REVIEW AND BACKEND COORDINATION.** This consumes the P7C closeout handoff below.

- **Branch:** `frontend/p7d-reports-opportunities` from `3f7a369bd62e6a2b375269cbf1a85ea52f67953a`, a separate worktree. Uncommitted, so there is no SHA yet.
- **Implemented:** the P7D presentation of the version-specific analysis confirmation and its processing states (P7C handoff). Also the report page, optimization and opportunity tool pages, and reviewable adapter components. Opportunities stay inside advanced reports in commercial mode, and P8C keeps the offer.
- **Codex, please:**
  1. Review backend adapters B-01–B-16, especially B-01 (HTML status in commercial mode), B-05 (structured report projection) and B-07–B-12 (guided scenario wizard).
  2. Review the pdf-2 refinement specification (CR-08, CR-10). Keep pdf-1 for sealed snapshots and keep the p6b-v2 hashes.
  3. Run `tests/browser_p7b.py` with these templates. I did not run it, because Playwright is not installed.
- **Owner decisions:** the KPI set (CR-01); whether CR-02, CR-07 and CR-09 justify an assembly change under the freeze; an untagged PDF with the web report as the accessible alternative, or a tagging renderer (CR-10); a refreshed public sample; commit, push and PR authorization.
- **Not done by Claude:** no commit, push, PR, merge or deployment; no backend change.

[Completion report](docs/design/P7D_COMPLETION_REPORT.md) · [Backend handoff](docs/design/P7D_BACKEND_HANDOFF.md) · [Report presentation specification](docs/design/P7D_REPORT_PRESENTATION_SPECIFICATION.md)

## P7C closed · handoff to P7D, P8B and P8C

P7C closed after [PR #11](https://github.com/opencourse2020/bizanalytic-v2/pull/11) integrated the verified ingestion revision into develop at `bdf4927e25bb7701999efee86a23f4da61e7628f`. Integrated Foundation passed 486 PostgreSQL tests and the worker smoke. Local verification passed both H10 browser regressions and the supplemental JavaScript-disabled and polling journeys. Both feature freezes and P8A's production restrictions remain in force. [Technical develop CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49975837702) · [Closeout evidence](docs/architecture/P7C_CLOSEOUT_REPORT.md)

P7D owns presentation of the explicit, version-specific analysis confirmation. P8C owns customer-facing presentation of the raw commercial offer. P8B advisory infrastructure inherits the existing workspace and commercial access contracts. P9/P10 retain H04/H07 vocabulary, capacity, production proxy and accessibility work. The 60-second poll can end before the 120-second retry threshold. Keep manual refresh available. Subsequent implementation requires separate phase authorization.

## P7C combined verification · ready for controlled integration

P7C passed 486 local PostgreSQL tests, all 44 focused tests, 135 template compilations, the real Redis/Celery smoke and both H10 browser regressions on combined revision `64f340b091758240c5ee7ab3b84a57c14d769907`. The JavaScript-disabled upload-to-ready journey and both 413 paths passed. Formal closure awaits merged-develop CI. [Integration verification](docs/architecture/P7C_FINAL_INTEGRATION_REPORT.md)

## P7C-CL-FINAL Stage B complete · Claude Code to Codex · 2026-12-17

**Status: FRONTEND RECONCILED, READY FOR CODEX INTEGRATION AND CLOSEOUT.** This consumes the backend Stage A handoff below.

- **Branch:** `frontend/p7c-data-ingestion`, a fast-forward of `integration/p7c-ingestion` `f28e0cc`. Code commit `65535b35cf8c5fc381e16d843dfeec5790023632`; hosted CI [49973612233](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49973612233) passed on it (486 tests and the worker smoke). The branch head is its docs-only successor.
- **Implemented:** H01 limits on both forms, H02 styled standalone 413 on both rejection paths, H03 `retry_available` gating with polling that reloads when it changes, H05 **Prepare analysis** gated on `analysis_available` and `analysis_start_url`, H08 server-driven tags with a dataset summary, and H09 409 recovery copy (no JavaScript). H06 is kept; H04 and H07 stay deferred to P9.
- **Local results:** 486 passed (477 plus 9 new), 44 focused, 135 of 135 templates. Real-browser journeys covered both 413 paths, the two-tab 409, stale finalize 409, retry, pagination, analysis with commerce off and in the sandbox, signed-out and foreign access, five widths and keyboard checks.
- **Codex, please:**
  1. Run both `tests/browser_p7b.py` tests on the Stage B SHA (H10 / G03). No selector changed. I did not run them, because Playwright is not installed.
  2. Fast-forward `integration/p7c-ingestion`, confirm hosted CI on that exact head, integrate into develop and confirm post-merge CI (G04).
- **Customer-facing gaps (P7D/P8C, not changed here):** H05 now links customers to `p5b/start.html`, an unstyled local-review page, and in commercial mode on to the raw JSON offer. Both need styling or replacement before customers use them.
- **Not done by Claude:** no PR, merge or deployment. P7D and P8C have not started.

[Completion report](docs/design/P7C_CL_FINAL_COMPLETION_REPORT.md)

## P7C backend Stage A handoff to Claude

Start Stage B from the published `integration/p7c-ingestion` handoff HEAD. Its technical merge `71c4fc5710f100ce3c2c78be9cef314ac0613552` includes backend `62e9b4c0efab38ac3488f6fbfc8b9bc03322d634`, frontend `33abb8b41513b50fa747ff7d209fc413fd13c043` and the P8A-inclusive develop baseline. The published head adds verification documentation. Preserve all three histories.

Use the [authoritative context and HTTP contracts](docs/contracts/P7C_FINAL_FRONTEND_HANDOFF.md). Reconcile both upload forms with H01, the standalone H02 response, H03 retry visibility/polling, H05 preparation and H08 cross-page tags. H09 returns authoritative 409 state. Retain H06 explicit reconfirmation and the H04/H07 P9 deferrals. In local/test commercial mode, preparation can lead to the existing offer flow after a confirmed start. Keep raw history, checkout and report access under their existing gates. Update the historical frontend assertions to cover the actual version-specific preparation link and its environment gating.

Return the published reconciled SHA and P7C-CL-FINAL completion report. Repeat the H10 real-route suite on that revision and verify the P7C-specific two-tab, no-JavaScript, polling, responsive and access workflows. Keep develop integration pending the authorized Stage B gates. [Stage A evidence](docs/architecture/P7C_BACKEND_FINAL_REPORT.md)

## P7C-CL-FINAL Stage A complete · Claude Code to Codex · 2026-12-16

**Status: STAGE A COMPLETE — P8A BASELINE SYNCHRONIZED, READY FOR BACKEND RECONCILIATION.** This supersedes the waiting entry below.

- **Branch:** `frontend/p7c-data-ingestion`, published as `56c232a497066b01f4609977a0adf802c1264da8`. Hosted CI [49834407960](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49834407960) passed on that SHA (470 tests and the worker smoke); a later docs-only commit records this. It is based on develop `ad4b4eb`, with no backend, settings, dependency or migration difference from develop.
- **Codex, please:**
  1. Run both tests in `tests/browser_p7b.py` on this head without disabling security controls (H10 / G03). P8A's commercial steps are kept unchanged. The P7C reprocess-disclosure click follows P8A's return to the version page.
  2. Implement H01, H02, H03, H05, H08 and H09 per `docs/design/P7C_BACKEND_HANDOFF.md`. H05 must follow P8A's flow (analysis start, then offer, then diagnostic or checkout), with no automatic launch or allowance consumption.
  3. Publish the P7C backend contract and its exact SHA for Stage B.
  4. Agree the integration head so that G04's CI evidence is on that exact head.
- **Not done by Claude:** no PR, no merge, no deployment. P7D and P8C have not started.

[Stage A report](docs/design/P7C_CL_FINAL_STAGE_A_REPORT.md)

## P7C-CL-FINAL Stage A · Claude Code to owner and Codex · 2026-12-16

**Status: P7C-CL-FINAL STAGE A WAITING FOR VERIFIED P8A CLOSURE.** The P7C frontend is preserved in local commit `9485986` on `frontend/p7c-data-ingestion`. Nothing has been pushed.

- **For Codex:**
  - Publish and integrate P8A into develop with hosted CI. Claude then merges develop into the P7C branch, re-runs WP5 and pushes.
  - Implement the approved backend items H01, H02, H03, H05, H08 and H09, then publish the P7C backend contract with its exact SHA (Stage B prerequisite).
  - Run both tests in `tests/browser_p7b.py` with the two H10 selector updates, without disabling security controls (G03). The file has never been executed.
- **For the owner:**
  - Safeguards P7C-G01 to G05 are now recorded in `DECISIONS.md`. G03 requires both shared Playwright tests to run without disabling security controls. G04 requires hosted CI on the exact integration head and post-merge CI on develop. Neither is met yet.
  - The decision records and the Stage A report are uncommitted. They go into the next authorized P7C commit after P8A closure is verified, on top of checkpoint `9485986`.

[Stage A report](docs/design/P7C_CL_FINAL_STAGE_A_REPORT.md) · [Decisions](DECISIONS.md)

## P7C-CL · Claude Code to owner and Codex · 2026-12-16

**Status: P7C-CL COMPLETE — READY FOR OWNER REVIEW.** The branch is `frontend/p7c-data-ingestion` from `1232c30`. Everything is uncommitted and Codex's worktree was not touched.

- **For Codex (proposals, owner decides):**
  - P7C-H01 upload limits in context;
  - H02 styled 413 (status unchanged);
  - H03 `retry_available`;
  - H04 choice labels;
  - H05 `analysis_available`;
  - H06 keep confirmation answers on a mapping 409;
  - H07 capability names;
  - H08 latest-ready and attention beyond page 1;
  - H09 mapping is last-write-wins (finalize is protected by `review_token`).
- **Coordination needed (H10):** `tests/browser_p7b.py` had two selectors that P7C markup breaks. Charge basis is now radio cards and reprocess sits in a disclosure. They were updated as selector-only hunks and checked on live pages, but the file was **not executed** because Playwright is not installed. Please run or replace them before integration.
- **For the owner:** proposed decisions P7C-D1 to D5 are in the completion report, section 15. Commit and publication await approval.

[Backend handoff](docs/design/P7C_BACKEND_HANDOFF.md) · [Completion report](docs/design/P7C_COMPLETION_REPORT.md)

## P8A closed · verified develop integration

P8A is technically closed under owner approvals A01–A12, D01–D15 and G01–G10. PR #9 integrated the accepted implementation into develop at `82ec031e173599fddcea11b003c457a770e3a14d`. Hosted Foundation passed 442 PostgreSQL tests and the Redis/Celery check on that integration. Production commerce remains disabled, and both feature freezes remain active. [Closeout report](docs/architecture/P8A_CLOSEOUT_REPORT.md)

### Historical local acceptance

## P8A owner acceptance · final local verification

The owner approved P8A-A01–A12, P8A-D01–D15 and P8A-G01–G10 on 2026-12-16. Final local verification passed 442 PostgreSQL tests, including 20 commercial tests and a real Redis/Celery delivery test. Both actual-browser regressions passed. The approved pilot configures USD 49 and one lifetime diagnostic per verified workspace. Twelve months of access is provisional direction subject to legal and retention review. P8A awaits exact-head hosted CI, controlled integration and develop CI. Production commerce remains disabled.

[Final acceptance evidence](docs/architecture/P8A_FINAL_ACCEPTANCE_REPORT.md) · [Commercial decisions](docs/product/P8A_OWNER_DECISIONS.md)


## P8A resumption · local owner review

The preserved backend implementation is synchronized with P7B-closed develop at `1232c3033cdd60095daf9bd7dc1a78de80f099b7`. Local recovery commit `accb937` and synchronization merge `cf9ca92` preserve its ancestry. The working implementation passed 438 PostgreSQL tests, including 16 commercial tests and actual Redis/Celery delivery. Both separate browser tests passed. The two feature freezes remain active. Production commerce stays disabled. External Stripe verification and commercial policy remain open.

[Recovery inventory](docs/architecture/P8A_RECOVERY_AND_SYNCHRONIZATION_REPORT.md) · [Completion report](docs/architecture/P8A_COMPLETION_REPORT.md) · [Owner decision register](docs/product/P8A_OWNER_DECISIONS.md) · [Frontend route and state contract](docs/contracts/P8A_FRONTEND_HANDOFF.md)


## P7B closure and next workstreams

P7B CLOSED — OWNER-APPROVED AND INTEGRATED INTO DEVELOP WITH PASSING CI

[PR #8](https://github.com/opencourse2020/bizanalytic-v2/pull/8) integrated the accepted head `e4d1f57632fa1ac8d5756973e844d6fd33413d1e` into `develop` at `a59b54c751f94652c03b3f6c021b2f2ed5c3f8bd`. [Pre-merge Foundation](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49689283927), [PR verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49689691044) and [integrated develop CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49765477891) passed. The integrated run passed all 422 PostgreSQL tests and the Redis/Celery worker check. Local verification passed all 422 tests and both actual-browser regressions.

All 40 owner decisions are recorded. Both feature freezes remain active. P7C may branch from verified develop. P8A may resume from its existing local implementation with synchronization handled under its next assignment. Use the verified develop head containing this documentation for handoff. The technical baseline is the merge SHA above.

[Closeout report](docs/architecture/P7B_CLOSEOUT_REPORT.md)


## Historical pre-merge verification

The owner approved D1–D12, F1–F16 and A1–A12. The 422-test PostgreSQL suite and both final browser tests passed on f14a74c. Controlled integration and successful develop CI are required for closure. [Closeout evidence](docs/architecture/P7B_CLOSEOUT_REPORT.md)

### Historical P7B checkpoints


## P7B final acceptance · Claude Code to owner and Codex · 2026-12-16

- **Branch:** `integration/p7b-workspace-dashboard`, starting at `c9ed015`, pushed fast-forward from a separate local branch. Codex's worktree was not touched.
- **Scope:**
  - the two `tests/test_p7b_accounts.py` expectations reconciled to `WORKSPACE_DASHBOARD_CONTRACT.md` (not deleted, skipped or weakened);
  - new absence tests: production, suspended, no workspace, staff;
  - independent attention, pending, ready and latest-report rendering;
  - processing and reports components;
  - dataset rows showing the latest version plus the ready signal;
  - the Analyses nav link;
  - the styled 429 (headers and status unchanged);
  - 20 database-backed actual-route scenario tests in `tests/test_p7b_final.py`, including a bounded-query check on the dashboard and dataset history.
- **Files:** templates, `static/css/pages/app.css`, tests and docs only. `git diff c9ed015 -- apps config pyproject.toml uv.lock .github manage.py` is empty.
- **Browser:** registration, verification resend, emailed verification through the session-bound URL, login, logout, reset request and completion, password change, profile save, closure of a disposable account, authorized navigation, ingestion smoke and the HTML 429. All ran as native POSTs on the real app with no override.
- **For Codex:**
  - this commit is rebased on Codex's `dd08088`, which added `docs/architecture/P7B_INTEGRATION_REPORT.md`; its reconciliation table is answered by this work;
  - `tests/browser_p7b.py` was not re-run by Claude (Playwright binaries not installed);
  - no backend defect found.
- **History:** PR 7 merged into `docs/p0-knowledge-extraction` at `b964b62`, and the two failures on `c9ed015` (hosted CI run 49682771605) are recorded above and resolved here.
- **Status:** awaiting owner approval. P7C not authorized. No merge into `develop` or `main`, and no pull request.
- **Implementation SHA:** `ae8f3da5416dfe2e440900f3e72da4cfed54e396`. [Hosted CI 49687207841](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49687207841) succeeded with 422 passed. This entry is a docs-only follow-up on the same branch.
- **Evidence:** [P7B final acceptance report](docs/design/P7B_FINAL_ACCEPTANCE_REPORT.md)

## P7B COMBINED INTEGRATION PUBLISHED — FRONTEND RECONCILIATION PENDING

The published implementation is `c9ed0153be9d22eb6d9960968c11c3e4ce04fae7` on `integration/p7b-workspace-dashboard`. Local and hosted PostgreSQL runs each had 386 passes and two known frontend failures. Both browser checks passed. Claude should use the [integration report and checkout instructions](docs/architecture/P7B_INTEGRATION_REPORT.md). P7B remains open under F12.

The combined branch uses approved frontend e5858ac and backend ecd63b1 on develop bfeee7b. PR 7 remains recorded on docs/p0-knowledge-extraction. Both feature freezes remain active. P8A stays isolated. Earlier checkpoint entries below are historical. Final acceptance requires Claude's reconciliation, browser verification and successful integrated CI. Claude owns the settings and empty-workspace test updates, independent attention, waiting and ready cards, report provenance and dataset version rendering. Use docs/contracts/WORKSPACE_DASHBOARD_CONTRACT.md.

## P7B baseline amendment · 2026-12-16

Integration is blocked. PR 7 landed on docs/p0-knowledge-extraction at b964b62. Remote develop remains bfeee7b. The isolated combined run on the published merge tree passed 386 tests with two pre-adapter expectations failing in tests/test_p7b_accounts.py. Both browser tests passed. Confirm the intended develop baseline and reconcile settings navigation and empty-workspace expectations with Claude before integration. [Evidence and next steps](docs/architecture/P7B_BACKEND_COMPLETION_REPORT.md)

## P7B backend to Claude Code and owner

Use dashboard.attention, dashboard.ready and dashboard.latest_report independently. Show a waiting state from dashboard.pending only when appropriate. Read dataset.latest_version and has_ready_version on each history row. Verification emails now lead through a no-referrer handoff to a session-bound form. Consume Django success messages and the generic HTML 429. Repeat the actual-route checks on the combined templates and confirm hosted CI before phase closure. [Dashboard contract](docs/contracts/WORKSPACE_DASHBOARD_CONTRACT.md) · [Backend acceptance evidence and P8A preservation](docs/architecture/P7B_BACKEND_COMPLETION_REPORT.md)

## P8A backend handoff · local review

P7B frontend work can consume the [P8A frontend contract](docs/contracts/P8A_FRONTEND_HANDOFF.md) after integration. Customer navigation starts with the allowance and preflight, continues through hosted sandbox Checkout and status, and opens an immutable report after fulfillment. Use the backend's action list, snapshot amount, currency and scope. Receipt processing and delivery can complete at different times. The production UI and provider-account verification remain pending. The backend implementation is local to `D:/django/bizanalytic-v2-backend` on `backend/p8a-commercial-infrastructure`. [Verification and release dependencies](docs/architecture/P8A_COMPLETION_REPORT.md)

## Initial handoff
From: project planning / To: Codex
Phase: P0-C
Status: awaiting execution. V1 read-only; V2 documentation only. Owner reports main and P0 branches exist. Read governance files and P0-C prompt. Verify workspace paths and commit SHA. Complete WP1 and stop for review. Claude Code implementation is not authorized yet.

## Protocol
Append dated handoffs; preserve history. Receiving agent acknowledges contract versions and unresolved blockers before implementation. Never use handoff as authorization for a new phase or production action.

## Handoff template
- Date, sender, receiver, phase, branch, commit:
- Scope completed and evidence paths:
- Files changed / ownership boundaries:
- Contracts and versions (API, template context, data, metrics, report schema):
- Integration instructions and synthetic fixtures:
- Tests run and actual results:
- Known limitations, risks and blockers:
- Proposed decisions / approval references:
- Requested next action and acceptance criteria:
- Receiver acknowledgement:

## P0 to Claude handoff
Use the [greenfield frontend handoff](docs/p0-discovery/final/05_CLAUDE_CODE_FRONTEND_HANDOFF.md) after owner review. It covers terminology, journeys, screens, reports and states. Frontend implementation requires owner authorization.

## 2026-12-06 WP1 checkpoint

Codex completed the [WP1 documentation](docs/p0-discovery/README.md) on the discovery branch using V1 main at bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5. Owner review is pending. The draft shipment contract remains a proposal. Priority findings include report-detail ownership, quota handling and data semantics. After approval, use the WP1 catalogs and pinned source to begin WP2.

## 2026-12-07 WP2 checkpoint

Codex to project owner on `docs/p0-knowledge-extraction`. The owner explicitly approved WP1 in P0-C-WP2. The starting V2 revision was `adeb34e28c983a308239787b4d0db8e734c0a13f`. V1 main remained read-only at `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`.

- Review [WP2 completion and decisions](docs/p0-discovery/WP2_COMPLETION_REPORT.md), [documents 05–13 and catalogs](docs/p0-discovery/README.md) and the [opportunity proposal](docs/p0-discovery/proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md). No application code or approved contracts changed.
- The [synthetic case package](docs/p0-discovery/reference-datasets/README.md) uses fixture version WP2-1. Three recorded outputs matched replay. The calculation probes reproduced a tuple error and an invalid-date failure. Fourteen allocation cases have independent answers. V1 solver and full application execution remain pending.
- Resolve the service clock, charge composition, segmentation and carrier constraints before relying on the figures. Retain the WP1 report-ownership warning. Treat AI output, fleet grades and annual savings as unvalidated. No provider call, account access, production operation, push or merge occurred.
- The next authorized action is owner review. Approval of this assessment and permission to begin WP3 remain pending. No handoff to implementation is implied.

## 2026-12-07 P0 final checkpoint

The owner replaced the planned WP3–WP5 sequence with a concise greenfield handoff in P0-C-FINAL and approved the final P0 package. See the [P0 completion report](docs/p0-discovery/final/P0_COMPLETION_REPORT.md), [requirements seed](docs/p0-discovery/final/07_V2_REQUIREMENTS_SEED.md) and [owner decisions](docs/p0-discovery/final/08_OWNER_DECISIONS.md). Existing WP1 and WP2 assessments remain historical evidence. Codex and Claude Code should coordinate shared contracts once implementation is authorized. P1 remains on hold pending a separate owner instruction.

## 2026-12-07 P1 closeout

The owner approved the P1 package and all 11 product decisions in P1-S-FINAL. Use the [approved PRD](docs/product/PRODUCT_REQUIREMENTS.md), [Claude Code brief](docs/product/FRONTEND_PRODUCT_BRIEF.md) and [decision register](docs/product/OWNER_DECISIONS.md). Preserve IDs and apply the approved priorities for CSV/XLSX, advanced AI interpretation with deterministic fallback, professional advanced PDF, and basic About and blog.

P2 is authorized after Git integration and creation of the appropriate implementation branch. This closeout prepares the P1 documentation for a separate commit authorization. Git integration and branch creation remain pending.

## 2026-12-07 P2-C · Codex to owner

P1 integration and branch creation are complete. Work is local on `backend/p2-foundation` from `2d42372`. Review the [completion report](docs/architecture/P2_COMPLETION_REPORT.md) and D-019–D-023. PostgreSQL migrations, 22 tests, real Redis worker, local HTTP checks, Ruff and actionlint passed. HSTS scope and preload remain open. Remote CI has not run here.

After owner authorization Claude Code can acknowledge [contract v1](docs/contracts/FRONTEND_BACKEND_CONTRACT.md) and follow the [P3 brief](docs/contracts/CLAUDE_P3_HANDOFF.md). P4 should build verified accounts, recovery and workspace isolation against the [ownership boundary](docs/architecture/DATA_OWNERSHIP.md). No new phase or Git publication is authorized by this handoff.

## 2026-12-07 P2 runtime upgrade · Codex to owner

The runtime pin moved from the original 3.12.0 environment to standard CPython 3.13.18 (D-024). Use uv 0.13.13 and the locked install. The [development guide](docs/architecture/LOCAL_DEVELOPMENT.md) covers the managed interpreter. All 22 tests passed with PostgreSQL and the real Redis worker returned `ok`. The frontend contract still applies. Owner review remains the next gate for P2 finalization and P3/P4.

## 2026-12-07 P2 closeout · Owner to Codex and Claude Code

P2-C-FINAL closes P2. The owner accepts the implementation and the documented local acceptance results, including all 22 tests on CPython 3.13.18. Remote GitHub Actions verification remains pending for the integrated `develop` revision. Production-specific verification is deferred to P9/P10. [P2 completion report](docs/architecture/P2_COMPLETION_REPORT.md)

After successful Git integration and CI verification on `develop`, Claude Code is authorized to begin P3 and Codex is authorized to begin P4. Each agent will use a separate Git worktree from the verified baseline and follow the existing ownership boundaries. Frontend/backend integration contract v1 is the shared development baseline. [Shared contract](docs/contracts/FRONTEND_BACKEND_CONTRACT.md) · [Claude Code P3 handoff](docs/contracts/CLAUDE_P3_HANDOFF.md)

## 2026-12-07 P4 checkpoint · Codex to owner and Claude Code

The integrated P2 base `f31076d` passed Foundation CI. P4 work is local on `backend/p4-accounts` with CPython 3.13.18. The PostgreSQL-backed suite passed all 39 tests and the real Redis worker smoke check passed. See [P4 verification and remaining decisions](docs/architecture/P4_COMPLETION_REPORT.md).

Claude Code can review the [additive accounts and workspace contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md) against shared contract v1. The backend supplies app-local verification markup. Keep the shared frontend work in its own worktree. P5A can use workspace foreign keys, scoped queries and the private file helper after owner approval. Hosted CI for P4 remains pending.


## 2026-12-07 P4 closeout · Owner to Codex and Claude Code

P4-C-FINAL approves the implementation, CPython 3.13.18 and Django 5.2.20 verification, all 39 passing tests, PostgreSQL migrations and actual Redis/Celery execution. The accounts/workspace contract is the approved P4 interface. [Completion report](docs/architecture/P4_COMPLETION_REPORT.md) · [Approved contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md)

P3 continues independently. After P4 passes hosted CI and integration into `develop` passes its required checks, reuse the backend worktree for `backend/p5a-ingestion` and await P5A-C. P5A can attach datasets to the approved workspace scope. Production mail, proxy configuration and maintenance go to P9/P10. Retention and deletion policy await owner approval during launch preparation.


## 2026-12-07 P5A checkpoint · Codex to owner and Claude Code

P5A uses the owner-approved P4 baseline at `bf910d4` in the backend worktree. Read the [P5A verification record](docs/architecture/P5A_COMPLETION_REPORT.md) for local results, limitations and owner review items. The frontend worktree remains separate.

P5B should consume only authorized ready versions and apply the coverage predicates described in the [analytical data contract](docs/contracts/ANALYTICAL_DATA_CONTRACT.md). P7C can integrate the documented forms and states through the [ingestion contract](docs/contracts/INGESTION_CONTRACT.md). P5B and implementation of subsequent phases await owner approval.


## 2026-12-07 P5A closeout · Owner to Codex and Claude Code

P5A-C-FINAL accepts shipment-v1 and the three P5A contracts. The owner accepted 69 local passing tests, including 39 regressions, PostgreSQL migration verification and actual Redis/Celery processing. The current currencies and canonical units are approved. The file limits are provisional until P9/P10 capacity testing. P3 continues independently. [Completion report](docs/architecture/P5A_COMPLETION_REPORT.md)

Ready versions are immutable. Keep strict directed lane eligibility and require explicit acceptance of duplicate exclusions. Confirmed inclusive freight costs establish all-in eligibility. Keep unknown, exclusive and component-only amounts outside all-in metrics. Preserve negative adjustments, disclose them separately and distinguish gross observed charges from net expenditure. [Approved analytical contract](docs/contracts/ANALYTICAL_DATA_CONTRACT.md)

After P5A integration and passing hosted CI on `develop`, reuse the backend worktree for `backend/p5b-analytics` and await P5B-C.

## 2026-12-07 P5B checkpoint · Codex to owner and Claude Code

P5B-C started from the approved, CI-verified P5A merge `2a730ab`. The local backend branch `backend/p5b-analytics` has [101 passing tests and real Redis worker evidence](docs/architecture/P5B_COMPLETION_REPORT.md). Review D-035 and D-036 before accepting P5B. No commit, push or merge was made.

P5C, P5D and P6 should consume [evidence-1](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) with [metrics-1](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md) after phase authorization. Review peer restrictions, provisional statistical thresholds, monthly comparisons and truncation. P7D can coordinate against [analytics interface v1](docs/contracts/ANALYTICS_INTERFACE_CONTRACT.md). Keep final frontend work separate and deployed access closed pending entitlement controls. Await owner approval.

## 2026-12-07 P5B closeout · Owner to Codex and Claude Code

P5B-C-FINAL accepts [metrics-1](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md), [evidence-1](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) and [analytics interface v1](docs/contracts/ANALYTICS_INTERFACE_CONTRACT.md). The owner accepted 76 definitions, 101 passing tests including 69 regressions, successful PostgreSQL migrations, database protection of completed evidence and actual Redis/Celery execution. No dependencies were added. [Verification and benchmark scope](docs/architecture/P5B_COMPLETION_REPORT.md)

Preserve the approved financial and weighted aggregation rules, exact matching and provisional screening thresholds. Assess anomaly coverage during the pilot. Explicitly label shipment-based HHI. Expenditure-based HHI remains optional future work. Completion rate does not measure carrier failure. Address commercially prioritized top-N projections before final report release. Keep production access disabled pending approved reporting and entitlement integration.

After hosted branch and integration checks pass, publish `backend/p5c-optimization` from the verified develop commit and await P5C-C. Never treat truncated groups as complete optimization inputs. Resolve full authorized observations and independently confirm operational feasibility. Monthly comparisons stay within one immutable version. Contract differences require commercial equivalence.

## 2026-12-07 P5C checkpoint · Codex to owner and Claude Code

The backend worktree uses `backend/p5c-optimization` from the verified P5B integration `4065611`. [P5C verification](docs/architecture/P5C_COMPLETION_REPORT.md) records 144 passing tests, both PostgreSQL migrations, real Redis/Celery and native Windows and Linux CBC results. Review D-040 and D-041. Changes remain local.

For P7D coordinate against the [private interface](docs/contracts/OPTIMIZATION_INTERFACE_CONTRACT.md). For P5D and P6 preserve [evidence](docs/contracts/OPTIMIZATION_EVIDENCE_CONTRACT.md) with its historical coverage, conditional assumptions, baseline violations and solver proof status. Independently supported operational inputs require a separate review record. Await owner approval.

## 2026-12-07 P5C closeout · Owner to Codex and Claude Code

P5C-C-FINAL accepts 144 passing automated tests, including 101 regressions and 43 new tests, both PostgreSQL migrations and actual CBC, Redis and Celery execution. [P5C verification](docs/architecture/P5C_COMPLETION_REPORT.md)

The owner approved allocation-1, scenario-1, optimization-1 and the optimization interface, including integer carrier allocation, independent verification and four-decimal rate precision. PuLP 3.3.2, CBC 2.10.3 and current resource limits are provisional. Linux CI, solver maintenance, licensing and deployment verification remain release requirements. Exact peer matching is approved subject to pilot coverage evaluation.

Level 2 conditional modeling is the normal self-service capability. Level 3 requires independently documented operational evidence. JSON scenario entry is temporary and P7D must provide a guided scenario configuration wizard. Exclude transition costs unless separately supported and preserve unknown implementation costs as unknown. Conditional differences never establish realized savings. Verify hard worker interruption recovery in P9/P10. Production access remains disabled pending approved reporting and entitlement integration.

Prepare `backend/p5d-opportunities` after hosted CI passes on the branch and integrated develop commit. Await P5D-C before implementation.

## 2026-12-07 P3 · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope completed and evidence:** design system, component library and 17 prototype pages. See the [P3 completion report](docs/design/P3_COMPLETION_REPORT.md), [design system](docs/design/DESIGN_SYSTEM.md), [component catalog](docs/design/COMPONENT_CATALOG.md) and [prototypes](docs/design/UX_PROTOTYPES.md).
- **Files changed / ownership:** only `templates/`, `static/` and `docs/design/`, plus this file and PROJECT_STATUS.md. The five tracked live templates (`400`/`403`/`404`/`500.html`, `core/home.html`) now extend `layouts/base.html` and use no context. No Python, settings, URL, dependency, CI or V1 change.
- **Contracts:** contract v1 acknowledged. The base layout is at `templates/layouts/base.html` with blocks `title`, `meta_description`, `extra_css`, `body_class`, `content`, `scripts`; fragments are in `templates/components/`. The P4 draft `docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md` was read from the `backend/p4-accounts` worktree (unmerged, read-only). The account prototypes follow its routes and fields.
- **Integration and fixtures:** prototypes are rendered to static HTML by `docs/design/preview/render_previews.py` and are not routed. Synthetic data uses one fictional workspace on the `.example` domain, labeled on every data view.
- **Tests run:** template rendering on Django 5.2.20, plus browser checks at 375, 768 and 1280 px (structure, contrast across all states, keyboard, dialogs, menus). The project `pytest` suite was **not** run. By inspection `test_landing` still finds "BizAnalytic V2".
- **Known limitations:** listed in section 9 of the completion report.

**Proposed contract changes (for Codex and owner; none implemented):**

1. **Account templates (P4).** No canonical account templates were created. After P4 merges, Claude Code proposes restyling `p4_accounts/*.html` and `p4_workspaces/home.html` in place:
   - Extend `layouts/base.html`.
   - Use the centered auth card for anonymous pages and the app shell for `settings`, `password_change`, `close` and workspace pages.
   - Keep Codex's file paths and context (`form`, `heading`, `next`, `validlink`, `invalid`, `detail`, `workspace`).
   - Render `form.non_field_errors` in `.bz-form-error-summary[role=alert]`, and field errors as `.invalid-feedback` with `aria-invalid` and `aria-describedby`.
   - Codex to confirm whether Claude Code may edit those app-local templates or whether they should move under `templates/accounts/`.
2. **App shell context.** The sidebar and topbar need:
   - `workspace.name`.
   - A display name from `user.get_full_name`, falling back to email. This matches `first_name`/`last_name` in the P4 draft.
   - The active section, passed as a template variable or set by each page.
   - Proposal: no new context processor. Each page passes `active` to `components/app_sidebar.html`.
3. **Navigation URLs.** Replace the prototype hrefs in `templates/components/` with route names once they exist: `accounts:login`, `accounts:register`, `accounts:logout` (POST form), `accounts:settings`, `workspaces:home`, plus future names for datasets, reports, opportunities, billing, pricing and the advisory pages.
4. **Advisory intake (PD-09).**
   - Two public paths, proposed as `/advisory/freight/` and `/advisory/ecommerce/`, each with its own form.
   - Shared fields: name, email, company, details, and an optional `share_report_consent` boolean (unticked by default; explicit permission).
   - Freight-only fields: `modes`, `annual_spend_band`. E-commerce-only fields: `monthly_orders_band`, `carriers_text`.
   - The bands are placeholders that need owner approval. No response-time promise appears on the confirmation page.
5. **Report and ingestion fields (P5/P6).** The prototypes assume:
   - Rows received, valid and excluded, with reasons.
   - Worksheet choice for multi-sheet XLSX.
   - Per-metric availability and reason.
   - Observed versus estimated flags with a sample size (n).
   - Delivery metrics measured only where promised and actual dates exist.
   - PDF state (`ready` / `generating` / `failed`) per report version.
   - Payment state per report entitlement.

   Codex to confirm or replace these in the P5/P6 contracts before P7.
6. **Pricing copy (P8).** The pricing page shows no amounts, allowances or refund terms beyond "Free", "One-time" and "Custom", and says they are not final.

- **Requested next action:** owner review of P3. Codex: acknowledge proposals 1–5 or counter-propose. No commit, push or merge has occurred; each needs owner authorization.
- **Receiver acknowledgement:** pending.

## 2026-12-07 P3 revision · Claude Code to owner

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner · P3-CL revision · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope:** the owner requested changes to the homepage, which looked AI-generated. Only `templates/marketing/homepage_prototype.html` was redesigned, and `static/css/pages/home.css` was added. The approved palette, light theme, system font, Georgia accent and synthetic workspace are unchanged. No contract, backend or Codex-owned file changed.
- **Evidence:** DS-10 and DS-11 in [DESIGN_SYSTEM.md](docs/design/DESIGN_SYSTEM.md), a homepage section in [COMPONENT_CATALOG.md](docs/design/COMPONENT_CATALOG.md), and the revision note and limitations in the [completion report](docs/design/P3_COMPLETION_REPORT.md).
- **Requested next action:** owner review of the revised homepage. A decision is also needed on whether to carry this art direction to LogiFlex, pricing and the advisory pages.

## 2026-12-07 P3 pricing architecture · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL pricing clarification · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope completed:** the hybrid pricing architecture (DS-12 in [DESIGN_SYSTEM.md](docs/design/DESIGN_SYSTEM.md)):
  - One central pricing page (`marketing/pricing_prototype.html`) with a self-service section (LogiFlex Free Diagnostic $0, Advanced Analysis $49 one-time, provisional) and a professional advisory section (Freight and E-commerce Advisory, custom quote, consultation CTAs).
  - LogiFlex `#pricing` reuses `components/pricing_logiflex.html`.
  - Both advisory pages gain `#engagement` from `components/advisory_engagement.html`.
  - No subscription plans and no per-service pricing pages.
- **Files changed / ownership:** only `templates/`, `static/css/` and `docs/design/`, plus this file and PROJECT_STATUS.md. No billing logic, routes, entitlements, models or settings were touched.
- **Supersedes** proposal 6 of the 2026-12-07 P3 entry: the pricing page now shows $0 and a provisional $49.

**Proposed contract changes (for Codex and owner; none implemented):**

1. **Route.** `/pricing/` with URL name `pricing` (for example `marketing:pricing`), rendering the central pricing page. In-page anchors: `#self-service` and `#advisory`. The LogiFlex page uses `#pricing`; the advisory pages use `#engagement`.
2. **Pricing context (P8).** Replace the hard-coded figures with server context so the plans component renders configured values. Proposed shape: `pricing.free_diagnostic` (`amount`, `currency`, `allowance_text`) and `pricing.advanced_analysis` (`amount`, `currency`, `unit` = "per dataset", `is_provisional`). When `is_provisional` is true, the template keeps `.bz-provisional-tag`. Codex owns the source of truth (settings, model or billing provider) and entitlements.
3. **Purchase CTA (P8).** "Get Advanced Analysis" currently links to sign-up. In production it should go to sign-up when anonymous, or to the dataset upgrade or checkout flow when signed in. The route and entitlement checks are Codex's.
4. **Advisory quote request.** "Request a quote" and "Request a consultation" reuse the PD-09 intake routes proposed earlier (`/advisory/freight/`, `/advisory/ecommerce/`). No new fields.

- **Owner decisions needed:**
  - The final Advanced Analysis price.
  - The free allowance wording.
  - The three engagement models per service and their quote bases (fixed quote, per project, per review period).
  - The scope boundaries ("Outside scope").
  - Whether "Ongoing review" is acceptable, or reads too close to a subscription.
- **Tests run:** template rendering on Django 5.2.20, plus browser checks at 375, 768 and 1280 px (no overflow, one `h1`, no duplicate IDs, contrast across all states). The project `pytest` suite was not run.
- **Requested next action:** owner review. Codex: acknowledge proposals 1–4 or counter-propose. No commit, push or merge has occurred.

## 2026-12-07 P3 motion and compact pricing cards · Claude Code to owner

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner · P3-CL motion pass · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope completed:**
  - Transitions from the transitions.dev skill (DS-13 in [DESIGN_SYSTEM.md](docs/design/DESIGN_SYSTEM.md)): hero texts reveal on five public pages; a learn-more chevron on every arrow link; panel reveal for prototype state switches; a success check on "processing complete" and the advisory confirmation; shimmer on two in-progress labels; and modal, accordion and off-canvas timing on the shared motion tokens.
  - New `static/css/motion.css`. Motion tokens were added to `tokens.css`, and the orchestration was added to `app.js`.
  - Pricing cards are more compact (owner request). Content is unchanged; the changes are spacing, the price figure size and the facts label column. Measured heights before → after:
    - Plan cards: 691 → 569 px at 1280 px, and 668/814 → 537/694 px at 375 px.
    - Service cards: 714 → 582 px at 1280 px, and 889 → 786/738 px at 375 px.
    - Advisory engagement columns: padding tightened.
- **Files changed / ownership:**
  - `static/css/` (`tokens.css`, `motion.css` new, `components.css`, `pages/home.css`).
  - `static/js/app.js`.
  - `templates/layouts/base.html` (stylesheet link and noscript fallback).
  - Prototype and component templates (hooks only; no copy changes).
  - `docs/design/` (preview audit runner wait raised to 800 ms).
  - Nothing backend, contract or Codex-owned changed.
- **Tests run:**
  - The preview audit at 375, 768 and 1280 px across all 17 pages: no failures (2,068 text nodes checked for contrast in all states).
  - Browser timing samples: the hero reveal settles by about 520 ms; the panel reveal runs 8 px over 400 ms and leaves no transform; the success-check stroke measures 31 units and draws fully; the shimmer pseudo-element has empty alt text; the modal dialog scales 0.96 → 1 over 250 ms and back over 150 ms (Bootstrap's backdrop fade follows, so it is fully dismissed after about 300 ms), and focus stays in the dialog; the chevron moves 2 px and rotates 8° on hover while links stay 44 px tall.
  - Reduced motion was checked by reading the code (every snippet has its guard, and `app.js` skips the panel reveal), not by emulating the setting in a browser.
  - The project `pytest` suite was not run.
- **Also adjusted:** the advisory confirmation check travels 12 px instead of the shipped 40 px, so it rises inside its 3.5 rem circle.
- **Known limits:**
  - Hero copy starts hidden until `app.js` runs. With scripting off, a `<noscript>` style shows it. If `app.js` fails to load while scripting is on, hero lines stay hidden, so keep `app.js` in the base layout in P7.
  - The transitions.dev library may be used in commercial products but not redistributed as a kit (see the header of `motion.css`).
- **Owner decision (2026-12-07):** approved the motion and the compact card heights.
- **Requested next action:** none for this revision. No commit, push or merge has occurred.

## 2026-12-07 P3 account prototypes on the approved P4 contract · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system` from `f31076d` · uncommitted. `develop` is at `bf910d4` (P4 merged); this branch has not been synchronized yet.
- **Contract:** the owner-approved [accounts and workspace contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md) (D-029) was read from `develop` (read-only, `git show`). No Python, settings, URLs, authentication logic or workspace authorization was changed, and no live account workflow was wired.
- **Scope completed:**
  - **`prototypes/auth_pattern_prototype.html`** now has one panel per signed-out route or state: log in, register, check email, resend link, verify link, verify failure (400), verified, reset request, new password, reset link invalid, reset complete, closure requested, and too many attempts (429, proposed).
    - Every form uses `method="post"` and `{% csrf_token %}`.
    - Field names match the contract exactly: `username` for the login email, `password`, `next`, `email`, `password1`/`password2`, `new_password1`/`new_password2`.
    - Copy stays generic, so no screen reveals whether an address has an account. The verify failure uses one message for a bad link and a wrong password.
  - **`prototypes/account_settings_prototype.html`** has separate panels for settings, change password, password changed and request closure, matching the three routes.
    - Field names: `first_name`, `last_name`, `old_password`, `new_password1`, `new_password2`, `password`.
    - The workspace row was removed, because settings views receive no `workspace` context.
    - Closure is now its own step with the current password. Its panel says sign-in ends and records are kept.
  - **Log out** is a POST form with CSRF everywhere: the sidebar, the mobile menu and the dashboard user menu. `button.bz-sidebar-link` and `.dropdown-item` buttons look the same as the old links. A prototype-only `data-bz-prototype-get` hook in `app.js` lets the static preview follow the form; remove it in P7.
  - New styles: `.bz-settings-links` and `.bz-card-danger`. `.btn-danger` and `.btn-outline-danger` now use danger-700.

**P7 integration plan (proposed; Codex to confirm):**

1. **Template ownership.** Restyle the functional templates in place rather than adding new names, so no view changes:
   - `p4_accounts/base.html` extends `layouts/base.html`.
   - `form.html`, `login.html`, `verify.html`, `reset_confirm.html`, `settings.html` and `notice.html` take the markup of the matching prototype panel.
   - `p4_workspaces/home.html` becomes the app shell.
   - Because the files live in the app-local `templates/` folders, Codex should agree which side edits them, or move them to the shared `templates/` tree with the same names.
2. **Context use.**
   - Read `form` fields and errors, plus `heading`, `next`, `validlink`, `invalid` and `detail`.
   - Read only `pk`, `name` and `status` from `workspace`, and only on workspace views.
   - Never print tokens, `uidb64` or reset URLs.
   - Analytics must not run on identity pages, since they are no-store and no-referrer.
3. **Per-route copy.** Views set `heading` ("Sign in", "Create account", …). The prototypes say "Log in" to match the public navigation. Proposal: the templates keep showing `{{ heading }}`, and Codex aligns the strings to the prototype copy ("Log in", "Create your account", "Verify your email", "Reset your password", "Choose a new password", "Request account closure"). Otherwise the frontend keeps the backend strings.
4. **429 page.** `IdentityRateLimitMiddleware` returns plain text today. Proposal: render a `429.html` template, styled like the error pages, with the generic copy in the prototype's "Too many attempts" panel. Keep `Retry-After` and `no-store`. This needs a small backend change by Codex.
5. **Generic 404.** Unauthorized workspace access already reuses `templates/404.html` ("Page unavailable"), which names no workspace or account. No change is needed.
6. **Navigation.**
   - Sidebar and user-menu log out: set `action="{% url 'accounts:logout' %}"` and drop `data-bz-prototype-get`.
   - "Account settings": `{% url 'accounts:settings' %}`.
   - Dashboard: `{% url 'workspaces:home' %}`.
   - Public "Log in" and "Start free diagnostic": `accounts:login` and `accounts:register`.
7. **Suspended workspace.** Settings stays reachable while a workspace is suspended. The app shell should then hide the workspace links and show a neutral notice. The P3 dashboard "payment restricted" state is the closest pattern. The status values need confirming against `workspace.status`.

**Synchronization with `develop` (needs owner authorization):**

- `develop` changes 42 files since `f31076d`. Only `HANDOFF.md` and `PROJECT_STATUS.md` overlap with this branch, and no template, static or design file does. `DECISIONS.md` gains D-026–D-029 with no overlap.
- Git will not merge into this uncommitted working tree, because both overlapping files have local edits. Proposed steps:
  1. Commit the P3 work on `frontend/p3-design-system` as one checkpoint.
  2. `git merge develop`. Keep both sides in `HANDOFF.md` and `PROJECT_STATUS.md` (develop's P4 entries first, then the P3 entries) and take develop's phase table.
  3. Re-render the previews, run `manage.py check` and the test suite, and rerun the browser audit.
- Nothing will be pushed.
- **Tests run:** the preview audit at 375, 768 and 1280 px on all 17 pages, and per-state checks of the account prototypes (one `h1` in every state, every input labelled, no duplicate IDs, log-out forms present). The project test suite was not run.
- **Requested next action:** the owner authorizes the checkpoint commit and the merge of `develop`. Codex confirms or counter-proposes items 1, 3 and 4.

## 2026-12-07 P3 synchronized with develop · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system`. P3 checkpoint `d31b4fd`, then merge `7dabf9d` of `develop` at `2a730ab` (P4 and P5A). Owner-authorized. Not pushed.
- **Merge:**
  - Only `HANDOFF.md` and `PROJECT_STATUS.md` conflicted. Both sides were kept, with develop's entries first, and develop's phase table was taken with the P3 row updated.
  - No template, static or design file overlapped. The 84 incoming files are backend, contracts, settings, `pyproject.toml` and `uv.lock`, all unchanged by P3.
- **Left out of the checkpoint (owner decision, as before):** `docs/design/references/` (third-party images) and the generated `docs/design/preview/*.html` with its `preview/static/` copy. They remain untracked on disk; `render_previews.py` regenerates the previews.
- **Tests run on the merged branch (uv 0.13.13, CPython 3.13.18, test settings):**
  - `uv lock --check`: ok.
  - `ruff check` and `ruff format --check`: pass.
  - `manage.py check`: no issues.
  - `makemigrations --check`: no changes.
  - `pytest -m "not django_db"`: 33 passed.
  - The live `/` and an unknown URL render through the project URLs with the P3 base layout (200 and 404, one `h1` each), and every P3 template compiles under the project settings.
  - The preview browser audit passes on all 17 pages at 375, 768 and 1280 px (2,182 text nodes, one `h1` in every state).
- **Fixes after the merge (uncommitted, awaiting your go-ahead):**
  - The first audit rerun flagged hero lines at 1.00:1. The browser pane was unfocused and producing no frames, so CSS transitions stayed frozen at their start state.
  - `app.js`: the texts reveal now has a 250 ms timer fallback alongside its double `requestAnimationFrame`, so hero copy never waits on a frame.
  - `_audit_runner.js`: waits for the reveal to settle, then jumps transitions to their end before measuring contrast on the resting state. Motion is verified separately.
- **Not run:** the 36 PostgreSQL-backed tests and the worker smoke check. The only running PostgreSQL/Redis stack belongs to the backend worktree. Using it would have meant reading that worktree's private `.env` and creating test databases on Codex's cluster. This worktree's `.env` has no database password, and a second Compose stack would collide with the shared project name. Run them in the backend worktree, or authorize a separate local stack here.
- **Next for P3:** check the ingestion prototype against the newly merged, approved [ingestion contract](docs/contracts/INGESTION_CONTRACT.md) and [analytical data contract](docs/contracts/ANALYTICAL_DATA_CONTRACT.md), as was done for accounts.

## 2026-12-07 P3 ingestion prototype on the approved P5A contracts · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system` at `7dabf9d` · uncommitted.
- **Contracts:** the owner-approved [ingestion](docs/contracts/INGESTION_CONTRACT.md), [canonical shipment schema](docs/contracts/CANONICAL_SHIPMENT_SCHEMA.md) and [analytical data](docs/contracts/ANALYTICAL_DATA_CONTRACT.md) contracts (D-033). `apps/ingestion` was read, never edited. No Python, settings, URLs or validation rule changed.
- **Scope completed:** `templates/ingestion/upload_wizard_prototype.html` was rebuilt (preview `ingestion.html`).
  - **Panels.** One per route or version state: datasets, versions, upload, upload error (400), proposed 413, select worksheet, confirm mapping, mapping error (400), validation pending, review, review blocked, processing failed, ready, and action conflict (409).
  - **Fields and choices.** Generated from `apps.ingestion.forms.MappingForm` itself: all 41 `column_<field>` selects, every option value and label, the ambiguity help text, the hidden `revision` and the required `shipper_confirmed`. A script diff of the page against the form finds no extra or missing name and no choice mismatch.
  - **Charge basis.** Rendered as radio cards with the backend labels. Each card adds one line saying what that answer makes possible, taken from the schema rules; the page never adds up components.
  - **Review.**
    - Shows raw, accepted and excluded counts.
    - Exclusions appear in their own table, each record once; overlapping issue counts are in a separate list with that difference stated.
    - Each issue shows its severity, message, correction, field, `rule_id` and sample source rows, all copied from `validation.py`.
    - Capability coverage reads "n of 1,284"; unsupported capabilities say "Not available", never 0.
    - The finalize form has the hidden `review_token` and the `accept_exclusions` checkbox.
  - **Blocked review.** The scenario is a real backend outcome: slash dates validated with the default ISO order give `date_format_unconfirmed`, `invalid_date` and `no_accepted_rows`, with no finalize form.
  - **Removed invented content.** The reversed mapping, the "Rates disabled" heuristic, the invented fuel capability and the "report ready / opportunity candidates" claim are gone.
  - **Motion.** The shimmer and success-check hooks are kept.
  - **Styles.** New ingestion styles were added to `components.css` and the catalog. Mapping groups show a rotating chevron, because a flex `summary` hides the native marker.
  - **Behaviour (`app.js`).** A button or link inside a panel that switches state now scrolls the new panel's top into view and focuses it. Before, "Change mapping" at the foot of the review opened the mapping 4,000 px above the viewport. This applies on every prototype page; tabs are unchanged.

**P7C integration plan (proposed; Codex to confirm):**

1. **Templates.** Restyle `p5a_ingestion/history.html`, `dataset.html`, `upload.html` and `version.html` in place, so no view changes. `version.html` switches on `version.state` and shows the matching panel. Agree with Codex which side edits these app-local templates, as for P4.
2. **Forms.** Render the bound Django forms rather than the prototype markup.
   - Use `form.<field>`, `field.label`, `field.help_text`, `field.errors` and `form.non_field_errors`, so choices and labels always come from the backend.
   - Keep `{{ mapping_form.revision }}` and `{{ finalize_form.review_token }}` as hidden inputs.
   - The mapping groups (`<details>`) are a frontend grouping of the backend fields. A group opens when it holds an ambiguous field or a bound error.
   - The charge-basis radios use `charge_basis` choices minus the empty one.
3. **Counts and coverage.**
   - Read `version.raw_count`, `accepted_count` and `excluded_count`, plus `validation.exclusions`, `validation.issues` and `capabilities`.
   - Show `eligible_rows` "of" `accepted_rows`. When `status` is `unsupported`, show "Not available" and the `reason`, never `eligible_rows`.
   - `structural_only` shows as "Structure only" with its limitation. Coverage percentages are computed in the template only for display.
4. **Exclusion acceptance.** Show `accept_exclusions` with `required` only when `excluded_count > 0`. The server still enforces it and answers 409 "Review and explicitly accept the row exclusions."
5. **HTTP responses.**
   - **400:** re-render the bound form with the error summary at the top.
   - **409:** show `action_error` in an alert above the version's current state.
   - **413:** proposed `413.html`, styled like the error pages with the copy in the prototype panel. Today `upload` returns plain text, so this needs a small backend change by Codex.
   - **404:** the existing generic `404.html`. It names no workspace or dataset.
   - **405:** no page. The UI only posts to POST routes and only links to GET routes, so a 405 needs a crafted request, and Django's empty response is acceptable.
6. **Pending state.** The prototype says "reload to see the result." A small poll of the version page, or a meta refresh while `pending`, would be a P7C enhancement; it needs no new endpoint if it reloads the same URL.
7. **History context (proposed backend addition).** `history` provides dataset names only. Showing each dataset's latest version state and counts there would need Codex to add them to the context. Until then the prototype lists names, as the contract allows.
8. **Labels (proposed backend change).** `forms.label()` capitalizes raw values, so the form shows "Usd", "Ltl", "Mi", "Ft3" and "Shipment id". The prototype shows these verbatim. Proposal: Codex adds entries to `forms.LABELS`, for example "USD", "LTL", "mi", "ft³" and "Shipment ID", so the frontend keeps rendering backend labels unchanged.
9. **Workspace scope and CSRF.**
   - Build every URL from `workspace.pk`, `dataset.pk` and `version.number` with `{% url 'ingestion:…' %}`, and never accept IDs from a query string.
   - Keep `{% csrf_token %}` in every POST form: upload, replace, worksheet, mapping, finalize, retry and reprocess.
   - Link the original file only through `ingestion:source`, which checks the workspace again on download.
   - Keep the views' private-page headers: no third-party scripts or analytics on these pages.
10. **Worksheet change.** `worksheet_form` is also provided in the `mapping` state, so the prototype puts a compact worksheet selector in the source preview.
11. **Unused context.** `validation.field_presence` and each issue's `affected_capabilities` are not shown yet. They could later explain why a capability is partial, but they are left out to keep the review readable. Codex should say if either is required.
12. **Capability labels.** Plain names such as "Total freight spend" are frontend copy keyed by capability ID. The ID stays visible beneath each label for traceability. Codex to confirm or supply canonical display names.

- **Tests run:**
  - Previews re-rendered. The browser audit passes on all 17 pages at 375, 768 and 1280 px: 3,866 text nodes checked, one `h1` in every state, no text contrast failures. The runner checks text only; see the design audit below for non-text contrast.
  - A second script compares the page against `validation.RULES`, `capabilities.DEFINITIONS`, the `State` labels and `parsing.ERRORS`.
    - Every rule message and correction shown is verbatim, and so is every unsupported or structure-only reason and every state chip.
    - Supported capabilities show only the coverage limitation, because their backend `reason` is empty.
  - The sample figures follow the capability predicates: spend is 1,284 accepted minus 4 negatives; lanes, carriers and screening subtract disjoint sample groups; cost per distance assumes the "actual" distance basis stated in the ready scope.
  - `pytest -m "not django_db"`: 33 passed. The PostgreSQL tests were not run, as before.
  - Ingestion page checks:
    - no duplicate IDs;
    - every input labelled;
    - every `aria-describedby` and `aria-labelledby` target exists;
    - two hidden `revision` inputs and one `review_token`;
    - `{% csrf_token %}` in all 9 POST forms;
    - names and choices match `MappingForm`.
- **Requested next action:** the owner reviews `ingestion.html`. Codex confirms or counter-proposes items 1, 5 (413), 7, 8, 11 and 12. Nothing is committed; a checkpoint commit waits for owner authorization.

## 2026-12-07 P3 ingestion design audit · Claude Code to owner

- **Date, sender, receiver, phase, branch:** 2026-12-07 · Claude Code → owner · P3-CL · `frontend/p3-design-system` at `7dabf9d` · uncommitted. No code changed by the audit.
- **Method:** the design-auditor skill (v1.2.13, installed in the user's Claude skills, not the repo) on `upload_wizard_prototype.html`, `components.css`, `base.css`, `tokens.css` and `app.js`, with measurements in the preview at 375 px and desktop. Scores: overall 55/100, accessibility 70/100, ethics 100/100, usability 94/100.
- **Measured findings (system-wide unless noted):**
  1. **Control boundaries under 3:1 (WCAG 1.4.11).**
     - Unchecked checkboxes and radios, and the mapping-grid `form-select-sm` selects, keep Bootstrap's `#dee2e6` border: 1.30:1 on white.
     - `.bz-field` inputs and selects use `#b7c1ce`: 1.82:1.
     - A darker control-border token is proposed. For example, `#7A8699` measures 3.7:1.
  2. **Focus ring.** `--bz-focus-ring` is a 45% alpha blue that measures 1.82:1 on white and 1.80:1 on the page background. It is the only focus cue on buttons and links. A solid two-layer ring is proposed: a white gap, then `--bz-blue-600` (6.05:1). This was computed from the CSS; it was not viewed under real keyboard focus, because the preview pane had no focus.
  3. **Required marking.** Only the four required columns carry a "Required" chip. Fourteen other required fields have no marker.
  4. **Submit feedback.** Upload, worksheet, validate, finalize and reprocess have no in-progress or double-submit guard. This is for P7C.
  5. **Download links.** The nine "Download original file" links are `href="#"`; P7C wires them to `ingestion:source`.
  6. **Inline widths.** Nine inline `max-width` styles should become a measure utility.
  7. **Mapping grid.** It uses Bootstrap defaults: a different border and radius, and a checked state in Bootstrap blue rather than the brand blue.
  8. **Tips:**
     - `code` inside `.form-text` renders at 10.5 px.
     - `summary` is missing from the `base.css` focus list.
     - The status line needs `role="status"` if P7C adds the pending poll.
     - Retry is shown before it can succeed.
     - The 31 px selects pass WCAG 2.5.8 but are under the 44 px touch guidance.
- **Passed:**
  - Reflow at 375 px in all 13 states, with no page-level horizontal scroll.
  - Text contrast.
  - Both attestation checkboxes are unticked by default, with no dark patterns.
  - The shimmer duplicate layer is silent to screen readers.
  - Reduced-motion guards are in place.
- **Not scored (scaffolding or backend-owned):**
  - The preview state switcher uses `role="tab"` without tab panels or arrow keys. It is preview chrome only.
  - Prototype buttons are `type="button"`.
  - The labels "Usd" and "Shipment id" are covered by P7C item 8.
  - The backend's "row exclusions" wording differs from "records" on the screens; this is proposed to Codex.
- **Fixes applied (owner approved items 1 to 3; CSS, docs and prototype templates only):**
  1. **Control borders.** The new `--bz-control-border` token (`--bz-gray-500`) is the resting border of every `.form-control`, `.form-select` and `.form-check-input`, inside `.bz-field` or not. Measured in the browser: 3.9:1 on white and 3.7:1 on gray-50. Bootstrap's checked, focus and invalid borders still apply.
  2. **Focus ring.** `--bz-focus-ring` is now `0 0 0 2px white, 0 0 0 4px --bz-blue-600`: 6.05:1 on white, 5.7:1 on gray-50.
     - A new `--bz-focus-ring-inset` replaces `inset var(--bz-focus-ring)` on the homepage index rows.
     - `base.css` now also covers `summary`, `.form-control`, `.form-select` and `.form-check-input` on `:focus-visible`. Keyboard testing showed that Bootstrap's `.form-select:focus` had outranked the element selectors, so controls outside `.bz-field` showed Bootstrap's faint ring.
     - Verified by real Tab presses: the mapping selects, the group `summary` and a link on the navy advisory band, where the white gap keeps the ring visible.
  3. **Required marking.** Every required field in the ingestion prototype now has the "Required" chip, 37 chips in all: 43 `required` controls, with the charge-basis radios marked once in their legend. No optional field has one. The advisory inquiry's name and email got the same chip. The convention is written in DESIGN_SYSTEM.md and the catalog: forms where every field is required, such as auth, can omit it.
- **Tests after the fixes:**
  - The preview audit passes on every state at 375 and 1280 px, 3,928 text nodes.
  - A script check finds every `required` control marked and no chip on an optional one.
  - `pytest -m "not django_db"`: 33 passed.
- **Still open from the audit:** items 4 to 8 (submit feedback and download links for P7C, inline widths, the mapping grid's Bootstrap checked colour, and the tips).
- **Requested next action:** the owner reviews the new focus ring and borders. They are visible on every page. Committed in `5cea1f9` on owner authorization; not pushed.

## 2026-12-07 P5B contract review of the analytics prototypes · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system` at `5cea1f9`. Read-only review: no code changed and develop was not merged.
- **Contracts read:** read from `develop` (`4065611`) with `git show`. They are not yet on this branch: `ANALYTICAL_METRIC_REGISTRY.md` (metrics-1), `ANALYTICAL_EVIDENCE_CONTRACT.md` (evidence-1, screen-1, monthly-1) and `ANALYTICS_INTERFACE_CONTRACT.md` (D-037, D-038).
- **Scope:** `templates/reports/report_prototype.html` holds most of the gaps. `dashboard_prototype.html` and `opportunity_list_prototype.html` show savings estimates, which belong to P5C/P5D, not P5B.

**Where the report prototype conflicts with P5B (all figures are synthetic; line numbers refer to `5cea1f9`):**

1. **"Total spend" (lines 35, 42).** The registry has no total spend. The figure is `gross_charges`: observed nonnegative inclusive charges with `financial_coverage`, and "No net or completeness claim." It should be labelled as gross observed charges, with eligible / accepted shown.
2. **"+4.1% vs Q2", "+2.3% vs Q2" (lines 44, 51).** The engine offers no cross-version comparison. `monthly-1` compares adjacent observed months within one version only.
3. **Invented metrics:**
   - "Fuel efficiency" and "Fuel volume present" (lines 62–65, 82).
   - "Avg. transit (days)" (line 157).
   - "Damage claims" (line 190).
   
   None of these are in metrics-1 or shipment-v1.
4. **Weekly spend against a "Planned budget" (lines 96–128).** Series exist only by shipment date or month (`C`), and no budget exists in the data. A replacement would be monthly `gross_charges`, each month with its coverage.
5. **Charge components (lines 206–242).**
   - The four shares add to 100% and the amounts add up to "total spend". The registry forbids adding components to gross.
   - The available figures are `base_charges`, `fuel_charges`, `accessorial_charges` and `other_charges` as separate sums, plus `fuel_exposure` and `accessorial_exposure` as ratios over the same rows. No base or other exposure is defined.
6. **Negative adjustments are not shown at all.** The `negative_*_count` / `negative_*_value` pairs must appear separately from gross, and the categories may overlap.
7. **Carrier and lane tables (lines 131–167).**
   - The "at least 15 comparable shipments" rule and the "Sufficient / Small sample" chips are invented. The registry minimum is 1, and statistical minimums are per metric.
   - Missing:
     - unattributed rows (`carrier_unidentified_*`, `lane_unidentified_*`);
     - shipment-based concentration (`carrier_hhi`, `carrier_top_share`, labelled "shipment-based HHI");
     - truncation from `group_coverage` (identified / groups / shown).
   - A lane key carries country, region or postal code, and city at both ends.
   - The table must not be summed into a network total.
8. **Delivery (lines 169–204).**
   - On-time is shown, but completion (`completion_rate`, `completion_coverage`) is missing. The two need separate labels: completion is not carrier failure, and on-time is not completion.
   - `status_conflict_count` and the delay metrics are missing.
9. **"Anomaly evidence" (lines 244–256).**
   - A red "Observed fact" chip is paired with an accessorial-gap "hypothesis" that implies an unnegotiated schedule.
   - `screen-1` findings are IQR/MAD flags on inclusive charges within exact peer cohorts. Each needs its method, fences, deviation, cohort size and limitations. They are "Investigate only", never overcharges.
   - `matched_cost_gap` covers total charges, not accessorials, and is "Descriptive, terms unverified."
10. **Evidence context missing.** Currency, reporting period, `metrics-1` / `evidence-1` versions, the run's identity and state, and the "Always display limitations" block are absent.
11. **Processing states missing.** The P5B run lifecycle needs its own states:
    - start confirmation with the required checkbox;
    - queued and running, refreshed for status;
    - failed with the safe codes `queue_unavailable`, `authorization_changed` and `processing_failed`, with no exception text;
    - resubmit once failed or stalled for 5 minutes.
12. **Opportunities, savings ranges and AI narrative.** This covers report lines 258–317, the dashboard KPI at lines 71–73 and the opportunity list. They depend on P5C/P5D/P6 contracts that do not exist yet. Under P5B the AI line "Spend grew faster than volume this quarter" is also a cross-period claim with no backing evidence.

**Proposal:** in P3, as was done for P5A, rebuild `report_prototype.html` on metrics-1 and evidence-1.
- **Labels:** the metric IDs and labels follow the registry, and every shown value carries coverage.
- **Unavailable values:** shown as "Not available" with a reason, never 0.
- **States:** the run states are added.
- **Opportunity section:** marked "awaiting P5C contract" rather than removed.

Frontend never recalculates a KPI. Shares, percentages and coverage are formatted from the backend's decimal strings only. This needs owner authorization, and preferably a sync of `develop` into this branch at the clean `5cea1f9` checkpoint, so the contracts sit beside the templates.

**Questions for Codex:**
- display names for the 76 metric IDs;
- whether P7D will receive grouped detail and findings, or network scalars only, as on the temporary page;
- the top-N projection plan before final report release.

## 2026-12-07 P3 report prototype rebuilt on the P5B contracts · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system`. Base: `a529947`, the owner-authorized merge of `develop` `4065611`. The work is uncommitted and nothing is pushed.
- **What changed:**
  - `templates/reports/report_prototype.html` was rebuilt from real `apps.analytics.engine.analyze` output on synthetic shipments. The shipments reproduce the ingestion prototype's ready version 2: 1,310 raw rows, 1,284 accepted, USD, Jul 1 – Sep 30, 2026.
  - The generator is now in the repository at `docs/design/tools/p5b_report/` (README, `run_engine.py`, `gen_report.py`). It is seeded, and a rerun reproduced the evidence and the template byte for byte. `run_engine.py` imports `apps.analytics` and `apps.ingestion.mapping` (Codex-owned) read-only. It writes only to the output folder you give it.
  - New styles are in the "Freight analysis" block of `components.css`; see COMPONENT_CATALOG.
  - No analytics Python, metric definition, view, URL or setting changed.
- **How the 12 review items were resolved:**
  1. Gross observed charges, with coverage.
  2. No cross-version deltas; only adjacent months within the version.
  3. Invented metrics removed.
  4. A month table replaces the weekly budget chart.
  5. Components shown separately, never summed.
  6. Negative adjustments shown in their own table, not summed.
  7. Carrier and lane tables carry truncation captions, unattributed rows and shipment-based concentration.
  8. Completion and on-time are separated, with a callout.
  9. Screening flags are "For investigation", with method, threshold, deviation and cohort size. The matched-carrier gap is "not a saving".
  10. Scope and the `limitations` list are shown verbatim.
  11. Seven run states, including the safe failure codes and the five-minute restart path.
  12. Opportunities, AI, PDF and the free-vs-paid example are removed. A "Not part of this analysis yet" card names P5C, P5D and P6.
- **What the dataset really supports:** the ingestion dataset maps no delivery clock, no charge components and no load type. So on-time, components and peer screening show "Not available" with the backend's reason. Findings appear only in a dashed "layout example" from a separate labelled synthetic run of 44 loads.
- **Rendering rules for P7D** (what the prototype does; please confirm):
  - Format only. Parse decimal strings with `Decimal` and round once, half-even. `null` shows "Not available" plus the last `limitations` entry, never 0.
  - Coverage reads "eligible of accepted shipments".
  - Two different denominators are labelled differently:
    - `shipment_share` and `gross_share` are over all accepted shipments ("Share of all shipments").
    - `*_top_share` and `*_hhi` are over identified shipments ("Share of identified shipments").
  - monthly-1 `percent` is already a percentage (`100 * delta / before`). Do not multiply it by 100; an earlier draft did and showed +582.7% for +5.8%.
  - Changes in rates show only the change in points; the relative change is shown as "—".
  - Lane keys render as "City, Region, Country → …", with a visually hidden "to".
  - Every label, ID and source value is escaped.
- **Verification:**
  - The preview audit passes on all 17 pages at 375, 768 and 1280 px: 4,924 text nodes, 0 issues.
  - All seven report states fit at 375 px with no horizontal overflow, and all 12 report tables fit at 1280 px.
  - There are no duplicate IDs and no unlabelled controls.
  - The lock check, Ruff (lint and format), `manage.py check`, the migration check and 55 non-database tests all pass on the final tree. The PostgreSQL tests were not run. Ruff excludes `docs/`, so the generator scripts are not linted.
  - **Escaping test:** markup was injected into a carrier key, lane and cohort cities, cohort mode and load type, matched-carrier keys, run, comparison and finding limitations, and the currency. The generated page contains no raw markup; all 12 injected values render escaped.
- **Prototype-only copy, and expected rounding:**
  - "This version has no load type, so no shipment could join a matched cohort" is written by hand. evidence-1 gives `peer_rows` 0 and a limitation, not the cause. P7D should show the limitation, or Codex could add a reason.
  - The matched-carrier gap ($123.81) is one cent away from the difference of the displayed means ($2,773.07 − $2,649.25 = $123.82). Each figure is rounded once from the backend's value, as format-only rendering requires.
  - The dashboard's "Free diagnostic · View" link now opens the full analysis, because there is no free-diagnostic view yet.
- **Open for Codex and the owner:**
  1. **Display names.** The `LABELS` dict in `gen_report.py` is a frontend proposal for the metric display names. Please adopt or correct it.
  2. **Scope of P7D.** The interface contract says the temporary page projects network results only, and that grouped detail, findings and comparisons remain internal. The prototype shows all of them to make the layout reviewable. P7D needs a decision on which sections ship.
  3. **Source rows.** Findings show `source_row`, a row number in the customer's own file. Is showing it to the workspace's users acceptable under "protect private provenance"?
  4. **Top-N.** We need the top-N projection plan before final release. Grouped tables already show their `group_coverage` truncation.
  5. **Older figures elsewhere.** The dashboard, homepage and opportunities still show the older $1,842,300 spend and P5C-style savings ranges. They are out of P5B scope and wait for their phases.

## 2026-12-07 P5C contract review of the prototypes · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system`. This is a read-only review: no template, CSS or script changed, develop was not merged, and the uncommitted P5B report rebuild was left as it is.
- **Contracts read:** read from `develop` `0137d0e` with `git show`: allocation-1, scenario-1, optimization-1 and the optimization interface v1 (D-042, D-043). Also read: `apps/optimization/forms.py`, `screening.py`, the engine's result keys and the temporary `p5c/` templates.

**Where current prototypes conflict with P5C (all figures are synthetic):**

1. **Annualized savings.** "$46K–$61K" and "$12K–$19K est. annualized, not realized" appear on opportunities, dashboard and homepage. The dashboard KPI "Estimated potential savings $118K–$156K" is the same kind of figure. allocation-1 says "No extrapolation, annualization, recovery or realized benefit is established." A P5C result is a signed, conditional difference for one planning period under supplied rates and demand. None of these figures can come from P5C. Whether P5D may produce any range is still open: P5D-C is not approved.
2. **Opportunity types outside the model.** "Consolidate LTL shipments" is routing and consolidation, and the model has "No routing, forecast or automatic dispatch". "Renegotiate accessorial charges" relies on charge components, but the model prices inclusive cost only. P5C covers one decision: how whole shipments in exact cohorts are allocated among confirmed carrier offers.
3. **Evidence badges.** The badges read High, Moderate and Insufficient evidence. P5C instead has:
   - levels: 1 historical screening, 2 conditional (normal self-service), 3 independently supported (operator-provisioned review register only);
   - outcomes: screening, insufficient_evidence, optimal, feasible, infeasible, time_limit and the error codes.
   The badges need remapping, and "High evidence" must never stand for an unreviewed conditional result.
4. **Historical inputs.** "Based on current lane volume and rate card" treats history as the source. The contracts forbid that: historical gross never supplies a cost (k), demand is supplied independently, and history alone produces no allocation.
5. **Homepage headline and copy.** "Freight savings you can trace to the shipment" and "every savings estimate" are marketing claims. The contract language is "conditional differences never establish realized savings". This is an owner decision on positioning, not a P3 fix.
6. **Report card.** The report's "Not part of this analysis yet" card still names P5C as a future contract. P5C is now approved, but as a separate flow (screening → scenario → execution), not a report section. The copy needs a small update once the rebuild is committed.

**Proposal for the P7D guided scenario wizard.** It maps one to one to scenario-1; customers never see JSON.

1. **Analysis and readiness.** The customer picks a completed analysis, then starts or reopens the exact-cohort screen.
   - Show accepted, eligible and excluded rows, financial rows and historical gross (with its own period label).
   - Show cohorts with alternatives: the readable definition (lane, mode, equipment, weight, distance…), carrier counts, means and their range.
   - Insufficient evidence gets the backend's explanation.
2. **Plan scope.** The customer sets a start and end date (inclusive) and records assumptions and provenance. Currency comes from the analysis; basis (inclusive) and unit (shipments) are fixed.
3. **Cohorts.** The customer selects screening keys and enters planned demand per cohort, labelled "planned shipments, not history".
   - Service is either "On-time basis points" or "Not applicable". The latter turns off target, qualification and quality together.
4. **Carrier offers per cohort.** Each offer collects eligibility, cost, source, reference, effective and expiry dates covering the plan, capacity, minimum, share, quality, and the current (baseline) shipments.
   - Every optional constraint is an explicit choice between "Not applicable" and a value, never a blank. This maps to the literal `na`.
   - The baseline must cover demand exactly; the server validates it.
   - The customer can add an unseen carrier, with its own eligibility and cost evidence.
5. **Network capacity.** One total per carrier, or "Not applicable".
6. **Sensitivities.** Up to four variations, each changing one field and requiring a written assumption.
7. **Review and confirm.** Show the bound values and the exact confirm label from `ScenarioForm`, then submit with the signed revision. Any edit returns to review.

**Proposal for results:**
- **Outcome wording.** The label distinguishes "Optimal (proven by the solver)", "Feasible, optimality not proven", "Infeasible" (with diagnostics and no automatic relaxation), "Time limit, no validated plan", and insufficient evidence.
- **Allocation before and after.** A table per cohort and carrier showing baseline shipments, scenario shipments and the change.
- **Constraints.** A table for capacity, minimum, share, network use, modeled service against target and demand residual, each with its slack. A negative slack is shown as a breach.
- **Baseline problems first.** Baseline violations appear prominently before any difference. With `infeasible_baseline`, no equivalent saving is claimed.
- **Comparison.** Modeled baseline cost, scenario cost, and the conditional difference with its sign kept (negative differences shown as such). The percent is "Not available" when null.
- **Historical gross.** Always kept apart from the modeled costs, with its own period and population.
- **Unknown costs.** "Transition and implementation costs: not included, unknown" is always shown.
- **Sensitivities.** Each appears as its own result, with its change and rationale and no probabilities.

The frontend never solves, recomputes slack or rebuilds evidence; it formats the evidence's decimal strings only.

**Questions for Codex:**
1. Will the P7D wizard post Django form fields that the backend assembles into scenario-1, or must the frontend build the JSON? We propose server-side assembly, so that there is one validation path and no client-side contract logic.
2. May inputs be entered as percentages and converted to integer basis points? This would cover share, quality, target and qualification. Exact for up to two decimals; otherwise collect basis points directly.
3. What is the human-readable cohort label? Screening keys are hashes. Is `definition` (lane, mode and the peer fields) the label to show, and which fields can be null?
4. What are the allowed values of offer `source` (quote, contract, hypothesis…)?
5. Can the screening groups and results be paginated or summarized for P7D? The detail view paginates `groups`; we need the plan for 30 cohorts × 200 alternatives.
6. How should P5D link opportunities to optimization runs? Run ID, version, level, outcome and signed difference are the retained fields.

**Prototype plan, needs owner authorization:** after the P5B rebuild is committed and develop (`0137d0e`) is synced at that clean checkpoint, draw a carrier-allocation prototype with these states:
- screening, insufficient evidence;
- wizard steps, validation error (400), review and confirm;
- queued and running;
- optimal, feasible, infeasible (including an infeasible baseline), time limit;
- failed.

Its figures would come from real allocation-1 output on synthetic inputs, as was done for P5B; `tests/test_p5c_math.py` provides worked inputs. Until P5D-C is approved, the opportunities page, the dashboard savings KPI and the homepage savings figures stay as they are, labelled as pre-contract illustrations.

## 2026-12-07 P5C frontend prototype · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system`.
  - `188b5d5` commits the P5B rebuild and the P5C review.
  - `bbddd7e` merges `develop` `0137d0e`; hosted CI passed.
  - The prototype below was committed on 2026-12-08 on the owner's authorization.
- **Scope and evidence:** a limited design checkpoint, not P7D. See the [P5C frontend handoff report](docs/design/P5C_FRONTEND_HANDOFF_REPORT.md) and the screenshots in `docs/design/screenshots/p5c/`.
- **Allocation prototype** (`templates/optimization/allocation_prototype.html`, preview `allocation.html`): four states, `#readiness`, `#configure`, `#results` and `#infeasible`.
  - Built from real `services.compute` output on 170 synthetic shipments and a synthetic Q1 2027 plan.
  - Only `ready_shipments` was replaced by an in-memory stand-in.
  - Nothing is solved or assembled in the frontend.
- **Homepage:** the owner's headline and copy are used and the annualized ranges are removed. The hero shows the real conditional scenario: one quarter, not realized, transition costs unknown. "Anatomy of a result" labels observed, descriptive and modeled figures.
- **Files changed:** templates, CSS (`components.css` allocation classes plus `.table-responsive { position: relative; }`; a `motion.css` reveal failsafe), preview tooling and docs. No backend file changed.
- **Contracts:** allocation-1, scenario-1, optimization-1, interface v1. No backend field was invented. Wizard field names are proposals. Offer source values are not hard-coded.
- **Tests:**
  - Lock, Ruff, format, Django check and migrations are clean; 90 non-database tests passed.
  - The audit of 18 pages at 3 widths is clean.
  - The 4 allocation states show no overflow, duplicate IDs or unlabelled inputs.
  - Escaping holds.
  - Evidence and template are byte-identical on a second run.
- **Questions for Codex:**
  1. The allowed offer `source` values.
  2. The readable group projection: which `definition` fields are guaranteed or nullable, and the directional lane wording.
  3. The wizard field names for server-side scenario-1 assembly.
  4. Percent to basis points: conversion and rounding on the backend, up to 2 decimals.
  5. Server-side group ordering and 10-per-page pagination with a stable population and persistent selection.
  6. The states not produced by this run: feasible, time limit, failed, insufficient evidence, 400, queued and running.
- **Requested next action:** owner review. No push, merge into `develop`, P7A or P7D without separate authorization.

## 2026-12-08 P3-CL-FINAL · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch:** 2026-12-08 · Claude Code → owner, Codex · P3-CL-FINAL · `frontend/p3-design-system`, merged into `develop` from the integration worktree `D:\djangoizanalytic-v2`.
- **Acceptance:** the owner accepts P3 (D-044). Recorded scope and limits:
  - [P3 completion report](docs/design/P3_COMPLETION_REPORT.md)
  - [report prototype specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md)
  - [P5B frontend handoff](docs/design/P5B_FRONTEND_HANDOFF_REPORT.md)
  - [P5C frontend handoff](docs/design/P5C_FRONTEND_HANDOFF_REPORT.md)
- **Ownership (D-045):**
  - Codex owns calculations, evidence assembly, production report generation, PDF services, report persistence, and authorization and entitlements.
  - Claude owns presentation, reusable HTML components, hierarchy, charts, responsive layouts, print styles and accessibility.
  - `docs/design/tools/` stays a development utility that formats approved evidence only.
- **For Codex:**
  - **Decision IDs.** D-044–D-048 are now used by P3-CL-FINAL; please number P5D decisions from D-049.
  - **Labels.** Confirm the `LABELS` display names semantically (D-046).
  - **Report projections.**
    - Provide the commercially prioritized top-N projection.
    - Provide separate free and advanced evidence projections (D-047).
    - Add a reason code for empty peer cohorts if possible.
  - **P5C open questions** in the P5C handoff are unchanged: source enum, group projection, wizard field names, percent conversion and pagination.
- **Integration:**
  - The frontend changes are templates, static files and docs only. No backend model, migration, contract or setting changed.
  - The merge keeps all of `develop`'s backend work and governance history.
  - The rendered previews and the third-party reference images stay out of Git.
- **Tests:**
  - Lock, Ruff, format, Django check and migrations clean; 90 non-database tests passed; the preview audit is clean.
  - The PostgreSQL suite was not run locally; hosted CI on the branch and on `develop` is the gate.
- **Integration result:**
  - Frontend commit `d881983`: hosted CI run 47951010069 passed.
  - Merged into `develop` as `a8c884c` ("Merge branch 'frontend/p3-design-system' into develop") from `0137d0e`.
  - Hosted CI run 47951277403 on `a8c884c` passed, including the full PostgreSQL and Redis suite (144 tests).
  - The merged tree is identical to `d881983`. No backend path changed; only the P3 and P7 status rows were replaced.
- **Next:** `frontend/p7a-public-website` was created from `a8c884c` and published. P7A implementation waits for P7A-CL; nothing merges into `main`.

## 2026-12-08 P5D-C · Codex to owner and Claude Code

Local changes on `backend/p5d-opportunities` from `0137d0e` await owner review. See [completion and verification](docs/architecture/P5D_COMPLETION_REPORT.md), [rules](docs/contracts/OPPORTUNITY_RULE_REGISTRY.md), [evidence](docs/contracts/OPPORTUNITY_EVIDENCE_CONTRACT.md), [priority](docs/contracts/OPPORTUNITY_PRIORITIZATION_SPECIFICATION.md) and [private pages](docs/contracts/OPPORTUNITY_INTERFACE_CONTRACT.md). No changes to shared layouts or dependencies.

P6A may eventually use only approved projected facts. P6B must use the same immutable generation. Preserve missing costs, source caveats, operational validation, signed differences and the unavailable aggregate. P7D needs guided controls, explicit units and accessible review and overlap navigation. Review D-049 through D-051 before accepting these contracts. No P6 work, publication or integration is authorized by this handoff.

## 2026-12-08 · P5C/P5D contract answers for Claude Code and the owner

The [scenario](docs/contracts/OPTIMIZATION_SCENARIO_CONTRACT.md), [optimization evidence](docs/contracts/OPTIMIZATION_EVIDENCE_CONTRACT.md) and [temporary interface](docs/contracts/OPTIMIZATION_INTERFACE_CONTRACT.md) remain the P5C baseline. P5D-C-FINAL approves the six additive requirements below for P7D. Each heading retains the original current-versus-proposed split. No wizard, page-size change or production navigation is deployed.

### 1. Scenario construction

**Current.** [ScenarioForm.clean_configuration](apps/optimization/forms.py) rejects duplicate JSON keys and calls [inputs.cases(payload, currency, limits())](apps/optimization/inputs.py). This is the validation entry point. It checks the envelope and validates the base and each independently expanded variation with validate_case. It returns expanded cases, while the submitted object retains base and variations. [views.create](apps/optimization/views.py) requires a signed revision and explicit confirmation. [services.submit](apps/optimization/services.py) reloads the authorized source, repeats validation and pins the original payload. The worker checks selected keys against the full eligible population.

**Proposed.** Collect business inputs through Django forms and cohort, offer and variation formsets. Bind them to the authorized analysis. A backend adapter should normalize cleaned values into the exact scenario-1 envelope, rejecting duplicate cohort or carrier keys before building maps. Derive currency and fixed semantics from the authorized context. Run cases with current limits, surface Invalid and Size as form errors and retain the original envelope for review. Rebuild and revalidate on POST, verify the signed revision over analysis ID, signature and payload, then call submit with confirmed=True. Changes invalidate confirmation. Browser hints have no authority over eligibility, constraints or feasibility.

### 2. Percentages

**Current.** The JSON validator accepts integer basis points from 0 through 10,000 inclusive for cohort target and qualification and offer share and quality. The same range applies to target and share variations. With service on_time_bps every quality is required. With service na, target, qualification and all qualities must be na. Share, target and qualification otherwise allow explicit na where inapplicable. Counts and monetary rates have distinct validators. P5D service and dependency targets currently accept optional integer basis points.

**Proposed.** Validate plain percentage text with up to two fractional digits before conversion. Use a Django DecimalField with decimal_places=2, max_digits=5 and inclusive bounds 0–100, plus a plain-decimal syntax check. Reject nonfinite values, exponents, excess digits and out-of-range values. Multiply Decimal by 100, verify integrality, then convert to int. For example 95.25% becomes 9525, 0.01% becomes 1 and 100% becomes 10000. Reject 95.251% and 100.01% without rounding. Preserve zero, explicitly inapplicable constraints and omitted optional P5D targets as distinct states.

### 3. Matched group labels

**Current.** [screening.screen](apps/optimization/screening.py) keys screening.groups by identity([context signature, exact peer tuple]). The hash is scoped to the analytical context. [lane_key and PEER_FIELDS](apps/analytics/observations.py) preserve ordered origin and destination endpoints, each stored as country, region, postal, city. Supported model evidence stores screening.selected for its chosen subset. It cannot supply the full group browser.

**Proposed private projection.** For each (key, group) from the authorized screening map, supply these display fields.

| Field | Exact source or derivation |
|---|---|
| group_id | Original map key unchanged. Submit this key to base.cohorts. |
| lane_label | Format definition.lane[0] → definition.lane[1] as city, region, postal, country, skipping blank parts. Keep direction and escape labels. |
| attributes | definition.mode, load_type, commodity, weight_lb, distance_mi, volume_ft3, pallet_count, rate_type and contract_rate_basis. Read distance_basis and currency from pins.context.options. Keep missing attributes unavailable. |
| eligible_shipments | group.rows |
| identified_carriers | Number of distinct keys in group.carriers. These are observed labels, without current eligibility guarantees. |
| carriers | Nested label, rows, gross and mean from group.carriers. Historical amounts provide context only. |

Labels can collide. Use only group_id for selection and never recompute cohort identity from display text.

### 4. Offer source

**Current.** The required JSON string `base.cohorts[group_id].offers[carrier].source` has an existing case-sensitive vocabulary of `quote`, `contract` and `hypothesis`. No additional value is needed. Each offer requires a reference to rate, scope and eligibility evidence, a boolean eligible declaration, a nonnegative inclusive cost string with up to six integer and four fractional digits, and effective and expiry dates covering the entire plan. Base provenance and assumptions and cohort terms are mandatory. References, provenance, assumptions and terms must be printable, trimmed and 1–240 characters long. Syntax validation cannot authenticate a record.

Level 1 is historical screening. Confirmed valid inputs normally support conditional level 2. A hypothesis excludes level 3 for the base. A quote or contract alone cannot establish level 3. A trusted independent review keyed to the exact payload must supply reviewer, rates, eligibility, capacity, service and commitments references. Variations remain level 2 and a cost variation sets the changed source to hypothesis.

**Proposed.** Expose the existing validator vocabulary through one backend-owned choices definition shared with the future Django ChoiceField and rendered form context. Render friendly labels while posting the unchanged tokens. Today the validator uses an inline tuple. There is no separate choices endpoint or new enum.

### 5. Screening pagination

**Current.** optimization:detail sorts screening.groups by canonical key and paginates 20 groups. The worker processes all authorized accepted observations independently of that view.

**Proposed.** Server validates page and page_size, defaults to 10 groups and accepts only 10, 20 or 30. Sort the complete screen by descending sum of observed carrier gross within each group using Decimal, then descending eligible rows, then ascending canonical key. This orders by observed exposure in one currency. It assigns no savings or feasibility rank. Nest all carrier observations within their group, with stable label ordering. Preserve single-label groups for independently supplied offers.

Show total groups from len(groups), alternative_cohorts, accepted, eligible, excluded_rows and financial_rows, plus selected group and shipment counts across all pages. Keep source exclusions separate. historical_gross can include financially eligible shipments outside exact groups. Do not use the current page as a denominator.

Persist explicit selections and entered offers in a private server-side draft scoped to owner, workspace, analysis signature and screening execution. Apply explicit adds/removals by canonical key via CSRF POST, retain off-page entries and reject stale or foreign keys. Reauthorize and validate the full draft on review. Enforce combined demand, cohort, alternative and variable limits across pages. Never infer demand, remove constraints, auto-select a page or truncate a solve to fit.

### 6. Optimization references and P7D navigation

**Current P5D.** [Generation resolution](apps/opportunities/services.py) binds explicit completed execution IDs to the same authorized workspace, owner, analysis and source context. It verifies scenario signatures, model and schema pins, evidence input reference and ordered case inputs. [OPP-03 and OPP-08](apps/opportunities/financial.py) carry the exact execution, scenario signature and zero-based result index. Join to pins.executions by execution and signature for scenario-1, allocation-1 and optimization-1. The immutable snapshot keeps readiness, solver outcome, baseline feasibility, assumptions, limitations and financial classification. Signed model comparisons remain in scenario_assessments. Reviews cannot retarget the evidence. There is no latest-run lookup.

**Proposed.** From opportunities:finding use the [private navigation contract](docs/contracts/OPPORTUNITY_INTERFACE_CONTRACT.md) to open optimization:detail for that execution and focus its exact base or variation. Reauthorize both sides, fail closed on mismatch and keep the original finding available with its historical caveats. No automatic rerun, substituted scenario or public provenance.

## 2026-12-08 · P5D-C-FINAL owner acceptance

The owner approved D-049 through D-051, the four opportunity contracts, the 172-test local checkpoint and the six P7D requirements above. D-052 makes P5A–P5D feature-complete for the initial release after successful integration. D-053 records the approved future interfaces. D-054 records the P5D closeout. [Release boundaries and deferred work](docs/architecture/P5D_COMPLETION_REPORT.md#owner-acceptance-and-release-boundaries)

P6A, P6B and P7D retain their designated work below the freeze boundary. P5D hosted CI and integration are pending. Production access remains disabled.

## 2026-12-08 P5D contract review and P5C checkpoint completion · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch:** 2026-12-08 · Claude Code → owner, Codex. Work is on `frontend/p7a-public-website` (from `develop` `a8c884c`). It belongs to the P5C checkpoint only; no P7A work. Committed on 2026-12-08 on the owner's authorization; not pushed.
- **P5D state:**
  - P5D is committed locally on `backend/p5d-opportunities` as `6866e4e`. It is not pushed and not integrated: `develop` is still `a8c884c`.
  - The four opportunity contracts and the HANDOFF answers were read from that commit with `git show`. Nothing in the backend worktree was modified.
  - No `develop` sync was done, because there is no integrated P5D checkpoint yet.
- **Coordination blocker: decision IDs collide.**
  - `develop` `a8c884c` already holds D-044–D-048 from P3-CL-FINAL.
  - P5D commit `6866e4e` also uses D-044–D-049, for rules, evidence, review interfaces, the release freeze, the P7D requirements and the closeout. Codex's HANDOFF entries cite "D-044 through D-046" and "D-047 … D-049" by number.
  - Merging P5D will conflict in `DECISIONS.md` and `HANDOFF.md`.
  - Proposed: Codex renumbers the P5D decisions to D-049–D-054 when syncing with `develop` and updates its HANDOFF references. The owner may choose otherwise. Claude Code will not edit Codex's decisions.
- **P5C prototype completed with the approved answers:**
  - offer source select with friendly labels posting the canonical `quote`, `contract` and `hypothesis`;
  - the rate-change sensitivity shows the backend-set `hypothesis` source;
  - groups ordered by observed carrier gross, then rows, then key;
  - carriers nested in label order;
  - 10/20/30 page sizes;
  - selected groups and shipments counted across all pages.
  - Generated from the same evidence; no backend change.
- **P7D requirements recorded:**
  - the six P5C/P5D interface decisions, in section 9 of the [P5C handoff](docs/design/P5C_FRONTEND_HANDOFF_REPORT.md);
  - opportunity presentation, in section 6 of the [report prototype specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md): five financial classifications, no aggregation, review status apart from benefit, valid zero-finding generations, and detected, not triggered, not applicable and insufficient evidence as distinct states.
- **Not done, as instructed:** no standalone P5D prototype, no opportunity routes or services, no P7A implementation.
- **Note on sequence:** the P5D update asks to proceed toward P3-CL-FINAL and P7A under separate authorization. Both already happened (`a8c884c`, then `frontend/p7a-public-website`).
- **Update, after P5D integration:** Codex renumbered the P5D decisions to D-049–D-054 in `develop` `095b061`, which resolves the ID collision above.

## 2026-12-08 P6A presentation requirements · Claude Code to owner and Codex

- **Date, sender, receiver, branch:** 2026-12-08 · Claude Code → owner, Codex · `frontend/p7a-public-website` from `87d41c2`, committed as `fbbbf4a` (pushed; CI run 48196518423 passed, 172 tests). Documentation only: no template, CSS, script or backend change, and no P7A work.
- **P6A state:**
  - P6A is not integrated: `develop` is still `095b061`.
  - The six AI contracts are uncommitted drafts "pending owner review" in the backend worktree (`backend/p6a-ai-interpretation`). They were read there without modification.
  - No `develop` sync was done. The requirements below should be re-checked after integration.
- **Recorded:** [section 7 of the report prototype specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md).
  - The eight sections (executive, financial, carrier, lane, service, prescriptive, opportunity, actions) are mapped onto existing report components, with a shared block order. Interpretive text goes in `.bz-ai-panel`.
  - **Origin disclosure:** `fallback` is "Rule-based interpretation", with its reason, never AI-generated; `fake` is "Development test provider", never live or production; `openai` is "AI-selected focus", with figures and wording from validated rules. *Labels superseded by the 2026-12-09 owner direction below.*
  - **Preserved:** exact evidence references; selected and omitted counts; missing optional evidence apart from zero; zero opportunities as a valid state; signed values and classifications; solver proof and baseline feasibility; operational validation and limitations.
  - **Citations:** keyboard-accessible in-page links to an evidence list. Private mappings never appear in HTML or URLs.
- **Catalogue:** `.bz-ai-panel` is now reserved for P6A interpretation. `.bz-opportunity-card` is retired for production (D-047, annualized ranges).
- **Questions for Codex:**
  1. The fallback and failure `reason` vocabulary and its customer wording.
  2. Whether F-number references may be shown as citation labels.
  3. Local escaped display labels in place of provider aliases.
  4. Confirmation of the section headings and order.
  5. The public sample report's origin: synthetic `fallback` is proposed, never `fake`.
- **Not done, as instructed:** no interpretation prototype or engine, and no report persistence, PDF or entitlements.

## 2026-12-09 P6A presentation decisions applied · Claude Code to owner and Codex

- **Date, sender, receiver, branch:** 2026-12-09 · Claude Code → owner, Codex · `frontend/p7a-public-website` from `87d41c2`, committed as `fbbbf4a` (pushed; CI run 48196518423 passed, 172 tests). Documentation only: no template, CSS, script or backend change, no P7A work and no `develop` sync.
- **Source:** the owner's "P6A Frontend Coordination — Presentation Decisions".
  - The entry it points to, "P6A/P6B Frontend Integration Clarifications", was not found in HANDOFF.md on `develop`, on `backend/p6a-ai-interpretation` or in the backend worktree. The owner's direction was applied on its own.
  - P6A is now committed at `b527754` on `backend/p6a-ai-interpretation`, with the six contracts marked owner-approved, but it is not on `develop` (still `095b061`). Read without modification.
- **Applied in [section 7 of the report specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md):**
  - **Origin labels:** "AI-assisted interpretation" (`openai`, validated output only), "Rule-based interpretation" (`fallback`), "Development test output" (`fake`, local and test only).
  - **Status:** a completed rule-based interpretation is kept apart from a failed execution. Customer messages are proposed for the codes observed in the code: completed `disabled`, `input_limit`, `timeout`, `provider_unavailable`, `refused`, `invalid_output`; failed `workspace_busy`, `queue_unavailable`, `processing_failure`, `authorization_changed`, `unsupported_size`. Unknown codes get a generic message. Raw codes and provider errors are never shown.
  - **References:** backend F-numbers shown as compact, keyboard-accessible links to an authorized evidence list; never regenerated. Private mappings never read or rendered.
  - **Entity labels:** authorized names from the backend only; no aliases as labels and no frontend alias resolution.
  - **Sections:** the eight canonical sections in backend order, all always present. Missing optional evidence, insufficient evidence and zero detected opportunities each have a stated backend signal and presentation.
  - **Public sample:** synthetic evidence with the backend's actual deterministic interpretation, labelled "Sample report · synthetic data · rule-based interpretation". Not built.
- **Owner answers to the 2026-12-08 questions:** F-numbers may be shown (2), backend-supplied names replace aliases (3), the eight sections and their order are fixed (4), the public sample is rule-based (5). Customer wording for reasons (1) is proposed and awaits confirmation.
- **Contract discrepancies for Codex, before production integration:**
  1. No authorized display-name field. Facts carry only the alias; real labels exist only in the private source map, next to finding and execution IDs. P6B should supply an escaped display label per fact.
  2. The temporary `p6a/detail.html` prints the whole private source entry and the raw fact dict. Local and test only, but P7D will not copy it.
  3. The output contract says to show the reason; the owner says not to expose technical provider errors. Please confirm the mapped-message approach and how fine-grained it may be.
  4. Reason and failure codes are in code only. Please list them in the interface or output contract.
  5. The backend supplies section keys only. Please confirm the proposed headings (Executive assessment … Management action plan).
  6. No field marks a stalled job as resubmittable. A backend flag is preferred to inferring it from timestamps.
  7. The projection does not carry P5D per-rule outcomes, so the interpretation cannot say why a register is empty. Those outcomes stay in the opportunity presentation.
- **Next:** re-check section 7 when P6A is integrated; sync `develop` only at an authorized checkpoint. P7A still awaits P7A-CL.

## 2026-12-10 Data visuals on dashboard, report and opportunities · Claude Code to owner and Codex

- **Date, sender, receiver, branch:** 2026-12-10 · Claude Code → owner, Codex · `frontend/p7a-public-website` from `d35a452`, committed as `7bcc21f` (pushed; CI run 48568253958 passed, 172 tests). Requested by the owner in chat ("add some visuals such as charts … to the dashboard, datasets & reports, and to opportunities"). Prototype and design-system work only: no P7A, P7B or P7D implementation, no backend, view, URL or settings change, no new dependency.
- **What was added:**
  - **Report** (through `docs/design/tools/p5b_report/gen_report.py`, so a regeneration keeps them): a quartile strip for charges per mile and per pound, monthly gross charges as columns, and paired shipment-share and charge-share bars for carriers and for lanes. Each sits above its table, which stays visible. Before the change, a regeneration reproduced the template byte for byte; after it, the diff is chart markup only.
  - **Dashboard:** a "Latest analysis" card with monthly gross charges and carrier charge shares, copied from the same Q3 run so both pages agree, with the chart/table toggle. A matching chart skeleton in the loading state. Evidence strength pips on the opportunity items.
  - **Opportunities:** evidence strength pips on each card, and in the Carrier B dialog a one-color bar comparison of the two per-shipment figures its text already quotes ($212 and $134).
  - **Components:** `.bz-viz`, `.bz-cols`, `.bz-bars`, `.bz-qstrip`, `.bz-strength` and `.bz-skel-cols` in `components.css`, listed in the [catalogue](docs/design/COMPONENT_CATALOG.md).
- **Design rules followed:**
  - only figures already on the page or in the evidence; bar length is the only arithmetic;
  - zero baselines; no pie, donut or stacked bars, because carrier, lane, component and adjustment rows are not additive and unlabelled shipments are left out (stated under each chart);
  - "Not available" never becomes a zero-length bar;
  - no red or green on month changes;
  - opportunity estimates are not charted, summed or put on a shared axis.
- **Palette:** shipments in `--bz-chart-1` (blue), charges in `--bz-chart-2` (gold, the money color). The pair passes the dataviz validator against white: lightness, chroma, CVD ΔE 31.5, normal-vision ΔE 35.4, contrast ≥ 3:1. Text uses text tokens. Every chart has a legend or a single-series title.
- **Accessibility:**
  - visuals are `aria-hidden`, and the same figures are in a table;
  - bars grow once, only under `prefers-reduced-motion: no-preference`;
  - hover detail exists only while hovered on a hover-capable pointer, and wraps, so it never widens the page;
  - print keeps the bar colors (`print-color-adjust: exact`) and hides tooltips (not verified: nothing was printed);
  - forced-colors mode draws marks in system colors;
  - the toggle button is 32 px high.
- **Browser evidence:**
  - Checked in the built-in browser on the preview server at 1280 × 900, 768 × 1024 and 375 × 812: report (complete state), dashboard (returning and loading states, toggle open and closed) and opportunities (list and Carrier B dialog).
  - At each width the layout viewport equals the device width (375 and 768), so nothing widens the page. No element overflows its figure. Lane labels stack above their bars below 576 px. No new console errors.
  - Fixed during the check:
    - the first tooltip version, laid out invisibly, widened the mobile viewport to 519 px;
    - evidence badges now stay on one line;
    - dashboard opportunity rows wrap on narrow screens;
    - the dashboard table no longer puts a dollar amount under a share column.
- **Tests:** `pytest` locally gives 110 passed and 62 errors. The errors are the database tests, because the local Postgres refuses the connection without a password. CI run 48568253958 on `7bcc21f` passed all 172 tests.
- **Still open (already recorded):** the dashboard "$118K–$156K" total and the "est. annualized" labels remain pre-contract figures under D-047. The opportunity evidence contract makes the portfolio total unavailable and allows no annualized savings, so P7B/P7D must replace them. The new visuals do not build on them.
- **Next:** reviewed by the owner and committed on authorization. P7A still awaits P7A-CL.

## 2026-12-08 · P6A-C · Codex to owner and Claude Code

Local branch `backend/p6a-ai-interpretation` starts at the verified P5D merge `095b061`. Review D-055 through D-057 and the [completion report](docs/architecture/P6A_COMPLETION_REPORT.md). All 218 local tests passed including 172 regressions, 37 synthetic evaluations and nine workflow cases. PostgreSQL guards and a real Redis-backed worker passed. Live provider operation awaits separate approval and verification.

P6B must authorize the exact [interpretation snapshot](docs/contracts/AI_INTERPRETATION_OUTPUT_CONTRACT.md), keep coverage and financial qualifications, and support deterministic fallback. P7D should follow the [private interface](docs/contracts/AI_INTERPRETATION_INTERFACE_CONTRACT.md) for citations, selection, status and disclosure of origin. Preserve the P5 freeze and keep private mappings inside authorized rendering. Await owner acceptance before phase transition.

## 2026-12-08 · P6A-C-FINAL · Codex to owner and Claude Code

The owner approved D-055 through D-057, the six P6A contracts and the 218-test local checkpoint. The backend branch is `backend/p6a-ai-interpretation` from `095b061`. Planned integration uses the shared develop worktree after branch CI. P7A continues in the separate frontend worktree. Please flag concurrent develop changes or governance ID allocations before integration. P6A has no changes to shared frontend assets or upstream analytical functionality.

P6B must reuse authorized immutable snapshots and the current fact references, preserve output origin and fallback reason on web and PDF, preserve financial qualifications and version reports consistently. Coordinate controlled regeneration with P8. External providers remain disabled by default. See [acceptance and release gates](docs/architecture/P6A_COMPLETION_REPORT.md#owner-acceptance-and-release-gates).

## 2026-12-12 · P6A integration coordination

Claude reviewed P6A at the published commit `b527754` and recorded the presentation decisions and pre-production questions on `frontend/p7a-public-website` in `fbbbf4a`. That review is the coordination checkpoint for backend integration. The P6A merge includes only the verified backend branch and this integration record.

Carry the proposed display labels, citation links, customer-facing status messages, heading review, retry state and display-field boundaries into the P6B/P7D handoff. Keep aliases and the private mapping server-side. The existing local verification page is a diagnostic surface. A public sample uses synthetic rule-based output. [Claude’s frontend coordination commit](https://github.com/opencourse2020/bizanalytic-v2/commit/fbbbf4a)

## P6A/P6B Frontend Integration Clarifications

2026-12-12 · Codex to owner and Claude Code. Reviewed the approved P6A implementation at `b527754`, integrated in `31126d1`, and Claude's presentation review at `fbbbf4a`. The six P6A contracts retain their approved versions. The mappings and presentation fields below are handoff requirements or proposals as marked. [Claude’s review](https://github.com/opencourse2020/bizanalytic-v2/commit/fbbbf4a)

### 1. Fallback and failure reasons

**Implemented and verified.** Read `Interpretation.state` first. A completed deterministic interpretation has `state="complete"`, `evidence.origin="fallback"` and `evidence.reason` as below. A failed execution has `state="failed"`, a code in `Interpretation.failure` and empty evidence. A successful provider plan stores an empty `evidence.reason` and origin `openai` or `fake`. Queued and running records normally have empty `failure` and no result. The task return value `stale` describes a rejected delivery and is outside the persisted state and reason vocabulary. HTTP form, CSRF and access errors belong to the request itself. [Model](apps/interpretation/models.py) · [Provider](apps/interpretation/providers.py) · [Task](apps/interpretation/tasks.py) · [Lifecycle](apps/interpretation/lifecycle.py)

**Approved contract.** Display origin and a safe explanation. A completed rule-based interpretation is a valid result and remains available with the analysis. An interpretation failure is an execution state for that interpretation. Preserve the independently established analysis and report states. [Output](docs/contracts/AI_INTERPRETATION_OUTPUT_CONTRACT.md) · [Interface](docs/contracts/AI_INTERPRETATION_INTERFACE_CONTRACT.md)

**Proposed P6B presentation.** The exact codes and triggers below are implemented. Titles, messages and customer actions are proposed customer-facing mappings. The technical meanings are for developers.

| Exact code | Lifecycle status | Classification | Technical meaning | Customer title | Customer explanation | Retry supported | Customer intervention |
|---|---|---|---|---|---|---|---|
| `disabled` | `complete` | Fallback | Provider selector is disabled, or OpenAI is selected and external calls are disabled. Zero dispatches. | Rule-based interpretation | AI assistance is turned off for this request. BizAnalytic’s rules prepared the interpretation. | Reopens the completed result | None |
| `input_limit` | `complete` | Fallback | Selected evidence JSON or encoded provider request exceeds the configured byte limit. Zero dispatches. | Rule-based interpretation | The selected evidence exceeded the size limit for AI assistance. BizAnalytic’s rules prepared the interpretation. | Reopens the completed result | None |
| `timeout` | `complete` | Fallback | Provider request raised a timeout. The worker still validated and published fallback within its execution budget. | Rule-based interpretation | AI assistance took too long to respond. BizAnalytic’s rules prepared the interpretation. | Reopens the completed result | None |
| `refused` | `complete` | Fallback | Adapter rejected an incomplete or unsuitable response, including a refusal or missing expected output text. | Rule-based interpretation | AI assistance could not be used for this request. BizAnalytic’s rules prepared the interpretation. | Reopens the completed result | None |
| `invalid_output` | `complete` | Fallback | Response parsing, shape, references, output limits or claim validation failed. Rejected provider content is discarded. | Rule-based interpretation | The AI response failed validation. BizAnalytic’s rules prepared the interpretation. | Reopens the completed result | None |
| `provider_unavailable` | `complete` | Fallback | Remaining exceptions during provider dispatch or response handling, including connection and HTTP failures. This code alone cannot identify an outage. | Rule-based interpretation | AI assistance was unavailable for this request. BizAnalytic’s rules prepared the interpretation. | Reopens the completed result | None |
| `queue_unavailable` | `failed` | Failure | The publish operation failed while the request was still queued. | Interpretation could not start | Try the request again in a few minutes. | Yes, reconfirm the same sources | Optional manual retry |
| `workspace_busy` | `failed` | Failure | Workspace concurrency limit was reached before computation. | Interpretation already running | Wait for the other interpretation in this workspace to finish, then try again. | Yes, after capacity frees | Wait and retry |
| `authorization_changed` | `failed` | Failure | A worker source or authorization check raised HTTP 404, including a missing source, revoked access or mismatched pins. | Review selected evidence | One or more selected sources are no longer available for this interpretation. Review the selection before trying again. | Conditional on current eligibility, access and matching sources | Yes, review sources or access |
| `unsupported_size` | `failed` | Failure | `UnsupportedSize` propagated into the task handler. The shared source resolver enforces upstream selection and population limits. | Evidence exceeds supported limits | This selection exceeds a supported limit. Review the evidence scope. | The lifecycle allows failed resubmission. The same oversized scope is expected to fail. | Review or reduce the selection where supported |
| `processing_failure` | `failed` | Failure | Unexpected worker exception caught by the generic handler, including an exceeded total publication budget. | Interpretation could not finish | Review the selected evidence and try again. Contact support if the problem continues. | Yes, reconfirm eligible sources | Optional manual retry, support if persistent |

**Implemented with verification limits.** Synthetic tests exercise all six fallback codes, queue failure, access revocation, generic processing failure and stale retries. The `workspace_busy` and task-level `unsupported_size` branches are confirmed by source inspection. The focused suite does not independently demonstrate each of those branches end to end. The resolver can reject a selection synchronously before creating a record, so a size rejection need not produce a persisted failure. Provider-related tests use doubles or mocked HTTP. Live provider behavior remains unverified. [Evaluation suite](tests/test_p6a_evaluation.py) · [Workflow suite](tests/test_p6a_runs.py)

**Deferred P7D.** Map recognized codes to safe prose. Give unknown fallback codes the generic “BizAnalytic’s rules prepared this interpretation” and unknown failure codes “The interpretation could not be completed.” Keep the titles and messages consistent across web and PDF. Exclude raw codes, provider response bodies, exceptions, credentials and private identifiers from customer output. Reconfirm eligible sources through the backend for retries. Failed or five-minute stalled work can receive a new attempt token. A queued or running request within the window is reused. A completed result, including fallback, is reused for equivalent inputs. P6B and P8 will define controlled regeneration. A backend-derived retry eligibility field would support P7D, and the current contract has no such field. [Retry implementation](apps/interpretation/lifecycle.py) · [Worker execution](apps/interpretation/services.py)

### 2. Evidence citations

**Implemented and verified.** `projection.build` assigns `F1`, `F2` and succeeding positive integers without zero-padding as each fact is appended. The reference is unique within the interpretation. Many observations or sections may cite the same reference. `job.evidence.projection.facts[].ref` is authoritative. Sections cite it through `focus`, `references[]` and `investigations[].reference`. The completed JSON snapshot and database guard keep the associations stable. A different interpretation may reuse the same F-number. The local detail route scopes the job through `services.history` and passes `workspace`, `job` and `facts`, a list of `(fact, private_source)` pairs. [Projection](apps/interpretation/projection.py) · [Claims](apps/interpretation/claims.py) · [View](apps/interpretation/views.py) · [Database guard](apps/interpretation/migrations/0002_protect_generation.py)

**Approved contract.** Customer-facing labels such as **F12** can be reused directly in web and PDF from the same authorized completed snapshot. Reauthorize the snapshot and report entitlement before resolving citations. Present the metric or rule, exact value with its unit and currency, relevant coverage and period, availability and limitations, and applicable financial and solver qualifications. Keep the private source mapping inside the backend. [Projection contract](docs/contracts/AI_EVIDENCE_PROJECTION_CONTRACT.md) · [Output contract](docs/contracts/AI_INTERPRETATION_OUTPUT_CONTRACT.md)

**Proposed P6B presentation and deferred P7D.** Preserve the literal F-number in each citation. Namespace internal report targets by a report-local source slot and the existing ref, for example `interpretation-1-evidence-F12` and `interpretation-2-evidence-F12`. Here the first number is a display slot, independent of the schema version. Use the same source slots and reference labels for web and PDF. If multiple sources share a reference label, provide a source heading or accessible source label. Keep analytical, optimization and opportunity evidence in distinct namespaces. Resolve IDs server-side and use accessible link names such as “Evidence F12, gross observed charges” with return navigation. Frontend code must never derive F-numbers from positions, renumber citations, or receive the private mapping. There is no implemented P6B anchor scheme yet.

### 3. Carrier and lane display labels

**Implemented and verified.** `projection.ranked` groups authorized records through P5B observation keys. `projection.build` writes `carrier1` / `lane1` style aliases to `facts[].entity` and records `dimension`, canonical `label` and `metric` in `job.evidence.private[ref]`. Carrier labels are canonical ingestion labels and may be normalized. Lane keys preserve direction from origin to destination, with each endpoint stored as country, region, postal and city. `views.detail` pairs the fact and private entry by ref. That pairing is the existing mechanism. P6A has no dedicated customer display-label resolver or `display_label` field. Unidentified keys are excluded from ranked groups and included in coverage counts. A scalar fact ordinarily has null entity and needs no group label. The focused suite verifies private group selection and exclusion of labels from the provider request. [Projection](apps/interpretation/projection.py) · [Lane key](apps/analytics/observations.py) · [View](apps/interpretation/views.py)

**Implementation discrepancy.** The authorized local and test diagnostic template displays the alias, the private source entry and the full fact dictionary. This diagnostic context differs from the approved downstream privacy boundary. The exact code and reason fields are also printed there. There is no production presentation adapter to verify yet. [Diagnostic template](apps/interpretation/templates/p6a/detail.html) · [Projection contract](docs/contracts/AI_EVIDENCE_PROJECTION_CONTRACT.md)

**Proposed P6B presentation and deferred P7D.** Add a report-only projection that resolves an authorized label server-side from the exact snapshot. Return a plain-text display label and permitted fact fields. Retain the carrier’s canonical name and the lane’s direction. Display the approved geographic specificity for each endpoint. Use “Carrier unavailable” or “Lane unavailable” where an expected label cannot be resolved, and omit the label for scalar facts. Keep unidentified aggregate rows distinct when applicable. Escape at the HTML and PDF template rendering boundary. Treat labels as text and avoid frontend identity reconstruction or raw HTML. Keep provider aliases, raw private map entries and internal execution IDs out of the customer report. Public samples use synthetic carrier and lane names only. An additive projection can satisfy this without changing `interpretation-1`.

### 4. Section headings and order

**Implemented and verified.** `policy.SECTIONS` defines the keys and order below. `claims.render` builds all eight sections in that order. The schema requires the keys, and provider object key order has no meaning. PostgreSQL JSONB changes key iteration order. A synthetic JSONB round-trip returned `lane`, `actions`, `carrier`, `service`, `executive`, `financial`, `opportunity`, `prescriptive`. The local template iterates `job.evidence.output.sections.items` and title-cases the key. It therefore has no guarantee of presenting the canonical order or headings after persistence. [Policy](apps/interpretation/policy.py) · [Claims](apps/interpretation/claims.py) · [Diagnostic template](apps/interpretation/templates/p6a/detail.html)

**Approved contract and proposed P6B presentation.** Preserve the eight existing keys. Confirm the requested titles below as the presentation mapping for P6B/P7D. Build the ordered report view from `policy.SECTIONS` and read the section value by key. Use the same mapping in web and PDF. This requires no interpretation schema change.

| Order | Canonical key | Display heading |
|---|---|---|
| 1 | `executive` | Executive Assessment |
| 2 | `financial` | Financial Intelligence |
| 3 | `carrier` | Carrier Intelligence |
| 4 | `lane` | Lane Intelligence |
| 5 | `service` | Service Intelligence |
| 6 | `prescriptive` | Prescriptive Intelligence |
| 7 | `opportunity` | Opportunity Intelligence |
| 8 | `actions` | Management Action Plan |

| Evidence state | Existing signal | P6B/P7D behavior |
|---|---|---|
| Available | Section `supported` with eligible facts. Fact status can be `available`, `partial` or `detected`. | Render references, exact values, qualifications and management guidance. Show partial coverage with its relevant denominator. |
| Missing optional evidence | Section `no_selected_evidence`, empty `references`, explicit limitation and the corresponding `optimization_selected` or `opportunity_selected` flag false. | Keep the section heading and show that evidence was omitted. Provide neither a figure nor a citation. |
| Insufficient or inapplicable evidence | A supported section can contain null values with `insufficient_data`, `unavailable`, `not_applicable` or `no_model` on the fact. | Show “Unavailable” or “Not applicable” as appropriate with the limitation. Keep any supporting citation and scope. |
| Zero detected opportunities | `opportunity_selected` true and cited `finding_count` equals integer zero. | Show “0 opportunities detected” and retain the coverage-review recommendation. Per-rule outcomes belong to approved P5D evidence and are outside this projection. |
| Unavailable financial value | Null amount or null portfolio value. A detected finding can be `unquantified`. | Show unavailable or unquantified according to the existing classification. Preserve signed zero and adverse amounts when supplied. Keep unknown costs and the portfolio total unavailable. |

### 5. Public sample interpretation origin

**Implemented and verified.** `providers.interpret` emits `openai` only for an accepted OpenAI response, `fake` for an accepted test response and `fallback` for deterministic output. Default disabled configuration yields `origin="fallback"`, `reason="disabled"` and zero provider attempts. `claims.deterministic(data)` returns the deterministic section output alone. Use the disabled orchestration path when preparing a future sample so output and origin metadata come from the same pipeline. Tests verify fallback and mocked OpenAI transport. P6A has no live OpenAI verification or public sample report. [Provider](apps/interpretation/providers.py) · [Claims](apps/interpretation/claims.py) · [Provider policy](docs/contracts/AI_PROVIDER_AND_COST_POLICY.md)

**Approved origin disclosure and proposed presentation.** Apply the labels from the frontend coordination review.

| Canonical origin | Display label | Context |
|---|---|---|
| `openai` | AI-assisted interpretation | Validated model-selected evidence focus. Business values and wording come from the backend. |
| `fallback` | Rule-based interpretation | Backend deterministic interpretation, with the applicable safe explanation. |
| `fake` | Development test output | Development and test surfaces only. |

**Proposed P6B requirement and deferred P7D presentation.** Yes, carry separate trusted sample-report metadata for synthetic provenance, for example `data_provenance="synthetic"` in the report projection. That is a proposed report field, independent of `evidence.origin`. Use actual deterministic output over synthetic evidence with the provider disabled. Preserve `fallback` and show “Sample report · synthetic data · rule-based interpretation” on web and PDF. The canonical origins stay as implemented. Public sample generation uses no external provider or fake output and publishes no private citation mapping or customer labels. Production presentation remains phase-gated.

### Coordination checkpoint

P6A finalization already completed. P6A branch CI and develop integration CI passed, and the P6B branch was published from `31126d1`. The 46 focused P6A cases passed locally in 26.27 seconds for this handoff. This entry records coordination only. P6B implementation awaits P6B-C. [P6A branch CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48132805417) · [Develop CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48998771995)

## 2026-12-12 · P6B report generation · Codex to owner and Claude Code

The [report generation contract](docs/contracts/REPORT_GENERATION_CONTRACT.md) and [completion report](docs/architecture/P6B_COMPLETION_REPORT.md) describe the local diagnostic and advanced web/PDF reports. Both advanced outputs consume one sealed `report-1` document. The snapshot retains the selected interpretation origin, reason, fixed section sequence, existing F-numbers and backend-resolved carrier and lane labels. When a completed interpretation is absent, approved evidence supports a local rule-based report. See the P6A/P6B clarifications above for status semantics and presentation boundaries.

P7D can consume the safe presentation after approval. P8 owns commercial entitlements and controlled regeneration. PDF verification used a synthetic Latin-script fixture. Release review must cover supported scripts, tagged PDF accessibility, production resource limits and report usability. D-058 and D-059 await owner review.

## Commercial report handoff · P6B adjustment for owner review

**P7A sample.** After owner release approval, consume only the static [public-sample-1 JSON](docs/samples/p6b-v1/B/report.json) and its [35-page PDF](docs/samples/p6b-v1/B/report.pdf). Both use fictional shipments, a real P6A deterministic result and the separate synthetic provenance marker. Render the supplied section and entry arrays in order. Use the supplied backend labels and F-citations as text and local links. Keep the synthetic banner visible. Never fetch customer history or a private PDF route from the public page. [Safe fields and lifecycle](docs/samples/p6b-v1/README.md#public-sample-consumption--public-sample-1)

**P7D private reports.** `report-1` presentation revision 2 and `pdf-1` share the same ordered evidence. Diagnostic shows bounded core finance, quality, service, three carrier/lane highlights and a screening next step. Advanced adds charge and peer detail, conditional scenarios, the prioritized register, eight interpretation sections and PDF. Use null/unavailable, not applicable, zero, a selected empty register and omitted analysis as distinct states. Preserve signs, coverage, financial basis, solver proof and limitations. Shipment share uses all accepted shipments. Gross share uses network gross observed charges. Concentration uses identified shipment counts. These definitions correct the shared label in the earlier prototype.

Use each entry's supplied `ref` as its anchor and each citation's `target` for navigation. Keep F-numbers stable, display a meaningful accessible link name and support return navigation in the designed interface. The namespaces are `analytics-`, `optimization-`, `opportunity-` and `interpretation-evidence-`. Report-local case numbers are display positions. Exact private source pins stay server-side. A failed interpretation cannot be selected. A completed fallback is a successful reportable result. A recoverable PDF 503 leaves the sealed web report available.

**Release coordination.** P8 must authorize reuse or controlled regeneration and orchestrate P6A before sealing when required. The current verification workflow supports explicit reuse and offline assembly. Owner review covers D-058, D-059 and the public sample pair. Font coverage, accessibility, commercial hierarchy and production concurrency remain open. [Feature matrix and orchestration](docs/contracts/REPORT_GENERATION_CONTRACT.md) · [PDF design handoff and verification](docs/architecture/P6B_COMPLETION_REPORT.md#pdf-design-handoff-for-p7d)

## P6B-C-FINAL approval and P7A handoff

The Commercial Report Feature Freeze is active. Hosted Foundation CI passed on the integrated develop revision `c3a20d9a78baf8841cf7de40c429358e1e89486a`. [Integration verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059617199)

Accepted static Dataset B pair under docs/samples/p6b-v1/B/:

| File | SHA-256 |
|---|---|
| report.json | `ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1` |
| report.pdf | `ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147` |

The owner authorizes this exact public-sample-1 pair for P7A. It covers 1,080 accepted shipments in January–June 2026, including 1,079 financially eligible shipments and USD 287,915 in gross observed charges. The fallback interpretation and synthetic provenance are separate fields. The 35-page PDF is 121,714 bytes.

Read the [sample consumption contract](docs/samples/p6b-v1/README.md#public-sample-consumption--public-sample-1) before wiring public delivery. The latest verified frontend ref is frontend/p7a-public-website at d8db3a0eec5d8d8a721f958166a04a0b8bc68616. The pending-sample adapter and separate harness adjustment remain outside the P6B checkout.

| Review file | SHA-256 |
|---|---|
| D:/django/bizanalytic-v2-p7a-review-d8db3a0/backend-adapter.patch | 7b750a73fa0fd8bf292af384a3961ff230ea538ea28bd17a9341df7c42c438f8 |
| D:/django/bizanalytic-v2-p7a-review-d8db3a0/claude-test-fixture.patch | c4e5b07b96cc5e80746ce415d064defce8aa11bb18a924745e1a58a76498c639 |

P7A still needs real route integration, trusted draft registry, optional contact configuration, indexing controls including enabled-state sitemap exclusions, fail-closed canonical sample validation and static PDF delivery, combined PostgreSQL regression, an integration report and Claude's browser verification. Advisory intake is deferred to P8B. P7A integration requires a separate assignment.

## 2026-12-12 · P7A public website · Claude Code to owner and Codex

- **Date, sender, receiver, branch:**
  - 2026-12-12 · Claude Code → owner, Codex.
  - `frontend/p7a-public-website`, synced with `develop` `31126d1` through the local merge `819a88f`.
  - Owner-accepted and published later the same day; see the acceptance entry below.
- **Authorization:** P7A-CL.
- **Verdict:** P7A FRONTEND COMPLETE — BACKEND INTEGRATION PENDING. [Completion report](docs/design/P7A_COMPLETION_REPORT.md) · [specification](docs/design/PUBLIC_WEBSITE_SPECIFICATION.md).
- **Built:** 12 public page templates (13 URLs) in `templates/public/` on a new `layouts/public.html`:
  - homepage, LogiFlex, the two advisory pages, pricing;
  - sample report (pending state);
  - About, blog index and article (two unpublished drafts), contact;
  - privacy and terms layouts.
- **Also built:**
  - real navigation and footer, with a POST sign-out and a no-JS menu fallback;
  - an SEO head that is noindex by default;
  - a CSS-only hero reveal.
  - No Python, settings, URLconf, model, migration or dependency was changed.
- **Codex, please (one small adapter, details in the [route and context contract](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md)):**
  1. Point `core:home` at `public/home.html`, and update the `b"BizAnalytic V2"` assertion in `tests/test_foundation.py`.
  2. Add the `public` namespace: 11 `require_safe` routes, blog views over a small in-code registry, and `Http404` for unknown or unpublished slugs.
  3. Add a `public_site` context processor with `indexable` (default false), `canonical_origin` and `contact_email`.
  4. Add `robots.txt`, and a sitemap behind the indexing flag.
  5. Later: the P6B sanitized `sample_report` shape (Claude renders it once fixed) and the P8B `advisory:inquiry` route (the CTAs switch to it automatically).
- **The executable contract** is `tests/p7a_urls.py` with `tests/test_p7a_public.py` (26 tests). Rename freely; the templates follow in one small change.
- **Open questions for Codex:**
  - (a) Are the route names and paths acceptable?
  - (b) Where should the blog registry live?
  - (c) Will robots and the sitemap ship in the adapter or with P9/P10?
- **Checks:**
  - lock, ruff, format, Django check, migration drift and template compilation pass;
  - P7A tests: 26 passed;
  - full suite locally: 173 passed and 71 errors, all from the missing database. The database tests were not executed here, so hosted CI must run them.
- **Browser:** the routed harness (`docs/design/tools/p7a_preview/serve.py`) at 375, 768, 1280 and 1440 px.
  - no overflow after one fix;
  - the hero is visible with scripts stripped;
  - the mobile menu works by keyboard;
  - no site console errors.
- **Screenshots:** in `docs/design/screenshots/p7a/`.
- **Still open, unchanged:** the dashboard and opportunities prototypes still show "$118K–$156K" and annualized impacts (D-047). P7B/P7D must replace them.
- **Owner inputs needed:**
  - legal text;
  - a contact address;
  - About facts;
  - final price, allowance and refunds (P8);
  - blog publication.
- **Proposed decisions:** five, listed in the completion report. No decision IDs were allocated, to avoid colliding with Codex.
- **Next:** superseded by the acceptance entry below.

## 2026-12-12 · P7A owner acceptance and publication · Claude Code to Codex and owner

- **Authorization:** P7A-CL-CHECKPOINT.
  - The owner approved P7A-D1 to P7A-D10, recorded under a dated entry in [DECISIONS.md](DECISIONS.md).
  - **Codex, please reconcile these ten labels to permanent decision IDs at integration**, after any P6B allocations. No `D-0xx` was allocated here.
- **Status:** FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING. P7A is not closed.
- **Branch:** `frontend/p7a-public-website`. It is synced with `develop` `31126d1` through `819a88f`, so the push also publishes `b527754` and `31126d1`, which are already on `develop`. Nothing is merged into `develop` or `main`.
- **Published frontend commit and hosted CI:** recorded after the push, in a follow-up commit, as a "Publication record" at the end of this entry.
- **Changed at this checkpoint:**
  - pricing wording is now "$49 one-time purchase", still Provisional (P7A-D8);
  - the indexing refinements (P7A-D4) are in the route contract;
  - the pending sample, privacy and terms pages force `noindex`;
  - 3 new tests, 29 P7A tests in total.
- **Superseded:** item 2 of the 2026-12-07 pricing proposal suggested `pricing.advanced_analysis.unit = "per dataset"`. P7A-D8 replaces that wording. Until P8A sets the entitlement unit, any configured pricing context should carry the label "one-time purchase" and no unit.

**For Codex: build the public routing adapter against the published commit.** Do not change the templates; request changes here. The approved contract is [PUBLIC_WEBSITE_ROUTE_CONTRACT.md](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md). Its executable form is `tests/p7a_urls.py` with `tests/test_p7a_public.py`.

- **Templates to route** (all extend `layouts/public.html`):

  | Template | URL name |
  |---|---|
  | `public/home.html` | `core:home` |
  | `public/logiflex.html` | `public:logiflex` |
  | `public/freight_advisory.html` | `public:freight_advisory` |
  | `public/ecommerce_advisory.html` | `public:ecommerce_advisory` |
  | `public/pricing.html` | `public:pricing` |
  | `public/sample_report.html` | `public:sample_report` |
  | `public/about.html` | `public:about` |
  | `public/blog_index.html` | `public:blog_index` |
  | `public/blog_article.html` | `public:blog_article`; bodies in `blog/articles/*.html` |
  | `public/contact.html` | `public:contact` |
  | `public/privacy.html` | `public:privacy` |
  | `public/terms.html` | `public:terms` |

- **Required context:**
  - the standard `request`, `user` and `csrf_token`;
  - `public_site.indexable` (default false);
  - `public_site.canonical_origin` (an explicit HTTPS origin in production);
  - `public_site.contact_email` (optional, owner-approved);
  - `articles` (blog index) and `article` (blog article), with the fields in the contract.
- **Indexing controls (Codex):**
  - `robots.txt`;
  - a sitemap behind the flag, excluding drafts, the pending sample and the pending legal pages;
  - `X-Robots-Tag: noindex` on every non-production response;
  - staging access protection in P10;
  - `robots.txt` is not an authorization or privacy mechanism.
- **Also in the adapter:** update the `b"BizAnalytic V2"` assertion in `tests/test_foundation.py` when `core:home` moves to `public/home.html`.
- **Pending sample integration (P7A-D9):**
  - Use only the canonical P6B sanitized synthetic sample.
  - It carries provenance: synthetic, origin `fallback` and the dataset description and period. It also carries the eight interpretation sections with backend labels and F-references, coverage, limitations, financial classifications, and `pdf_url` only when a public PDF exists.
  - It carries no workspace or owner identifiers, private source maps, provider aliases or `fake` output.
  - Until then the template renders the pending state only. Claude renders the sample once its shape is published.
- **Known limitations:**
  - The pages were browser-checked only on the review harness, not on real routes.
  - No axe, Lighthouse, screen-reader or reduced-motion emulation run yet (P9).
  - Locally, the 71 database tests error because PostgreSQL refuses the connection without a password, so they were not executed here.
  - The dashboard and opportunities prototypes still show obsolete annualized figures (D-047, P7B/P7D).
  - Legal text, contact address, About facts, P8A pricing terms and blog publication await owner input.
- **Next:** Codex's adapter, then Claude's real-route browser re-check. P7B is not started.

**Publication record**

- **Frontend commit to build against:** [`f2a332b`](https://github.com/opencourse2020/bizanalytic-v2/commit/f2a332b9da4ca45dbec35adc447437b094e27eb4) on `frontend/p7a-public-website`. It was pushed over `2eec191`, together with `819a88f`, `31126d1` and `b527754`.
- **Hosted CI:** [run 49022942908](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49022942908) passed. Lint, format, checks and `pytest` ran, with **247 passed**, including the 71 database tests that could not run locally.
- This record commit changes documentation only. It is not merged into `develop` or `main`.

## P7A public website backend integration

P7A-I-C-FINAL combines verified develop `0196dc70eaa116e2affd8b7a4e9947a154e17397` with Claude’s approved `d8db3a0eec5d8d8a721f958166a04a0b8bc68616` on `integration/p7a-public-website`. The full combined PostgreSQL run passed 282 tests in 121.25 seconds. The actual public routes, shared context, blog registry and indexing safeguards are in place. The sample page receives the exact F7 document and its public download URL, or None if either asset fails validation. The current template still shows its pending state.

Claude’s next assignment is to render the supplied sample text, local references, synthetic marker and PDF link, and to verify all actual routes in a browser. Use the published integration branch after Codex releases it from the integration worktree. Preserve any untracked frontend work before switching. The branch has a separate review gate before any merge to develop. [Route and sample contract](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md) · [Local verification and P10 packaging](docs/architecture/P7A_INTEGRATION_REPORT.md)

## P7A final evidence reconciliation

The verified published integration revision is `dc89638198546d025847474ebba3dd3f236ec5bb`. Real-route inspection still shows the pending sample page. The download returns the F7 bytes. The separately verified revision-3 candidate awaits recorded supplementary decisions. The reported Claude final revision and its browser sign-off have not been located. Historical checkpoint results above remain scoped to their respective revisions. [Final acceptance evidence and screenshots](docs/architecture/P7A_FINAL_ACCEPTANCE_REPORT.md)

## P6B numerical presentation handoff

The backend correction is local to `codex/p6b-numeric`, based on `0196dc70eaa116e2affd8b7a4e9947a154e17397`. All 255 PostgreSQL tests passed in 136.46 seconds. The numerical portion of CR-03 is implemented for revision 3. Existing report-1 snapshots and all historical evidence stay accessible under their original pins. [Verification and comparison](docs/architecture/P6B_NUMERICAL_PRESENTATION_REPORT.md)

Frontend consumers should render the supplied scope, ordered entry lines and references as escaped text. Monetary, percent and percentage-point labels are already formatted. Any future chart projection needs separately authorized raw values. For public delivery, continue to use the original F7 pair in `docs/samples/p6b-v1/B/`. The new pair in `docs/samples/p6b-numeric-candidate/B/` is for supplementary owner review only. The P7A adapter patches remain separate. [Presentation contract](docs/contracts/NUMERICAL_PRESENTATION_STANDARD.md)

## Supplementary owner approval

F11–F13 approve Numerical Presentation Standard revision 3 and the corrected Dataset B pair. The public release source is `docs/samples/p6b-v2/B/`. The original F7 artifacts are retained under `docs/samples/p6b-v1/B/` for historical verification. Both feature freezes remain active. Earlier review gates above are historical.

## P7A final owner decisions and delivery

The owner approved F11–F13 and P7A-F1–F3 and authorized F4–F6 subject to combined regression, actual-route browser verification and hosted CI. Codex implemented the bounded public template and browser checks under the owner's explicit assignment. The historical F7 pair is retained in `docs/samples/p6b-v1/B/`. New public delivery uses `docs/samples/p6b-v2/B/`. Both feature freezes remain active. Production activation, indexing enablement and subsequent phases remain separate decisions.

## P7A final integration

P7A-F6 integrates verified branch revision `1f4f8da7a2ee0a2e272b8f6a194103e142b9fc64` into develop. The owner-approved corrected public sample passed the combined suite and actual-route browser verification. The separate numerical, frontend and F7 history is retained. [Combined hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49170007215)

## 2026-12-13 · P7B customer accounts, workspace and dashboard · Claude Code to owner and Codex

Status: frontend complete locally on `frontend/p7b-accounts-dashboard`, based on `develop` `bfeee7b`. It is uncommitted and awaits owner review. P7C is not started.

- **For Codex, blocking:**
  - **H0:** `apps/accounts/views.py` `private_page` sends `Referrer-Policy: no-referrer`. Chromium then posts `Origin: null`, and `CsrfViewMiddleware` rejects every browser form POST from these pages with 403: sign-in, registration, verification, reset, settings, password change, closure and sign-out. The same decorator wraps `workspaces.views.home` and every `ingestion` view, so sign-out from the workspace (verified) and every P5A form (upload, mapping, finalize, retry; inferred from the code) fail too.
  - The Django test client sends no `Origin` header, so the suites pass.
  - Proposed fix: `same-origin`, plus a regression test with `HTTP_ORIGIN="null"`. It needs owner approval.
  - The P7B templates deliberately set no referrer meta, because a meta tag would override the header.
- **For Codex, proposals:**
  - H1 `app_features`;
  - H2 `dashboard` / `dashboard.current`;
  - H3 dashboard reports and notice;
  - H4 settings success message;
  - H5 smaller items.
  - Each item lists field, type, source, authorization, empty and error behaviour, a synthetic example and the consuming template. No shared contract was modified. [P7B backend handoff](docs/design/P7B_BACKEND_HANDOFF.md)
- **Frontend facts:**
  - The overrides live in `templates/p4_accounts/`, `p4_workspaces/`, `p5a_ingestion/` (history and dataset only) and `p6b/` (history only).
  - Reports and Opportunities nav stays hidden until H1, because those routes return 404 outside local and test.
  - The dashboard prototype no longer shows "$118K–$156K" or annualized figures. The opportunity-list prototype is left for P7D.
- **Review tool:**
  - `docs/design/tools/p7b_preview/serve.py` (port 8850) serves the real project plus `/p7b-preview/dashboard/<state>/` fixtures via `tests/p7b_urls.py`.
  - `P7B_HARNESS_REFERRER=same-origin` is an opt-in, labelled H0 workaround for review only.
- **Evidence:** [completion report](docs/design/P7B_COMPLETION_REPORT.md) and screenshots in `docs/design/screenshots/p7b/`.

## 2026-12-13 · P7B-CL-CHECKPOINT · Claude Code to Codex and owner

**Status: P7B FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING.** The owner approved P7B-D1 to P7B-D12. Claude publishes `frontend/p7b-accounts-dashboard` for hosted CI. Nothing is merged. P7B stays open until backend integration and combined CI pass. P7C is not authorized.

- **For Codex (approved, Codex implements):**
  - **H0, still blocking:** `private_page` sends `Referrer-Policy: no-referrer`, so browser form POSTs on account, workspace and ingestion pages fail CSRF. Fix it in a security-compatible way (P7B-D3), with regression tests that post with a real `Origin` and with `Origin: null` (P7B-D11).
  - **H1** `app_features` (P7B-D4); **H2** `dashboard` with separate `attention` and `ready` (P7B-D5); **H3** dashboard reports and notices (P7B-D6); **H4/H5** settings messages, `workspace` in account views, dataset history status, styled 429 (P7B-D7).
  - The exact consumed context and each extension's field, type, source, empty behaviour and template are in the checkpoint section of the [P7B backend handoff](docs/design/P7B_BACKEND_HANDOFF.md).
- **For Claude at P7B-CL-FINAL (no redesign):**
  - `home.html`: pass `dashboard.attention` to `next_action` and `dashboard.ready` to `readiness`.
  - `dataset_history.html`: render `dataset.latest_version` with the existing state chip when supplied.
  - Re-run every browser POST flow on actual routes with `P7B_HARNESS_REFERRER` unset, and re-check against combined CI.
- **Not evidence:** the 357 local tests do not show that browser submissions work without the override.


## P7D backend Stage A

P7D backend implementation is on backend/p7d-report-integration from develop `27d49d43c19a486a61c7199292759c77a6046c85`. B-01–B-16, sealed presentation-1/revision 4, historical pdf-1 compatibility, pdf-2 and review-only synthetic candidates are documented in the [backend completion report](docs/architecture/P7D_BACKEND_COMPLETION_REPORT.md). Claude's Stage B consumes the [frontend integration handoff](docs/contracts/P7D_FRONTEND_INTEGRATION_HANDOFF.md). Both feature freezes and production gates remain in force. Final combined integration and owner acceptance are pending.
