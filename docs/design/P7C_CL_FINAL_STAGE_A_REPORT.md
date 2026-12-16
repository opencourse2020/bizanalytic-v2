# P7C-CL-FINAL Stage A report

**Prepared by:** Claude Code. **Date:** 2026-12-16. **Outcome:** Stage A is complete. The P7C frontend is synchronized with the P8A-inclusive develop branch and published as a verification checkpoint. It is ready for Codex's backend reconciliation.

This report replaces the waiting version committed in `f65599c`, which recorded that P8A was not yet on develop. Git history keeps that version.

## Repository and worktree

| Item | Value |
|---|---|
| Repository | `opencourse2020/bizanalytic-v2` |
| Worktree | `D:/django/bizanalytic-v2-frontend` |
| Branch | `frontend/p7c-data-ingestion` |
| Other worktrees | Not touched. This includes Codex's `D:/django/bizanalytic-v2-backend`. |

## Baseline SHAs

| Baseline | SHA |
|---|---|
| Original P7C starting develop | `1232c3033cdd60095daf9bd7dc1a78de80f099b7` |
| Original technical baseline | `a59b54c` |
| P7C checkpoint (preserved) | `948598627cddba66bcaa8d969ce2b6199587d6b0` |
| Governance documentation checkpoint | `f65599cf2be1bcac5d9a135aa8c7f762a2cf1509` |
| Verified develop merged | `ad4b4ebd134655e64ecc4aa9999956b1cb9c75fe` |
| Synchronization merge | `c11c15c5e329a57867e9c110938b4809270cf370` |
| Published head | `56c232a497066b01f4609977a0adf802c1264da8` (CI run 49834407960, success) |

## P8A closure evidence (WP2)

The check ran after `git fetch origin --prune` on 2026-12-16. P8A closure is **confirmed**.

