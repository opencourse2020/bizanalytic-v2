# P7C backend final report · Stage A

## Stage B acceptance and closure

The owner-authorized backend was integrated with Claude's reconciled frontend in PR #11. The final verification covers 486 PostgreSQL tests, the non-eager worker, the shared H10 suite and supplemental browser journeys. The Stage A record below preserves the evidence available at that checkpoint. [Combined verification](P7C_FINAL_INTEGRATION_REPORT.md) · [Technical integration and closure](P7C_CLOSEOUT_REPORT.md)

## Baselines and authority

Repository `opencourse2020/bizanalytic-v2`. Dedicated Codex worktree `C:/Users/akaab/.codex/worktrees/p7c-ingestion-final/bizanalytic-v2`. Branch `backend/p7c-ingestion-final` starts at the P8A-inclusive develop head `ad4b4ebd134655e64ecc4aa9999956b1cb9c75fe`. P8A technical integration `82ec031e173599fddcea11b003c457a770e3a14d` and its documentation closeout each passed the PostgreSQL suite (442 tests) and worker smoke. Claude's synchronized frontend `33abb8b41513b50fa747ff7d209fc413fd13c043` includes this develop revision. [P8A integrated CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49823696773) · [P8A closeout CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49825443564) · [Frontend baseline CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49835227270)

P7C-D1 accepts the ingestion UX. D2 accepts radio cards, reprocess disclosure and coordinated selectors. D3 approves optimistic concurrency, D4 approves H01/02/03/05/08 and D5 authorizes controlled publication and gated integration. G01 maintains both freezes with H09 as the sole transition exception. G02 preserves P8A and PR #7. G03 requires both real-browser regressions with native security. G04 requires successful exact-head and post-merge CI for integration. G05 keeps production commerce disabled and excludes main and deployment. The synchronized frontend carries the approved decision register.

## Findings against the parent and disposition

| Item | Observed parent behavior | Stage A disposition |
|---|---|---|
| H01 | File handler and parser read `parsing.limit`; upload templates received no limit values. | Both uploads receive four values from the enforcement settings. Backend fallback renders overrides. |
| H02 | Multipart stop flag and early request-length rejection returned plain text. | Both return dedicated 413 HTML. Early rejection performs zero database queries; authorized file rejection returns to the precise form. Proxy-generated errors remain P9/P10. |
| H03 | Retry POST enforced failed or stale mapped work under lock; version context lacked its boolean. | All version render paths call existing `retry_available`. Claude must refresh eligibility even without a state change. |
| H04 | Choice labels belong to existing mapping forms. | Deferred to P9. |
| H05 | Existing start GET prepares an owned, eligible version in local/test. POST requires confirmation. Commercial results use the P8A offer/delivery flow. | Exact-version preparation URL or null; destination enforces access independently. No side effects on GET. |
| H06 | Stale version rendering constructs current forms, discarding the submitted answers. | Retained; existing saved mapping can initialize a new form, shipper attestation requires a fresh confirmation. |
| H07 | Existing capability identifiers are persisted. | Vocabulary refinement deferred to P9. |
| H08 | Descending version history was paginated by 25; detail lacked dataset-wide tags. P7B dashboard already distinguished waiting from actionable pending. | Scoped aggregate over complete history, annotated page and shared actionability predicate. No history hydration. |
| H09 | Inspection/sheet changes rotated the token. Mapping acquired a version row lock but retained the token across accepted submissions. A stale form could overwrite a newer reviewable mapping. | Accepted mapping now rotates revision within the locked transaction. No schema or data migration. |
| H10 | Claude's handoff provided updated selectors. | Shared browser suite must pass on the reconciled Stage B revision; Stage A evidence is identified separately below. |

## Transaction and authorization

`submit_mapping` re-reads the authorized version with PostgreSQL `SELECT FOR UPDATE OF self`. After comparing the submitted token, checking the allowed state, mapping validity and dataset currency, it rotates the opaque revision and stores the snapshot, fresh job UUID and pending state in the same transaction. Queue publication runs on commit. Rollback restores the old snapshot/token and cancels that callback. The unlocked view check only rejects known stale forms; every accepted write goes through the locked service. An intervening conflict reloads authoritative state before rendering 409. The worker validates the pending state and exact job under its own row lock. Finalization retains its separate review token. Existing unfinished versions can submit their existing token once; no READY rows are rewritten.

