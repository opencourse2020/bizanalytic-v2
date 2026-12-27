# Project status

## P7D accepted by the owner · 2026-12-27 (Claude Code)

**P7D is accepted as the technical base for P7E** at `76c49385d58cad97ac9d55609ace2ebf78e41bb7`. Two PDF layout faults must be fixed before release. It is merged into develop through [PR #15](https://github.com/opencourse2020/bizanalytic-v2/pull/15) at `f32c780af0fd183aa3e112d9b4d08f95be47924e`, and [post-merge CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/52045293424) passed (P7D-G05). Nothing is deployed. This replaces the open-review status in the P7D entries below. [Decision](DECISIONS.md#p7d-owner-acceptance--2026-12-27)

**Open before release:**

- A purchased Dataset B report has no opportunity findings: A1 **FAIL** until step I3 is built and A1 is repeated.
- Checkout with the real payment provider is **UNVERIFIED**.
- The two PDF layout faults are not fixed.
- Policies are missing for refunds after delivery, for review and refunds when a section is missing, and for retention and deletion of private references.
- Logistics review of the wording and a reader test have not been done.
- Production commerce, deployment and external AI remain unauthorized.

## P7E-A-CL · 2026-12-27 (Claude Code)

**Owner approvals recorded and specifications reconciled; nothing is implemented.** Baseline `76c49385d58cad97ac9d55609ace2ebf78e41bb7`. Fourteen decisions and nine freeze exceptions are approved with conditions. P7E-D-15 and E-10 are pending. A purchased Dataset B report still has no opportunity findings (**FAIL**), and the provider checkout is **UNVERIFIED**; both are release gates. P7D is accepted and merged; P7E code still needs its own authorization. Outside the nine exceptions, both feature freezes, the public sample and the production restrictions are unchanged. [Completion report](docs/architecture/P7E_A_CL_COMPLETION_REPORT.md)

## P7D-C Stage B combined candidate

Owner review is open on `integration/p7d-commercial-report`. Frontend and backend are combined on the approved develop baseline. The two revised synthetic reports have 22 and 39 pages. The implementation passed 551 hosted PostgreSQL tests and the Redis worker smoke. All 18 distinct local browser cases passed across the initial and corrective runs. The full local run and its long-label correction are documented separately. The candidate awaits final visual reconciliation and explicit approval to integrate. [Acceptance package](docs/architecture/P7D_FINAL_ACCEPTANCE_REPORT.md)

## P7D-CL-FINAL Stage B · 2026-12-24 (Claude Code)

**Integrated P7D frontend ready for owner acceptance; P7D is not closed.** Frontend code `46d8e28d657f8b4aeb1522ea5a48cadc0f4f4736` with backend `1488ab6b97641e7a52e5158a99ea7765b63d4c53`. 551 tests and 18 Playwright tests passed. [Hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51580773487) passed on the final frontend code. All 67 pages of the two pdf-2 candidates were inspected: the values are correct, and the layout needs corrections by Codex before customer use. Both feature freezes, the public sample and the production restrictions are unchanged. [Report](docs/design/P7D_FINAL_FRONTEND_REPORT.md#stage-b)

## P7D-CL-FINAL Stage A · 2026-12-23 (Claude Code)

**P7D-CL-FINAL STAGE A COMPLETE — FRONTEND RECONCILED AND READY FOR BACKEND CONTRACT.** The accepted P7D frontend is merged with the P8B-inclusive develop `27d49d43c19a486a61c7199292759c77a6046c85` and published on `frontend/p7d-reports-opportunities`. On code `c69a6909ab69e93f8155a2f80d68652e89751573`, 513 tests, 177 templates, the migration checks and the worker smoke passed locally, and [hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51311675031) passed on the same SHA. No browser evidence exists on this baseline yet. Stage B waits for Codex's backend contract. P7D is not closed. [Report](docs/design/P7D_FINAL_FRONTEND_REPORT.md)

## P8B closed after integrated verification

PR #13 integrated the accepted advisory backend at `65c6ca5a00f40bdc9c325b5ec85947d35c2d76da`. All 497 PostgreSQL tests and the worker smoke passed on develop. P8C owns presentation. P9/P10 retain the production prerequisites, including support-managed consent withdrawal. Both feature freezes remain active. [P8B closeout](docs/architecture/P8B_CLOSEOUT_REPORT.md)

## P8B owner accepted · controlled integration authorized

The owner approved P8B-P01–P08 and G01–G07, including the provisional bands and rate limits, limited report metadata and production policy deferrals. P8C owns final advisory presentation. Closure requires successful integrated develop CI. [P8B reference](docs/architecture/P8B_COMPLETION_REPORT.md)

## P8B advisory infrastructure · local owner review

The local P8B backend on `backend/p8b-advisory` implements the two advisory forms, human qualification, scoped report sharing and local notifications. Local verification passed all 497 PostgreSQL tests, three browser regressions and the actual Redis/Celery worker smoke. The owner decision register keeps commercial definitions and launch policies provisional. [Completion and verification](docs/architecture/P8B_COMPLETION_REPORT.md) · [Owner decisions](docs/product/P8B_OWNER_DECISIONS.md)

## P7D-CL analytical and commercial report experience · 2026-12-17 (Claude Code)

**P7D-CL COMPLETE — ANALYTICAL AND COMMERCIAL REPORT EXPERIENCE READY FOR OWNER REVIEW AND BACKEND COORDINATION.** Local and uncommitted on `frontend/p7d-reports-opportunities` (a separate worktree from verified develop `3f7a369`). Nothing was pushed, merged or opened as a PR.

- **Delivered:** a styled analysis preparation page (exact version, native CSRF confirmation; the GET creates nothing) with queued, running, failed and complete states and bounded polling. Also the authorized report page (identity, interpretation origin, contents, sections, F-number citations with back links, states), styled optimization and opportunity tool pages, and adapter-ready components for CR-01/04/05 and the D-053 wizard.
- **Local results:** full suite **502 passed** (486 plus 16 new P7D tests); 175 of 175 templates compile (baseline 135); lock, ruff, format, check and migrations clean; worker smoke passed. Isolated PostgreSQL and Redis were used.
- **Browser:** real routes with synthetic accounts; 29 screenshots, covering foreign-access 404s, the commerce sandbox, 375 px, no-script HTML and print rules. `tests/browser_p7b.py` was not run (Playwright is not installed).
- **Unchanged:** backend code, gates, report-1, pdf-1, the feature freezes, P8A decisions and the public sample hashes.
- **Next:** owner review of the open decisions; Codex review of backend adapters B-01–B-16 and the pdf-2 specification.

[Completion report](docs/design/P7D_COMPLETION_REPORT.md) · [Backend handoff](docs/design/P7D_BACKEND_HANDOFF.md)

## P7C closed · 2026-12-17

P7C closed after [PR #11](https://github.com/opencourse2020/bizanalytic-v2/pull/11) integrated the verified ingestion revision into develop at `bdf4927e25bb7701999efee86a23f4da61e7628f`. Integrated Foundation passed 486 PostgreSQL tests and the worker smoke. Local verification passed both H10 browser regressions and the supplemental JavaScript-disabled and polling journeys. Both feature freezes and P8A's production restrictions remain in force. [Technical develop CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49975837702) · [Closeout evidence](docs/architecture/P7C_CLOSEOUT_REPORT.md)

## P7C combined verification · ready for controlled integration

P7C passed 486 local PostgreSQL tests, all 44 focused tests, 135 template compilations, the real Redis/Celery smoke and both H10 browser regressions on combined revision `64f340b091758240c5ee7ab3b84a57c14d769907`. The JavaScript-disabled upload-to-ready journey and both 413 paths passed. Formal closure awaits merged-develop CI. [Integration verification](docs/architecture/P7C_FINAL_INTEGRATION_REPORT.md)

## P7C-CL-FINAL Stage B · frontend reconciled · 2026-12-17 (Claude Code)

**P7C-CL-FINAL STAGE B COMPLETE — FRONTEND RECONCILED, READY FOR CODEX INTEGRATION AND CLOSEOUT.** P7C stays open until Codex's H10 run on this revision, integration and post-merge CI pass.

- **Reconciled:** H01, H02, H03, H05, H08 and H09 consume Codex's backend `62e9b4c` from the published handoff `f28e0cc`. The P7B visual architecture is unchanged. This supersedes the Stage A statement that the ready page never links to analysis start in commercial mode: the server's H05 context now decides.
- **Local results:** **486 passed** (477 plus 9 new P7C tests), focused 44, 135 of 135 templates, ruff, check and migrations clean. Isolated PostgreSQL and Redis were used.
- **Published:** code commit `65535b35cf8c5fc381e16d843dfeec5790023632` on `frontend/p7c-data-ingestion`. Hosted CI [49973612233](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49973612233) passed on that SHA (486 tests and the worker smoke). A docs-only commit records this.
- **Browser:** real routes with synthetic data; see the report for the H03 polling limit and the no-JavaScript proxy. `tests/browser_p7b.py` was not executed here.
- **Next:** Codex runs H10 on the Stage B SHA (G03), then handles integration, hosted CI on the integration head and post-merge CI on develop (G04).

[Completion report](docs/design/P7C_CL_FINAL_COMPLETION_REPORT.md)

## P7C backend Stage A complete · frontend reconciliation pending

Backend `62e9b4c0efab38ac3488f6fbfc8b9bc03322d634` and Claude's synchronized frontend were merged on the review branch `integration/p7c-ingestion` at `71c4fc5710f100ce3c2c78be9cef314ac0613552`. H01, H02, H03, H05, H08 and H09 are available for frontend consumption. Backend local/hosted verification passed 449 tests; the combined technical merge passed all 477 PostgreSQL tests locally and on hosted CI and the two shared browser tests. Both feature freezes and P8A production restrictions remain in force. P7C is open pending Claude's Stage B reconciliation and exact-revision verification before integration into develop. [Backend report and CI](docs/architecture/P7C_BACKEND_FINAL_REPORT.md) · [Frontend handoff](docs/contracts/P7C_FINAL_FRONTEND_HANDOFF.md)

## P7C-CL-FINAL Stage A complete · P8A baseline synchronized · 2026-12-16 (Claude Code)

**P7C-CL-FINAL STAGE A COMPLETE — P8A BASELINE SYNCHRONIZED, READY FOR BACKEND RECONCILIATION.** This supersedes the Stage A waiting entry below.

- **Synchronized:** `frontend/p7c-data-ingestion` merged verified develop `ad4b4eb` (P8A integration `82ec031`, CI 49823696773 and 49825443564 successful) in merge `c11c15c`, which preserves the ancestry. It keeps checkpoint `9485986` and docs commit `f65599c`.
- **Local results (synchronized tree):** **470 passed** in 231.56 s (442 from develop plus 28 in the P7C file), including P8A's 20 commercial tests and the real-Redis worker test on the isolated broker. The focused P7C file passed 28, and 133 of 133 templates compile. The Redis/Celery smoke passed on isolated Redis. `tests/browser_p7b.py` was not run, because Playwright is not installed.
- **Commercial boundary:** the ingestion ready page shows no analysis link in commercial mode and never links to commerce, pricing or analysis start. This is pinned by a new test.
- **Published:** published as `56c232a497066b01f4609977a0adf802c1264da8`. Hosted CI [49834407960](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49834407960) passed on that SHA (470 tests and the worker smoke); a later docs-only commit records this
- **Next:** Codex runs H10 (G03), implements H01, H02, H03, H05, H08 and H09, and publishes the P7C backend contract (Stage B). G04 needs CI on the exact integration head and post-merge CI on develop.

[Stage A report](docs/design/P7C_CL_FINAL_STAGE_A_REPORT.md)

## P7C-CL-FINAL Stage A · 2026-12-16 (Claude Code)

**P7C-CL-FINAL STAGE A WAITING FOR VERIFIED P8A CLOSURE.** The owner accepted P7C (P7C-D1 to D5) and approved safeguards P7C-G01 to G05, which are recorded in `DECISIONS.md`. G03 (shared Playwright run) and G04 (hosted CI on the integration head and on develop) are not yet met. The accepted work is preserved in local checkpoint commit `948598627cddba66bcaa8d969ce2b6199587d6b0` on `frontend/p7c-data-ingestion` (parent `1232c30`). It is not pushed.

- **Why waiting:** `origin/develop` is still `1232c30` and no P8A branch, PR or hosted CI exists on the remote. P8A exists only as the local, unpublished ref `backend/p8a-commercial-infrastructure` at `cf9ca92`.
- **Not done until P8A closes:** synchronization with develop (WP3), WP5 regression on the synchronized tree, push and hosted CI (WP7). Stage B awaits Codex's P7C backend contract.
- **Documentation:** the decision records, these status entries and the Stage A report go into the next authorized P7C commit, after P8A closure is verified.
- **Unchanged:** both feature freezes, production commerce disabled, P8A records untouched, P7C not closed, P7D not started.

[Stage A report](docs/design/P7C_CL_FINAL_STAGE_A_REPORT.md)

## P7C-CL data ingestion journey · 2026-12-16 (Claude Code)

**P7C-CL COMPLETE — READY FOR OWNER REVIEW.** This is local implementation and testing only on `frontend/p7c-data-ingestion` from develop `1232c30`. Nothing is committed, pushed or merged.

- **Built:** the production P5A customer journey: upload, inspect, worksheet, mapping, financial confirmations, validate, review, exclusions, finalize, analysis link. No Python, URL, setting, migration or status code changed.
- **Checks:** 448 PostgreSQL tests passed (422 plus 26 new) and 133 of 133 templates compile. Browser journeys A–G passed on real routes with native POSTs and no overrides, with the exceptions in report section 14.
- **Not run:** `tests/browser_p7b.py`, because Playwright is not installed. Its two selectors were updated for P7C markup and need Codex to run them (P7C-H10).
- **Handoffs:** P7C-H01 to H10 are proposals, and none is approved. Both feature freezes hold. P8A records are unchanged. P7D has not started.

[Completion report](docs/design/P7C_COMPLETION_REPORT.md) · [UX specification](docs/design/P7C_INGESTION_UX_SPECIFICATION.md) · [Backend handoff](docs/design/P7C_BACKEND_HANDOFF.md)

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


## P7B final acceptance · 2026-12-16 (Claude Code)

**P7B final acceptance evidence is submitted for owner approval.** Claude reconciled the two failing frontend expectations on the combined branch `integration/p7b-workspace-dashboard` (start `c9ed015`) and rendered the dashboard's attention, pending, ready and latest-report states independently. The customer workflows were verified in an actual browser with native POSTs and no override.

- Only templates, one stylesheet, tests and documentation changed. There is no backend change, and both feature freezes hold.
- Implementation `ae8f3da` is pushed fast-forward to the integration branch. [Hosted CI 49687207841](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49687207841) succeeded with 422 passed.
- Nothing is merged into `develop` or `main`, and no pull request was opened.
- It builds on Codex's `dd08088`, which added [the integration report](docs/architecture/P7B_INTEGRATION_REPORT.md). P7C is not authorized.

[Final acceptance report](docs/design/P7B_FINAL_ACCEPTANCE_REPORT.md)

## P7B COMBINED INTEGRATION PUBLISHED — FRONTEND RECONCILIATION PENDING

The published implementation is `c9ed0153be9d22eb6d9960968c11c3e4ce04fae7` on `integration/p7b-workspace-dashboard`. Local and hosted PostgreSQL runs each had 386 passes and two known frontend failures. Both browser checks passed. Claude should use the [integration report and checkout instructions](docs/architecture/P7B_INTEGRATION_REPORT.md). P7B remains open under F12.

The combined branch uses approved frontend e5858ac and backend ecd63b1 on develop bfeee7b. PR 7 remains recorded on docs/p0-knowledge-extraction. Both feature freezes remain active. P8A stays isolated. Earlier checkpoint entries below are historical. Final acceptance requires Claude's reconciliation, browser verification and successful integrated CI.

## P7B baseline amendment · 2026-12-16

Integration is blocked. PR 7 landed on docs/p0-knowledge-extraction at b964b62. Remote develop remains bfeee7b. The isolated combined run on the published merge tree passed 386 tests with two pre-adapter expectations failing in tests/test_p7b_accounts.py. Both browser tests passed. Confirm the intended develop baseline and reconcile settings navigation and empty-workspace expectations with Claude before integration. [Evidence and next steps](docs/architecture/P7B_BACKEND_COMPLETION_REPORT.md)

## P7B backend checkpoint · owner review

The dedicated backend branch contains the local H0–H5 correction and dashboard adapter. On 2026-12-15, 338 backend PostgreSQL tests and two separate actual-browser tests passed. P7B remains open pending frontend reconciliation, combined tests, browser acceptance and hosted CI. P8A is preserved separately. [Completion evidence](docs/architecture/P7B_BACKEND_COMPLETION_REPORT.md)

## P8A commercial infrastructure · local owner review

The backend worktree contains the uncommitted test-mode commercial implementation on `backend/p8a-commercial-infrastructure`, based on integrated P7A revision `bfeee7b7dd47e6fad097cd6b819777b184b7aa7b`. It adds verified one-time payment, workspace-scoped report entitlement, diagnostic consumption and retryable delivery of immutable reports. The combined PostgreSQL run passed all 315 tests, including eight commercial tests. The Core Intelligence Feature Freeze and Commercial Report Feature Freeze remain active. Live activation and commercial terms require separate decisions. See the [P8A completion report](docs/architecture/P8A_COMPLETION_REPORT.md) and [owner decision checkpoint](docs/product/P8A_OWNER_DECISIONS.md). Earlier phase entries below remain historical.

Updated 2026-12-13 after P6B integration on `develop`. P5C is owner-approved and integrated at `0137d0e` (D-042 and D-043). P2, P4, P5A and P5B are complete and owner-approved (D-025, D-029, D-033 and D-037). The integrated P4 baseline `bf910d4` passed hosted Foundation CI.

All reported local acceptance checks passed on the approved CPython 3.13.18 baseline. The results include 19 applied migrations, 22 passing PostgreSQL tests, live Redis worker execution, HTTP checks, and local workflow validation. The two documented HSTS warnings carry forward to production-specific verification in P9/P10. [P2 completion report](docs/architecture/P2_COMPLETION_REPORT.md)

The integrated P2 revision `f31076d` passed Foundation CI. The owner authorizes P3 and P4 once Git integration succeeds and the required CI checks pass there. Claude Code and Codex will use separate Git worktrees and share frontend/backend integration contract v1. [Shared contract](docs/contracts/FRONTEND_BACKEND_CONTRACT.md)

| Phase | Lead | Status | Gate |
|---|---|---|---|
| P0 Knowledge extraction | Codex | Complete and owner-approved | P1 preparation authorized in P1-S |
| P1 Requirements | Shared | Closed and owner-approved | All 11 product decisions recorded |
| P2 Foundation | Codex | Complete and owner-approved | Local acceptance checks passed |
| P3 Design system | Claude | Complete and owner-approved (P3-CL-FINAL, D-044–D-048); integrated into `develop` at `a8c884c` with passing hosted CI | Not production readiness or WCAG certification. [P3 completion report](docs/design/P3_COMPLETION_REPORT.md) |
| P4 Accounts and workspaces | Codex | Complete and owner-approved | Integrated into `develop` with passing hosted CI. |
| P5A Ingestion | Codex | Complete and owner-approved | Integrated at `2a730ab` with passing hosted CI. |
| P5B Deterministic analytics | Codex | Complete and owner-approved | [P5B verification](docs/architecture/P5B_COMPLETION_REPORT.md) |
| P5C Optimization | Codex | Complete and owner-approved | [P5C report](docs/architecture/P5C_COMPLETION_REPORT.md) |
| P5D Opportunity Intelligence | Codex | Complete and owner-approved locally | Integrated at `095b061` with passing hosted CI. [P5D report](docs/architecture/P5D_COMPLETION_REPORT.md) |
| P5 Core Intelligence | Codex | P5A–P5D owner-approved | Initial-release feature freeze in effect under D-052. |
| P6A AI interpretation | Codex | Owner-approved and locally verified | [P6A completion](docs/architecture/P6A_COMPLETION_REPORT.md) |
| P6B Reports | Codex | Closed, owner-approved and integrated. Commercial Report Feature Freeze active. | [P6B completion report](docs/architecture/P6B_COMPLETION_REPORT.md) |
| P7 Frontend | Claude / Codex | P7A integrated. P7B closed with passing develop CI. P7C authorized under A12. | [Closeout report](docs/architecture/P7B_CLOSEOUT_REPORT.md) |
| P8 Billing and consulting | Shared | P8A technically closed with passing hosted CI. Production commerce disabled. P8B and P8C remain separate workstreams. | Test-mode billing and lead flows |
| P9 QA and security | Shared | Pending | Release acceptance |
| P10 Staging and pilot | Codex | Pending | No V1 impact, pilot approval |
| P11 Migration and cutover | Codex | Pending | Rehearsal and owner authorization |

## 2026-12-13 P7B-CL-CHECKPOINT (Claude Code)

**Status: P7B FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING.** The owner approved P7B-D1 to P7B-D12 ([DECISIONS.md](DECISIONS.md)). This is conditional frontend acceptance; P7B stays open until backend integration and combined CI pass (P7B-D12). Claude publishes `frontend/p7b-accounts-dashboard` for hosted CI (P7B-D10); nothing is merged into `develop` or `main`. Codex implements H0–H5 against the [backend handoff](docs/design/P7B_BACKEND_HANDOFF.md), whose checkpoint section lists the exact context the templates read and the approved extensions. P7C is not authorized.

The 357 local tests use the Django test client, which sends no `Origin` header. They are not evidence that browser form submissions work without the review override. P7B-D11 requires real-`Origin` regression tests and a browser re-check with the override off once H0 lands.

## 2026-12-13 P7B customer accounts, workspace and dashboard (Claude Code), historical

**Status at the time: frontend complete locally, ready for owner review.** Nothing was committed, pushed or merged. The branch `frontend/p7b-accounts-dashboard` was created from verified `develop` `bfeee7b`.

- **Built:** production identity and app layouts; every P4 account template; the authenticated shell with real-route navigation; the decision-ordered dashboard (neutral on today's actual route, States A–E once the context exists); and dataset, version and report history. These are template overrides only, with no Python change. [Completion report](docs/design/P7B_COMPLETION_REPORT.md)
- **Checks:**
  - lock, ruff, format, Django check and migration drift are clean;
  - 83 templates compile;
  - 50 P7B tests passed;
  - the full suite passed on a disposable local PostgreSQL 14 (357 passed: 307 baseline + 50 P7B).
- **Browser:** actual routes at 375, 768, 1280 and 1440 px, plus keyboard, no-JS and reduced-motion checks.
- **Blocker H0 (pre-existing, P4):** the `Referrer-Policy: no-referrer` header makes browsers send `Origin: null`. Every browser form POST from the account, workspace and ingestion pages then fails CSRF with 403: sign-in, sign-out, uploads and mapping. The automated tests miss it. The fix is Codex's, subject to owner approval. [Backend handoff](docs/design/P7B_BACKEND_HANDOFF.md)
- **Awaiting (at the time):** owner review, the H0–H3 decisions, and authorisation to publish. These were resolved by P7B-CL-CHECKPOINT above.

## P6B implementation before owner acceptance

Private diagnostic and advanced reports use immutable snapshots. The advanced PDF renders the same approved presentation as the web report, with explicit evidence coverage, citation links and rule-based availability. P6B uses the verified P6A integration at `31126d1`. Production and commercial entitlement integration remain future work. The commercial adjustment adds verified diagnostic boundaries, full-population ranking and a [static synthetic sample](docs/samples/p6b-v1/README.md). All 230 local PostgreSQL-backed tests passed, including the previous 225. The 19-page incomplete reference and 35-page commercial sample passed PDF inspection. D-058, D-059 and release of the static sample pair await owner review. [Completion and release gates](docs/architecture/P6B_COMPLETION_REPORT.md)

## 2026-12-12 P7A checkpoint

**Status: FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING.** This is conditional acceptance, and P7A is not closed.

Completed and evidence:

- The production public website templates are built: 12 page templates serving 13 URLs, a public layout, real navigation, and an SEO head that is noindex by default.
- The owner approved ten P7A decisions under P7A-CL-CHECKPOINT. They are recorded as P7A-D1 to P7A-D10 under a dated entry in [DECISIONS.md](DECISIONS.md). Permanent IDs are reconciled at integration, because Codex's P6B branch may hold unpublished IDs.
- Pricing wording is now "$49 one-time purchase", still Provisional (P7A-D8). Entitlement units, free allowance, refunds, regeneration rights and dataset-version billing remain P8A decisions.
- The indexing refinements (P7A-D4) are in the [route contract](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md). The pending sample, privacy and terms pages force `noindex`.
- Checks re-run at the checkpoint:
  - lock, ruff, format, Django check and migration drift are clean;
  - 47 templates compile;
  - 29 P7A tests passed;
  - in the browser, the corrected pricing was verified at 375 and 1440 px.
- Full suite locally: 176 passed and 71 errors. All 71 are `OperationalError`: the local PostgreSQL refuses the connection without a password. That known limitation stands. No authorized isolated PostgreSQL is available, and Codex's credentials were not used, so the database tests were not executed here. Hosted CI runs them.
- Publication (P7A-D10): the checkpoint `f2a332b` is pushed to `frontend/p7a-public-website`. [Hosted CI run 49022942908](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49022942908) passed with 247 tests, including the database tests. Nothing is merged into `develop` or `main`.
- Reports: the [completion report](docs/design/P7A_COMPLETION_REPORT.md), the [specification](docs/design/PUBLIC_WEBSITE_SPECIFICATION.md) and the [route contract](docs/design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md).

Blocked on:

- Codex's routing adapter, built against the published frontend commit;
- the P6B canonical sample (P7A-D9);
- the P8B inquiry;
- owner copy inputs: legal text, contact address, About facts, P8A pricing terms and blog publication.

Next authorized action: Codex builds the backend adapter. Claude re-checks the pages on real routes once it lands. P7B is not started and awaits a separate authorization.

## P6A local verification

The [P5D integration run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48070160870) passed on `095b061`. P6A adds controlled interpretation plans, private citation mapping, validation, deterministic fallback and worker execution. All 218 tests passed locally including the 172 existing cases. Both PostgreSQL migrations and a real Redis-backed worker passed. Provider access defaults to disabled. The OpenAI adapter has offline transport coverage only. The owner approved D-055 through D-057 and all six P6A contracts. Hosted P6A CI and integration are tracked separately.

## P5D closeout

The [rule catalogue](docs/contracts/OPPORTUNITY_RULE_REGISTRY.md) covers ten opportunity families using completed analytics and optional optimization. PostgreSQL protects generation evidence independently of review events. The [evidence contract](docs/contracts/OPPORTUNITY_EVIDENCE_CONTRACT.md) separates signed scenario comparisons, observed exposure and supported conditional amounts. Production remains disabled. The owner approved D-049 through D-051, the four opportunity contracts and the six P7D interface requirements. See D-052 through D-054 for the freeze, interface requirements and deferred work.

The owner accepted 172 locally passing tests including 144 regressions and 28 new tests, PostgreSQL evidence protection and real Redis/Celery execution. P5D branch Foundation CI passed before integration. Develop CI was pending when the merge was prepared. The feature freeze covers P5A Data Intelligence, P5B Deterministic Analytics, P5C Mathematical Optimization and P5D Opportunity Intelligence once P5D is successfully integrated. See [closeout and phase handoff](docs/architecture/P5D_COMPLETION_REPORT.md#owner-acceptance-and-release-boundaries).

## P5C closeout

The integrated P5B revision `4065611` passed hosted CI. P5C uses PuLP 3.3.2 and CBC 2.10.3 for bounded integer allocations. All 144 tests passed, including 101 regressions and real Redis/Celery execution. Both PostgreSQL migrations, lock, Django and Ruff checks passed. P5C-C-FINAL accepts the four optimization contracts and the 43 new tests. See D-042 and D-043 for provisional limits and release requirements.

## P5B closeout

All 101 tests passed locally, including 69 regressions and a real analytics worker on Redis. Both PostgreSQL migrations, Django, the lock and Ruff checks passed. The owner approved the 76-definition [registry](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md), [evidence](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) and [interfaces](docs/contracts/ANALYTICS_INTERFACE_CONTRACT.md). No dependencies were added. PostgreSQL protects completed evidence. P5B-C-FINAL authorizes publication, integration after hosted checks and branch preparation after integration CI.

Evaluate anomaly coverage in the pilot. Label shipment-based HHI explicitly and keep completion distinct from carrier failure. Address commercial top-N projections before final report release. P5C requires complete authorized input and independently confirmed feasibility. Production analytics access stays disabled pending approved reporting and entitlements.

## P4 closeout

The owner accepted the P4 implementation, local verification and accounts/workspace contract. On CPython 3.13.18 and Django 5.2.20, all 39 tests passed, PostgreSQL migrations were verified, and Redis delivered the smoke task to a real Celery worker. Production email, trusted proxy configuration and rate-bucket maintenance are deferred to P9/P10. Retention and deletion policy await approval during launch preparation. P5A is authorized after P4 integration and successful hosted checks. [P4 completion report](docs/architecture/P4_COMPLETION_REPORT.md)

## P5A closeout

P5A-C-FINAL approves the ingestion implementation and all three contracts. All 69 local tests passed, including 39 regressions. PostgreSQL migrations and validation through actual Redis and Celery passed. The owner approved `shipment-v1`, its supported currencies and canonical units, strict directed lane eligibility, explicit acceptance of duplicate exclusions, and immutable ready versions. File limits are provisional until P9/P10 capacity testing. [P5A completion report](docs/architecture/P5A_COMPLETION_REPORT.md)

P5B may use only confirmed inclusive amounts to establish all-in eligibility. Unknown, exclusive and component-only amounts lack all-in eligibility. Preserve negative adjustments, disclose them separately and exclude them from gross charge metrics. Label gross observed charges accurately and distinguish them from net expenditure. P3 continues independently.

## P0 checkpoints
- [x] WP1 baseline, features, business rules, workflows, data contract — owner review before WP2
- [x] WP2 analytics, optimization, AI, reports — assessment delivered and carried into the final package
- [x] P0-C-FINAL greenfield consolidation and handoff — replaces the planned WP3–WP5 sequence
- [x] Owner approval of final P0 package
- [x] Separate owner authorization for P1 requirements preparation

## P1 checkpoint

The [approved package](docs/product/PRODUCT_REQUIREMENTS.md) includes shipment-level CSV and XLSX, advanced AI interpretation and professional PDF, basic About and blog, a one-time advanced purchase and two distinct advisory intakes. All decisions PD-01–PD-11 are recorded. Git integration and branch creation are prerequisites for P2.

## Historical P0 checkpoint · 2026-12-07 WP2 findings

The assessment used read-only V1 main at `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5` and started from V2 `adeb34e28c983a308239787b4d0db8e734c0a13f`. Independent calculations and isolated source probes expose conflicting service rates, pooled carrier mix bias, unsupported annualization and schema drift. The three recorded test outputs reproduced exactly. End-to-end reports, CBC, production and external AI remain unverified.

The owner must review eligibility, cost basis, compatible demand, scoring, financial evidence and report safeguards. All V2 recommendations remain proposals. Stop here. WP3 and implementation have not begun.

## 2026-12-07 P3 session update
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / base `f31076d`, uncommitted

Completed and evidence: design tokens, component library, 17 prototype pages and design documentation. See the [completion report](docs/design/P3_COMPLETION_REPORT.md).

Tests and actual results: templates render on Django 5.2.20. Browser structure, contrast (all states), keyboard and responsive checks at 375, 768 and 1280 px pass after fixes. The project pytest suite was not run.

Blockers and risks: none blocking. The account templates depend on the unmerged P4 draft contract. Some report and ingestion fields are assumptions pending P5/P6.

Pending owner decisions: approve P3; how to present the standalone free diagnostic; whether to commit `docs/design/references/` and the rendered `docs/design/preview/`; the advisory intake bands.

Next authorized action: owner review. No commit, push or merge is authorized.

## 2026-12-07 P3 revision: homepage
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL revision / `frontend/p3-design-system` / base `f31076d`, uncommitted

Completed and evidence: the owner requested changes because the homepage looked AI-generated. `templates/marketing/homepage_prototype.html` was redesigned and `static/css/pages/home.css` added. Palette, light theme, fonts and synthetic data are unchanged. Decisions DS-10 and DS-11 are in `docs/design/DESIGN_SYSTEM.md`.

Tests and actual results: re-rendered on Django 5.2.20. Visual, overflow, keyboard-focus and contrast checks at 375, 768 and 1280 px pass. The audit runner's 1.00:1 reading on the hero sheet is a timing artifact of its fade-in; measured after the animation, the lowest ratio is 4.52:1.

Pending owner decisions: approve the revised homepage; whether to carry the same art direction to LogiFlex, pricing and the advisory pages.

Next authorized action: owner review. No commit, push or merge is authorized.

## 2026-12-07 P3 revision: pricing architecture
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL pricing clarification / `frontend/p3-design-system` / base `f31076d`, uncommitted

Completed and evidence: the hybrid pricing architecture is in place (DS-12):
- The central pricing page has a self-service section and an advisory section.
- LogiFlex `#pricing` and the advisory `#engagement` sections reuse three new shared components.
- $49 is marked as a prototype price.
- No billing, route or entitlement change. Route and P8 context proposals are in HANDOFF.md.

Tests and actual results: re-rendered on Django 5.2.20. No horizontal overflow at 375, 768 or 1280 px on the public pages. One `h1` per page and no duplicate IDs. Contrast audit across all states passes, apart from the known homepage animation artifact. A pre-existing 8 px mobile overflow from `.row.g-5` was fixed in `base.css`. The project pytest suite was not run.

Pending owner decisions: final Advanced Analysis price; free allowance wording; advisory engagement models, quote bases and scope boundaries.

Next authorized action: owner review; Codex to acknowledge the `/pricing/` route and P8 pricing-context proposals. No commit, push or merge is authorized.

## 2026-12-07 P3 revision: motion and compact pricing cards
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL motion pass / `frontend/p3-design-system` / base `f31076d`, uncommitted

Completed and evidence:
- Six transitions from the transitions.dev skill are installed (DS-13): texts reveal, learn-more hover, panel reveal, success check, shimmer, and modal timing. Accordion and off-canvas timing use the shared motion tokens.
- New files: `static/css/motion.css` and the motion tokens in `tokens.css`. The orchestration is in `app.js`.
- Pricing cards are shorter, with the same content. At 1280 px, plan cards went from 691 to 569 px and service cards from 714 to 582 px.

Tests and actual results:
- The preview audit at 375, 768 and 1280 px on all 17 pages finds no overflow, heading, landmark or contrast failures. The earlier homepage animation artifact is gone now that the audit waits 800 ms.
- Browser timing samples confirm each transition. The modal keeps focus.
- Reduced motion was reviewed in the code only.
- The project pytest suite was not run.

Owner decision (2026-12-07): the motion set and the compact card heights are approved.

Next authorized action: none pending for this revision. No commit, push or merge is authorized.

## 2026-12-07 P3: account prototypes aligned to the approved P4 contract
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / base `f31076d`, uncommitted; `develop` is at `bf910d4` and not yet synchronized

Completed and evidence:
- The auth and account-settings prototypes now cover every route and state in the approved accounts and workspace contract (D-029), with its exact field names, POST and CSRF forms, and generic copy.
- Log out is a POST form across the app shell.
- Settings no longer shows workspace data.
- A styled 429 page is proposed.
- The P7 integration plan and the sync steps are in HANDOFF.md.
- No Python, authentication or workspace authorization code changed, and no live account workflow was wired.

Tests and actual results: the preview audit passes on all 17 pages at 375, 768 and 1280 px. Every account state has one `h1` and labelled inputs. The project test suite was not run.

Pending owner decisions: authorize a P3 checkpoint commit and the merge of `develop` (only HANDOFF.md and PROJECT_STATUS.md overlap). Codex to confirm the template ownership, heading copy and 429 proposals.

Next authorized action: P3 continues. Synchronization waits for owner authorization. No commit, push or merge has occurred.

## 2026-12-07 P3: synchronized with develop
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / checkpoint `d31b4fd`, merge `7dabf9d` of `develop` `2a730ab` (owner-authorized, not pushed)

Completed and evidence: P3 is committed and merged with the P4 and P5A baselines. Only the two notes files conflicted, and both were resolved by keeping both sides. Reference images and generated previews stay untracked, pending an owner decision.

Tests and actual results: lock check, Ruff, `manage.py check`, the migration check and 33 non-database tests pass. The live homepage and 404 render with the P3 layout. The preview audit passes on all 17 pages. A texts-reveal timer fallback and a resting-state audit fix were added after the merge and are not yet committed. The 36 PostgreSQL tests were not run: the only database stack belongs to the backend worktree (see HANDOFF.md).

Next authorized action: P3 continues. Align the ingestion prototype with the approved P5A contracts. No push is authorized.

## 2026-12-07 P3: ingestion prototype aligned to the approved P5A contracts
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / base `7dabf9d`, uncommitted

Completed and evidence: the ingestion prototype was rebuilt on the P5A contracts (D-033). It has one panel per route and version state, including 400, 409 and a proposed 413. Its field names, choices and labels are generated from `MappingForm`, and the rule, exclusion and capability text is copied from the backend. It shows raw, accepted and excluded counts. Exclusions are kept apart from overlapping issue counts, and unavailable capabilities show "Not available", never 0. The hidden `revision` and `review_token` are present, and exclusion acceptance is required. No ingestion Python changed. The P7C plan is in HANDOFF.md.

Tests and actual results: the preview audit passes on all 17 pages at 375, 768 and 1280 px. On the ingestion page, a form diff, a text diff against the backend rules, capabilities and states, and the accessibility checks all pass. 33 non-database tests pass; the PostgreSQL tests were not run. `app.js` now scrolls to and focuses a panel switched from inside content.

Pending owner decisions: review `ingestion.html`; authorize a checkpoint commit of this and the earlier uncommitted fixes. Codex to answer the 413 page, history context, label and capability-name proposals.

Next authorized action: P3 continues. No commit, push or merge is authorized.

## 2026-12-07 P3: ingestion design audit
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / base `7dabf9d`, uncommitted

Completed and evidence: design-auditor skill audit of the ingestion prototype. Overall 55/100, accessibility 70/100, ethics 100/100, usability 94/100. Findings and fixes are in HANDOFF.md. No code changed.

Tests and actual results: reflow at 375 px passes in all 13 states. Non-text contrast fails. Unchecked checkbox, radio and small-select borders measure 1.30:1, and field borders 1.82:1. The focus ring measures 1.82:1 on white.

Blockers and risks: the earlier preview audit checked text contrast only, so these system-wide control and focus contrast gaps went undetected.

Fixes applied on owner approval:
- `--bz-control-border` is the resting border of every control; it measures 3.9:1 on white.
- `--bz-focus-ring` is now a solid ring, a white gap then blue-600, measuring 6.05:1. `base.css` now overrides Bootstrap's control focus styles and covers `summary`.
- Every required field in the ingestion and advisory prototypes carries the "Required" chip.
- The preview audit, the required-field check and the 33 non-database tests pass. Focus was verified with real Tab presses, on navy as well.

Pending owner decisions: review the new focus ring and borders, which are visible on every page. Audit items 4 to 8 are still open.

Next authorized action: P3 continues. No commit, push or merge is authorized.

## 2026-12-07 P3: P5B contract review
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / `5cea1f9`

Completed and evidence: the three P5B contracts (metrics-1, evidence-1, analytics interface v1) were read from `develop` without merging. The report prototype was reviewed against them and has 12 conflicts. Among them:
- "Total spend" stands where gross observed charges belong, and Q2 deltas need cross-version comparison, which is unsupported.
- Some metrics are invented (fuel efficiency, transit days, damage claims), and the spend chart is weekly against a budget.
- The charge components add up to the total.
- Negative adjustments, completion and concentration are missing, and anomalies are framed as fact.
- Truncation, evidence context and run states are missing.

The details are in HANDOFF.md. No code changed.

Pending owner decisions:
- authorize rebuilding the report prototype on the P5B contracts in P3;
- authorize syncing `develop` (`4065611`) into this branch at the clean `5cea1f9` checkpoint;
- push and the untracked preview and reference files remain undecided.

Next authorized action: P3 continues. No push or merge is authorized.

## 2026-12-07 P3: report prototype rebuilt on the P5B contracts
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / merge `a529947` of `develop` `4065611` (owner-authorized), rebuild uncommitted

Completed and evidence: the report prototype was rebuilt from real P5B engine output on synthetic shipments that match the ingestion ready state. It has seven run states, and its complete state follows metrics-1, evidence-1, screen-1 and monthly-1. Nothing is recalculated in the frontend, and unavailable values show "Not available" with the backend reason. Opportunities, AI and PDF were removed until P5C, P5D and P6. The reproducible generator is in `docs/design/tools/p5b_report/`. The details and the P7D rendering rules are in HANDOFF.md.

Tests and actual results:
- The preview audit passes on all 17 pages at three widths, with 0 issues.
- The report passes reflow at 375 px in all seven states, and its tables fit at 1280 px.
- There are no duplicate IDs and no unlabelled controls.
- 55 non-database tests pass. The PostgreSQL tests were not run.

Blockers and risks: the dashboard, homepage and opportunities still show pre-P5B illustrative spend and savings.

Pending owner decisions:
- review `report.html`;
- authorize a commit of the rebuild;
- Codex to answer display names, P7D section scope, source-row display and the top-N plan;
- push, and the untracked preview and reference files, remain undecided.

Next authorized action: P3 continues. No commit, push or merge is authorized.

## 2026-12-07 P3: P5C contract review
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / merge `a529947`, P5B rebuild still uncommitted

Completed and evidence: the four P5C contracts were read from `develop` `0137d0e` without merging. Annualized savings ranges conflict with allocation-1, which establishes no annualization or realized benefit. They appear on opportunities, the dashboard and the homepage. So do the routing and accessorial opportunity types and the High/Moderate evidence badges. A P7D scenario wizard mapped to scenario-1 and a results layout are proposed in HANDOFF.md. No code changed.

Pending owner decisions:
- commit the P5B report rebuild;
- sync `develop` `0137d0e` at that clean checkpoint;
- authorize a carrier-allocation prototype;
- homepage savings positioning.
Codex to answer six questions on the wizard and on P5D linkage.

Next authorized action: P3 continues. No commit, push or merge is authorized.

## 2026-12-07 P3: P5C frontend prototype and homepage positioning
Date / agent / phase / branch / commit: 2026-12-07 / Claude Code / P3-CL / `frontend/p3-design-system` / `188b5d5` committed, `develop` `0137d0e` merged at `bbddd7e` (CI passed); the new work was committed on 2026-12-08 on owner authorization

Completed and evidence:
- A carrier-allocation prototype (`allocation.html`) in four states: shipment groups, configure, results optimal and results infeasible.
- It is generated from real P5C output on synthetic inputs: base difference +$2,605.00, one sensitivity at −$415.00, and an infeasible run.
- The homepage is repositioned: the recommended headline and copy, no annualized ranges, and observed, descriptive and modeled figures labelled apart.
- See the [P5C frontend handoff report](docs/design/P5C_FRONTEND_HANDOFF_REPORT.md).

Tests and actual results:
- Lock, Ruff, format, Django check and migrations are clean; 90 non-database tests passed.
- The 18-page audit at 375/768/1280 px is clean.
- The escaping injection test passed.
- Evidence and template reproduce byte for byte.

Blockers and risks: Codex to confirm:
- the offer source values;
- the readable group projection;
- the wizard field names;
- the percent to basis-point conversion;
- server-side pagination.

The dashboard and opportunities pages still show pre-contract annualized ranges.

Pending owner decisions:
- final P3 integration.

Next authorized action: owner review. The prototype and homepage revision are committed (2026-12-08). No push, merge into `develop`, P7A or P7D is authorized.

## 2026-12-08 P3-CL-FINAL: acceptance, integration and P7A preparation
Date / agent / phase / branch / commit: 2026-12-08 / Claude Code / P3-CL-FINAL / `frontend/p3-design-system` / final commit "feat(p3): finalize contract-aligned frontend design system and report prototypes"

Completed and evidence:
- P3 accepted and recorded as D-044–D-048: generator ownership, metric labels, report content, source rows, top-N, the claims policy and the template restyling boundary.
- New: the [report prototype specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md) and the [P5B frontend handoff](docs/design/P5B_FRONTEND_HANDOFF_REPORT.md).
- The P5B generator is lint-clean, and its report card now places P5C correctly.

Tests and actual results:
- Lock, Ruff, format, Django check and migrations clean; 90 non-database tests passed; 18 templates render.
- Preview audit at 375/768/1280 px clean.
- The PostgreSQL suite was not run locally (no isolated test database), so hosted CI is the gate.

Blockers and risks:
- Codex is implementing P5D concurrently. Its decision IDs should continue after D-048.
- Deferred backlog: P7A public site and sample report; P7B dashboard; P7C live ingestion; P6B/P7D reports, top-N, optimization wizard, Opportunity Intelligence, AI, print and PDF; P8 entitlements and pricing.

Pending owner decisions: none for P3. P7A starts with P7A-CL.

Integration result:
- Frontend commit `d881983`: hosted CI run 47951010069 passed.
- Merged into `develop` as `a8c884c`. Hosted CI run 47951277403 passed with the full PostgreSQL and Redis suite (144 tests).
- `frontend/p7a-public-website` was created from `a8c884c` and published.

Next authorized action: await P7A-CL. No P7A implementation and no merge into `main`.

## 2026-12-08 P3: P5D contract review and P5C checkpoint completion
Date / agent / phase / branch / commit: 2026-12-08 / Claude Code / P5C checkpoint (not P7A) / `frontend/p7a-public-website` / base `a8c884c`, committed 2026-12-08 on owner authorization (not pushed)

Completed and evidence:
- The four P5D contracts were read from Codex's local commit `6866e4e`, which is not yet pushed or integrated.
- The P5C prototype now uses the approved offer source tokens with friendly labels, the approved group order and 10/20/30 pagination.
- P7D requirements are recorded in the P5C handoff (section 9) and the report prototype specification (section 6).

Tests and actual results: listed in the session's verification; see HANDOFF.

Blockers and risks: decision IDs collide. P3-CL-FINAL's D-044–D-048 are on `develop`, and P5D's D-044–D-049 are in `6866e4e`. Codex should renumber at sync; proposed D-049–D-054.

Pending owner decisions:
- none outstanding. The ID clash was resolved by Codex renumbering P5D to D-049–D-054, and the `develop` sync was done on 2026-12-08 (see the next entry).

Next authorized action: owner review. No P5D prototype, opportunity routes or P7A implementation.

## 2026-12-08 P3: synchronized with develop after P5D
Date / agent / phase / branch / commit: 2026-12-08 / Claude Code / P5C checkpoint upkeep (not P7A) / `frontend/p7a-public-website` / merge of `develop` `095b061` into `ccee772`, owner-authorized

Completed and evidence:
- `develop` `095b061` merges P5D (`6866e4e`); its hosted CI run 48070160870 passed.
- Codex renumbered the P5D decisions to D-049–D-054, so they no longer clash with P3's D-044–D-048.
- `HANDOFF.md` conflicted only because both sides appended entries. Both were kept in date order: P3-CL-FINAL, then Codex's three P5D entries, then Claude Code's P5D review. `DECISIONS.md` and `PROJECT_STATUS.md` merged cleanly.
- Note: the P5D row in the phase table still reads "Develop CI pending at integration"; Codex owns that row.

Tests and actual results: see HANDOFF.

Blockers and risks: none.

Pending owner decisions: whether to push the branch.

Next authorized action: await P7A-CL. No P7A implementation.

## 2026-12-08 P3: P6A presentation requirements recorded
Date / agent / phase / branch / commit: 2026-12-08 / Claude Code / documentation only (not P7A) / `frontend/p7a-public-website` / base `87d41c2`, committed as `fbbbf4a` (pushed; CI run 48196518423 passed, 172 tests)

Completed and evidence: P6A presentation requirements are recorded in [section 7 of the report specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md), with the eight sections mapped to existing components. The catalogue and UX inventory are updated, and HANDOFF has the entry and five questions for Codex.

Tests and actual results: documentation only; links checked.

Blockers and risks: P6A is not integrated yet; its contracts are uncommitted drafts pending owner review, so the requirements must be re-checked at integration.

Pending owner decisions:
- P6A acceptance and integration;
- the `develop` sync after P6A integration.

Next authorized action: await P7A-CL and P6A integration. No P7A, P6B or P7D implementation.

## 2026-12-09 P3: P6A presentation decisions applied
Date / agent / phase / branch / commit: 2026-12-09 / Claude Code / documentation only (not P7A) / `frontend/p7a-public-website` / base `87d41c2`, committed as `fbbbf4a` (pushed; CI run 48196518423 passed, 172 tests)

Completed and evidence: the owner's P6A presentation decisions are applied in [section 7 of the report specification](docs/design/REPORT_PROTOTYPE_SPECIFICATION.md): origin labels, completed versus failed status with proposed customer messages for the observed codes, F-number references, backend-supplied entity names, the eight sections and the three empty states, and the public sample rule. Checked against P6A as committed at `b527754` on `backend/p6a-ai-interpretation`. HANDOFF lists seven contract discrepancies for Codex.

Tests and actual results: documentation only; links checked.

Blockers and risks: the "P6A/P6B Frontend Integration Clarifications" entry named by the owner was not found. P6A is not on `develop`. No authorized display-name field exists yet, so P7D cannot show carrier and lane names without a P6B change.

Pending owner decisions:
- P6A integration, then the `develop` sync;
- confirmation of the customer status wording and section headings.

Next authorized action: await Codex's answers, P6A integration and P7A-CL. No P7A, P6B or P7D implementation.

## 2026-12-10 P3: data visuals on dashboard, report and opportunities
Date / agent / phase / branch / commit: 2026-12-10 / Claude Code / owner-requested prototype work (not P7A) / `frontend/p7a-public-website` / base `d35a452`, committed as `7bcc21f` (pushed; CI run 48568253958 passed, 172 tests)

Completed and evidence:
- Dependency-free HTML/CSS data visuals were added:
  - **Report:** charges-per-unit quartile strips, monthly columns, and carrier and lane share bars, generated by `gen_report.py`.
  - **Dashboard:** a "Latest analysis" card with a table toggle, a chart skeleton in the loading state, and evidence strength pips.
  - **Opportunities:** strength pips, and a per-shipment comparison in the Carrier B dialog.
- Only existing figures are used, every visual has a table, and nothing is stacked or summed.
- New components are catalogued. Details are in HANDOFF.

Tests and actual results:
- `pytest` locally: 110 passed, 62 errors. All 62 are the database tests; the local Postgres has no password configured.
- CI run 48568253958 on `7bcc21f` passed all 172 tests.
- The chart palette passes the dataviz validator.
- Browser checks at 1280, 768 and 375 px on all three pages pass: the viewport is not widened and there are no new console errors.
- Print was not verified.

Blockers and risks: the dashboard and opportunities pages still show pre-contract totals and annualized ranges (D-047), and the visuals do not use them.

Pending owner decisions: none for this work. The owner reviewed the visuals and authorized the commit and push.

Next authorized action: await P7A-CL. No P7A, P7B or P7D implementation.

## Session update template
Date / agent / phase / branch / commit:

Completed and evidence:

Tests and actual results:

Blockers and risks:

Pending owner decisions:

Next authorized action:

## P6B owner acceptance and integration gate

The Commercial Report Feature Freeze is active. Hosted Foundation CI passed on the integrated develop revision `c3a20d9a78baf8841cf7de40c429358e1e89486a`. [Integration verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059617199) The earlier owner-review entries record the preceding checkpoints. [Decision record](DECISIONS.md#p6b-final-owner-acceptance)

## P7A combined local verification

P7A backend integration passed 282 PostgreSQL-backed tests in 121.25 seconds on the combined branch. Claude’s public sample presentation and browser checks remain pending. [P7A integration report](docs/architecture/P7A_INTEGRATION_REPORT.md)

## P7A final evidence reconciliation

The verified published integration revision is `dc89638198546d025847474ebba3dd3f236ec5bb`. Real-route inspection still shows the pending sample page. The download returns the F7 bytes. The separately verified revision-3 candidate awaits recorded supplementary decisions. The reported Claude final revision and its browser sign-off have not been located. Historical checkpoint results above remain scoped to their respective revisions. [Final acceptance evidence and screenshots](docs/architecture/P7A_FINAL_ACCEPTANCE_REPORT.md)

## P6B numerical correction checkpoint

The integrated P6B freeze and its F7 artifact identities remain in effect. On the bounded local correction branch, presentation revision 3 passed 255 PostgreSQL tests in 136.46 seconds. The numerical portion of CR-03 is implemented. The remaining P7D visual work is deferred. The owner decision is whether to accept the corrected Dataset B pair and authorize publication. [Candidate evidence and comparison](docs/architecture/P6B_NUMERICAL_PRESENTATION_REPORT.md)

## Supplementary owner approval

F11–F13 approve Numerical Presentation Standard revision 3 and the corrected Dataset B pair. The public release source is `docs/samples/p6b-v2/B/`. The original F7 artifacts are retained under `docs/samples/p6b-v1/B/` for historical verification. Both feature freezes remain active. Earlier review gates above are historical.

## P7A final owner decisions and delivery

The owner approved F11–F13 and P7A-F1–F3 and authorized F4–F6 subject to combined regression, actual-route browser verification and hosted CI. Codex implemented the bounded public template and browser checks under the owner's explicit assignment. The historical F7 pair is retained in `docs/samples/p6b-v1/B/`. New public delivery uses `docs/samples/p6b-v2/B/`. Both feature freezes remain active. Production activation, indexing enablement and subsequent phases remain separate decisions.

## P7A final integration

P7A-F6 integrates verified branch revision `1f4f8da7a2ee0a2e272b8f6a194103e142b9fc64` into develop. The owner-approved corrected public sample passed the combined suite and actual-route browser verification. The separate numerical, frontend and F7 history is retained. [Combined hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49170007215)

## P7D backend Stage A

P7D backend implementation is on backend/p7d-report-integration from develop `27d49d43c19a486a61c7199292759c77a6046c85`. B-01–B-16, sealed presentation-1/revision 4, historical pdf-1 compatibility, pdf-2 and review-only synthetic candidates are documented in the [backend completion report](docs/architecture/P7D_BACKEND_COMPLETION_REPORT.md). Claude's Stage B consumes the [frontend integration handoff](docs/contracts/P7D_FRONTEND_INTEGRATION_HANDOFF.md). Both feature freezes and production gates remain in force. Final combined integration and owner acceptance are pending.