| Requirement | Evidence |
|---|---|
| Develop head | `origin/develop` = `ad4b4ebd134655e64ecc4aa9999956b1cb9c75fe` (merge of PR #10, the P8A closeout docs) |
| P8A implementation | `d5c39f7d382bbcbc82b2c610aa94ea7726c8c4be`, the head of [PR #9](https://github.com/opencourse2020/bizanalytic-v2/pull/9). It was merged into `develop` at 14:45:52 UTC. |
| Technical integration merge | `82ec031e173599fddcea11b003c457a770e3a14d`. Both it and `d5c39f7` are ancestors of `origin/develop`. |
| Post-merge technical CI | [Run 49823696773](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49823696773). Push to develop, head `82ec031`, conclusion **success**. |
| Develop head CI | [Run 49825443564](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49825443564). Push to develop, head `ad4b4eb` (PR #10 merge), conclusion **success**. |
| Closeout PR | [PR #10](https://github.com/opencourse2020/bizanalytic-v2/pull/10), `codex/p8a-closeout` merged into `develop` at 14:54:02 UTC. |
| Owner decisions | `DECISIONS.md` sections "P8A commercial policy checkpoint" and "P8A final owner decisions · 2026-12-16" (P8A-A01–A12, P8A-D01–D15, P8A-G01–G10). |
| Production commerce | Disabled. `COMMERCE_SANDBOX` is off by default and only `local` or `test` can enable it, per `apps/commerce/services.enabled()` and the commercial contract. |
| Contracts read | `docs/architecture/P8A_CLOSEOUT_REPORT.md`, `docs/contracts/P8A_FRONTEND_HANDOFF.md`, `docs/contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md` (also present: `COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md`, `PAYMENT_AND_ENTITLEMENT_STATE_MACHINE.md`, `docs/product/P8A_OWNER_DECISIONS.md`) |
| Feature freezes | Both remain active. |

## Synchronization (WP3)

1. The uncommitted governance documents were preserved first, in local commit `f65599c` on top of the checkpoint `9485986`.
2. Verified develop `ad4b4eb` was merged with `git merge --no-ff`, which keeps the ancestry. Nothing was rebased, reset or force-pushed.
3. Four files conflicted. Each was resolved by keeping both sides:

| File | Resolution |
|---|---|
| `tests/browser_p7b.py` | P8A's commercial-sandbox steps are kept unchanged: offer, analysis start, diagnostic, delivery and report. Then comes P8A's return to the version page, and then the P7C-H10 click that opens the reprocess disclosure before submitting. The P7C-H10 charge-basis radio selector merged without a conflict. No assertion changed. |
| `DECISIONS.md` | The P8A sections stay where develop put them. The P7C section follows them. No record was changed. |
| `PROJECT_STATUS.md`, `HANDOFF.md` | The P7C entries sit above the P8A closure entries, newest first. No P8A text was changed. |

After the merge, the branch differs from develop only in frontend, test and documentation files. `git diff origin/develop HEAD -- apps config pyproject.toml uv.lock` is empty.

## P8A compatibility of the ingestion journey

- **Raw analytics navigation stays closed in commercial mode.** In commercial mode, P8A sets `app_features.analytics` to false, which closes raw analytical navigation. The P7C ready page links to `analytics:history` only when that flag is true, so commercial mode shows the existing explanatory fallback and no analysis link.
- **No commerce entry points.** The ready page never links to `analytics:start`, a commerce route, checkout, a price or a purchase.
- **Pinned by a new test.** `test_ready_page_respects_the_p8a_commercial_boundary` runs with commerce off and with commerce on. It asserts:
  - the analyses link appears only when commerce is off;
  - no `/commercial/` route, checkout, price or purchase text appears;
  - no analysis-start link appears.
- **Fallback copy is H05's to replace.** In commercial mode the fallback reads "Analysis isn't available for this workspace yet". Commercial customers do start an analysis through P8A's analysis-start and offer flow. Replacing this fallback with the authoritative eligibility flag and start URL is H05, a Stage B item. The current copy grants no access and bypasses nothing.
- **The P8A browser regression still fits P7C markup.** It reaches P7C's finalize and reprocess steps with the H10 selectors, and its own commerce steps don't depend on any P7C template.

## Local regression results (WP5)

The checks ran on the synchronized tree (synchronization merge plus the new compatibility test). The environment was isolated:

- **Database:** a disposable PostgreSQL 14 cluster on 127.0.0.1:55499, with run-specific databases.
- **Redis:** a throwaway `redis:7.4-alpine` container (`p7c-final-redis`, 127.0.0.1:56392), started from an image that was already local.
- **Storage:** private storage under pytest `tmp_path`.
- **Not used:** Codex's database credentials and the shared development Redis on 56379.

| Check | Result |
|---|---|
| `uv lock --check` | Resolved 43 packages, consistent. `uv sync --locked` added `stripe` 17.1.0 and its dependencies from the lock. |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 167 files already formatted |
| `manage.py check` | No issues |
| `makemigrations --check --dry-run` | No changes detected (P8A's six commerce migrations included) |
| Template compile (`templates/` and `apps/*/templates`) | 133 of 133 |
| Focused `tests/test_p7c_ingestion.py` | **28 passed** (26 P7C tests plus 2 commercial-boundary cases) |
| Full PostgreSQL suite | **470 passed** in 231.56 s (442 from develop plus 28 in the P7C file), including P8A's 20 commercial tests and the real-Redis worker test on the isolated broker |
| Redis/Celery worker smoke (`tests.worker_smoke.run`, local settings, isolated Redis) | "Redis worker postrun SUCCESS ok" |
| `tests/browser_p7b.py` (2 Playwright tests) | **Not run.** Playwright is not installed, and nothing was downloaded. |

**Disclosure about the first full-suite attempt.** It was started with the default `REDIS_PORT` and stopped once that was noticed. Before it stopped, `test_p5a_worker.py` may have published one task to a uniquely named throwaway queue on the shared development Redis at 56379. No other test uses a real broker. The reported run is the second one, which was fully isolated.

## Owner decision dispositions (WP4)

The full register is in `DECISIONS.md`, under "P7C owner decisions · P7C-CL-FINAL".

| Category | Items |
|---|---|
| Owner-approved | P7C-D1 to D5 and safeguards P7C-G01 to G05 |
| Implemented (frontend) | D1, D2, the H10 selectors, the existing fallbacks for H01, H03, H04, H05, H07 and H08, and the P8A boundary test |
| Deferred to P9 | H04, H07 |
| Retained unchanged | H06 |
| Pending backend (Codex) | H01, H02, H03, H05 and H08 context and rendering. H09 optimistic concurrency, the only feature-freeze exception. |
| Pending integration verification | H10 / G03 Playwright run. G04 hosted CI on the exact integration head and post-merge on develop. |

**Safeguard status after synchronization:**

| Safeguard | Status |
|---|---|
| G01 | Holding |
| G02 | Holding. The P8A code, migrations, tests, decisions and browser steps are all preserved. |
| G03 | Not met |
| G04 | Not met. CI on this feature branch is verification evidence, not CI on an integration head. |
| G05 | Holding |

## H10 status (WP6)

- Both P7C selector updates are preserved alongside all of P8A's browser-regression changes (see Synchronization above).
- Neither test has been executed. Codex owns the run, under G03: both tests, with no security controls disabled.

## Publication (WP7)

Publication was authorized under WP7 once P8A closure was confirmed and the local checks above passed. This report is part of the commit pushed to `origin/frontend/p7c-data-ingestion`, which is a new remote branch. No PR was created and nothing was merged. The published SHA and its hosted CI result are recorded in the follow-up documentation commit, so that a commit never cites its own SHA.

**Recorded evidence:** Published head `56c232a497066b01f4609977a0adf802c1264da8` on `origin/frontend/p7c-data-ingestion`. Hosted Foundation CI [run 49834407960](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49834407960) concluded **success** on that exact SHA (470 passed in 150.39 s, plus the Redis/Celery worker smoke). This is verification CI on a feature branch; it is not G04's integration-head CI.

## File manifest

The P7C content relative to develop is unchanged from checkpoint `9485986` (47 files) plus the following:

- `tests/test_p7c_ingestion.py`: the commercial-boundary test.
- `DECISIONS.md`: the P7C section.
- `PROJECT_STATUS.md` and `HANDOFF.md`: entries.
- `docs/design/P7C_CL_FINAL_STAGE_A_REPORT.md`: this report.

**Excluded and left untracked:** `.claude/`, `deck/`, `docs/design/preview/` and `docs/design/references/`. Scratch runners, environment helpers and local databases are outside the repository.

## Feature freezes and P8A preservation

- Both feature freezes hold.
- No analytics, optimization, opportunity, AI, report, billing, commerce, model, view, form, middleware, migration, setting, dependency or CI file differs from develop.
- Production commerce and external AI calls remain disabled.
- PR #7 and its history are untouched.
- Nothing was merged into develop or `main`, and nothing was deployed.

## Coordinated handoff to Codex

1. **Run H10 (G03).** Run both tests in `tests/browser_p7b.py` on this branch head, natively and without disabling security controls.
2. **Implement the approved backend items and publish the P7C backend contract with its exact SHA:**
   - H01: upload limits in context.
   - H02: a styled 413 for the view and the middleware, with status 413 unchanged.
   - H03: `retry_available`.
   - H05: analysis eligibility and an initiation URL that respects P8A's commercial flow (analysis start, then offer, then diagnostic or checkout). There must be no automatic launch and no allowance consumption without an explicit customer action.
   - H08: dataset-level latest-ready and needs-attention metadata.
   - H09: rotate the mapping revision on each accepted submit.
3. **Coordinate the integration head with Claude Code**, so that hosted CI runs on that exact head and again on develop after the merge (G04).

## Remaining blockers

- **Stage B:** needs Codex's accepted P7C backend contract and exact backend SHA.
- **Before integration:** H10/G03 and G04.

P7C-CL-FINAL STAGE A COMPLETE — P8A BASELINE SYNCHRONIZED, READY FOR BACKEND RECONCILIATION