Independent PostgreSQL connections and a barrier before row-lock acquisition produced one 302 and one 409 for competing valid financial confirmations. The winner's option, revision and job matched the single on-commit publication. Rejection, rollback, legitimate remap and superseded worker results were also checked. A non-eager Celery solo worker consumed the accepted task from a unique loopback Redis queue and persisted two accepted synthetic shipments in review. A stale replay returned a transition error, preserving the one publication and the original job.

The version and preparation views require authorized workspace membership. Staging/production expose no initiation URL. In the isolated commercial sandbox a confirmed analytical run can lead to the offer; rendering a version or following preparation GET alone creates no purchase, delivery, diagnostic use or analytical run. The USD 49 pilot price, one lifetime diagnostic per workspace, provisional 12-month access from purchase, deferred expiry/retention enforcement and unverified merchant status retain the P8A dispositions. Both freezes remain active. No external payment/AI requests or production activation are part of this change.

## Verification and handoff

CPython 3.13.18, uv 0.13.13, dedicated virtual environment and loopback PostgreSQL/Redis. The focused ingestion, workspace authorization and commercial regression invocation passed 65 tests. The separate concurrency, contract and non-eager worker invocation passed 8. Dataset detail required 8 SQL queries for one version and 8 for 29 on the backend baseline, including authentication and rendering. Tests cover latest-ready on another page, page-independent attention and multiple ready versions.

`uv lock --check`, Ruff check/format, Django system and migration checks, Django template compilation and `uv run --locked --env-file .env pytest -q --tb=line` are the full local checks. Backend checkout compiled 119 templates. The publication record below identifies the local and hosted results.

The implementation manifest covers ingestion services, views and upload middleware, the app-level upload fallback and standalone 413 template, the shared dashboard predicate, the real-worker regression, `tests/test_p7c_backend.py`, and the ingestion contract and handoff. The combined branch also replaces Claude's obsolete literal plain-text 413 expectation with the approved HTML contract; all other frontend work belongs to its existing history.

[Authoritative frontend contract](../contracts/P7C_FINAL_FRONTEND_HANDOFF.md) · [Ingestion contract](../contracts/INGESTION_CONTRACT.md). Claude must reconcile the project-level templates, polling and browser assertions on `integration/p7c-ingestion` and return the exact published SHA and Stage B completion report. Keep P7C open until the exact reconciled local, browser, hosted and post-merge gates pass. P9/P10 retain capacity, proxy, production headers and accessibility audits.

## Published Stage A revisions and verification

| Revision | Verification |
|---|---|
| Backend `62e9b4c0efab38ac3488f6fbfc8b9bc03322d634` | Full local suite 449 passed in 215.95 s. Hosted Foundation passed 449 in 101.39 s and passed the Redis/Celery worker smoke. [Backend run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49922016541) |
| Combined technical merge `71c4fc5710f100ce3c2c78be9cef314ac0613552` on `integration/p7c-ingestion` | Merges backend and Claude's `33abb8b` by ancestry. The merge was conflict-free. Deliberately reconciled the H02 test to require HTML, HTTP 413, the correct retry link and exclusion of submitted values. [Combined technical run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49922414069) |

Combined verification on the technical merge:

- Locked dependencies, Ruff lint/format, Django system checks, migration consistency and applied migrations passed. All 134 templates compiled.
- Full PostgreSQL suite passed all 477 tests locally in 218.32 s and on hosted Linux in 153.34 s. Foundation also passed the Redis/Celery worker smoke. The 477 comprise the 442-test develop baseline, 28 frontend tests and 7 new backend tests.
- `uv run --locked --env-file .env --with playwright==1.66.0 python -m pytest -q -s tests/browser_p7b.py --tb=short`: both passed in 24.65 s in a separate loopback PostgreSQL test database. Chromium 158.0.8127.108 exercised real native forms, charge-basis radios, reprocess disclosure, XLSX, and P8A's confirmed diagnostic flow. Firefox 162.0 verified the same-origin HTTPS POST using the harness's disposable trust setup. No referrer override. The deliberate queue failure in the Chromium workflow exercises retry; actual non-eager worker evidence is separate.
- The query-count probe on combined templates again measured 8 queries for 1 and 29 versions. Combined object histories include the P8A closeout, both feature branches and the existing PR #7 history remains untouched. A scoped diff from develop showed no settings, dependency lock, analytics, commerce, optimization, opportunity, AI, report or sample change.
- No P7C PR or merge into develop at this checkpoint. Subsequent documentation-only handoff revisions leave the technical merge intact. The delivery message supplies the exact final published handoff SHA and its hosted run to avoid a self-referential commit.

P7C-C-FINAL STAGE A COMPLETE — BACKEND CONTRACT READY FOR CLAUDE
