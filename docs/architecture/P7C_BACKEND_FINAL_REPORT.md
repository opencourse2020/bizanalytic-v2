# P7C backend final report · Stage A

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

`uv lock --check`, Ruff check/format, Django system and migration checks, Django template compilation and `uv run --locked --env-file .env pytest -q --tb=line` are the full local checks. Backend checkout compiled 119 templates. The combined-branch publication record below will identify the full-suite result and immutable revisions once available.

The implementation manifest covers ingestion services, views and upload middleware, the app-level upload fallback and standalone 413 template, the shared dashboard predicate, the real-worker regression, `tests/test_p7c_backend.py`, and the ingestion contract and handoff. The combined branch also replaces Claude's obsolete literal plain-text 413 expectation with the approved HTML contract; all other frontend work belongs to its existing history.

[Authoritative frontend contract](../contracts/P7C_FINAL_FRONTEND_HANDOFF.md) · [Ingestion contract](../contracts/INGESTION_CONTRACT.md). Claude must reconcile the project-level templates, polling and browser assertions on `integration/p7c-ingestion` and return the exact published SHA and Stage B completion report. Keep P7C open until the exact reconciled local, browser, hosted and post-merge gates pass. P9/P10 retain capacity, proxy, production headers and accessibility audits.
