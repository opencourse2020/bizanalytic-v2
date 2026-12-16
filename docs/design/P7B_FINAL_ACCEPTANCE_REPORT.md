# P7B final acceptance report · Frontend reconciliation and customer workflow acceptance

Date: 2026-12-16. Author: Claude Code. Assignment: P7B-CL-FINAL. Branch: `integration/p7b-workspace-dashboard` (pushed fast-forward from a local tracking branch, so Codex's worktree was never touched).

All data in this report is synthetic. No real customer account, payment, paid API or outgoing email was used. No token, cookie or password appears in this report or in the screenshots.

## 1. Starting point

| | |
|---|---|
| Starting SHA | `c9ed0153be9d22eb6d9960968c11c3e4ce04fae7`, the merge of approved frontend `e5858ac` and backend `ecd63b1` on develop `bfeee7b` |
| Starting local result | 388 collected, 386 passed, 2 failed (exactly the two documented expectations in `tests/test_p7b_accounts.py`), on a disposable PostgreSQL 14 |
| Starting hosted CI | [run 49682771605](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49682771605): failure, caused by the same two tests |
| History kept | PR 7 was merged into `docs/p0-knowledge-extraction` at `b964b62`, not into `develop`. That record stays in `PROJECT_STATUS.md`, `HANDOFF.md` and `P7B_BACKEND_COMPLETION_REPORT.md`. This assignment does not alter it. |
| Integration report | `docs/architecture/P7B_INTEGRATION_REPORT.md` did not exist on `c9ed015`. While this work was in progress, Codex pushed docs-only commit `dd08088` adding it, plus header entries in `HANDOFF.md` and `PROJECT_STATUS.md`. This work is rebased onto `dd08088` (fast-forward, no force push). The two docs conflicts were resolved by keeping Codex's entries and placing this entry above them. Its reconciliation table is answered in sections 3 to 5. |

## 2. Owner authorization

P7B-CL-FINAL authorizes, under P7B-D1 to P7B-D12, P7B-F1 to P7B-F16 and the H0 to H5 backend:
- the controlled Git correction and the two test reconciliations;
- independent dashboard state rendering;
- actual-route and actual-browser customer workflow verification;
- a fast-forward push to `integration/p7b-workspace-dashboard` with hosted CI.

The assignment does not authorize a merge into `develop` or `main`, a pull request, or P7C.

## 3. The two test reconciliations

Neither test was deleted, skipped, marked xfail or weakened. Each now asserts more than before.

| Test | Old assertion | New assertion | Contract reference |
|---|---|---|---|
| `test_settings_shell_password_change_and_closure_pages` | No Datasets link on the settings page, because settings views supplied no workspace | The Datasets link and the analytics, reports and opportunities links are present as `href`s for an eligible owner | `WORKSPACE_DASHBOARD_CONTRACT.md` "Navigation and authority"; H5. The context processor now supplies the active workspace on account pages. |
| `test_workspace_dashboard_actual_route_is_neutral`, renamed `..._is_explicit_empty_state` | Neutral prompt; reports and opportunities links absent | `dashboard.datasets_total == 0`; "Upload your first freight dataset"; neutral copy absent; no "Data readiness"; upload, history and three tool links present; "No saved reports yet" and no unavailable notice; savings vocabulary absent | Contract "Frontend integration"; H1 (`app_features`). The adapter supplies an explicit empty dashboard. |

The absence cases the old assertions protected are now explicit tests rather than side effects:

| Case | Test |
|---|---|
| Production hides tool navigation and keeps Datasets; tool routes return 404 | `test_production_hides_tool_navigation_but_keeps_datasets` |
| Suspended workspace: no workspace link, detail 404 | `test_settings_without_an_accessible_workspace` |
| No workspace at all: no workspace link, every `app_features` flag off | `test_settings_without_an_accessible_workspace` |
| Staff boundary: no customer workspace in navigation | `test_staff_receive_no_customer_workspace_navigation` |
| Unauthorized access to another owner's workspace returns 404 | `test_other_workspace_is_not_disclosed` (existing) |
| Missing dashboard context renders the neutral fallback | `test_compatibility_and_shell_fallbacks`, `test_neutral_state_claims_nothing_about_contents` |
| Unavailable features hide their links | `test_navigation_hides_local_only_routes_without_capability`, s17 |

## 4. Affected files

All changes are templates, one stylesheet and tests. No Python application code, settings, URL, migration, dependency or CI file changed (section 12).

| File | Change |
|---|---|
| `templates/p4_workspaces/home.html` | Main column chosen from `attention`, then `pending`, then `ready`, then legacy `current`, then the empty or neutral state. A separate ready card is shown whenever `dashboard.ready` exists, even alongside attention or pending work. The reports card is shown when `app_features.reports` is on. |
| `templates/components/app/dashboard/processing.html` (new) | Background-processing status for `dashboard.pending`. It is not a task: no button asks the customer to act, and there is no percentage. |
| `templates/components/app/dashboard/reports.html` (new) | Latest report with its own dataset version and source-dataset link; earlier reports; empty and unavailable states kept apart. |
| `templates/components/app/dashboard/next_action.html` | A stale pending version (adapter `retry_available`) says validation is taking longer and offers "Retry validation"; otherwise "View progress". |
| `templates/components/app/dashboard/readiness.html` | Source-row fact ("Not available" when absent, never 0). With `show_actions`, a line explains the ready version stays available, plus "Analyse this version" (only when `analysis_available`) and "View ready version". |
| `templates/components/app/dataset_history.html` | "Latest: version N" with the latest version's state chip, and a neutral "Earlier ready version available" chip from `has_ready_version`. |
| `templates/components/app/nav_links.html` | "Analyses" link when `app_features.analytics` is on (H1). |
| `templates/429.html` | Codex's generic 429 restyled to the 404 convention. Status 429, `Retry-After`, headers and copy are unchanged. |
| `static/css/pages/app.css` | `.bz-next-action.is-info` and `.bz-latest-report`, using existing tokens only. |
| `tests/p7b_states.py`, `tests/test_p7b_dashboard.py`, `tests/test_p7b_accounts.py` | Fixture states moved to the contract shape; reconciliations and new cases. |
| `tests/test_p7b_final.py` (new) | 20 database-backed actual-route scenario tests, including a bounded-query check. |

## 5. Independent dashboard states

The templates only choose which backend slot to display. They contain no business rule.

| Slot | Rendering | Guarantee |
|---|---|---|
| `attention` | Next-step card with the P5A state copy and its existing route | Takes the main card when present |
| `pending` | "In progress · Checking your shipments", state chip, "View progress" | A status, not a task. No progress percentage. A stale pending version arrives as `attention` with `retry_available` (adapter rule) |
| `ready` | Data-readiness card | Always rendered when present, so a newer unfinished upload never hides the older ready version |
| `latest_report` / `reports` | Latest report with "Built from dataset version N" and a link to its own source dataset | No payment, entitlement, PDF or regeneration inference |
| `current` | Legacy next-action card | Used only when none of the three slots exists, so it never overrides them |
| Missing values | "Not available" | Never turned into 0. A real 0 is shown as 0 (s06 asserts `<dt>Excluded</dt><dd>0</dd>`) |

## 6. H0 to H5 verification (combined branch)

| Item | Evidence |
|---|---|
| H0 referrer and CSRF | Native browser POSTs succeeded with no 403 and no override (section 8). Private pages send `Referrer-Policy: same-origin`. Token URLs are handled by Codex's `protect_identity_links`; no token appeared in any address bar or page. |
| H1 feature navigation | Analyses, Reports and Opportunities appear only from `app_features`. The production test hides them and the routes return 404. |
| H2 / dashboard adapter | Attention, pending, ready and latest report rendered independently on real data (s01 to s20; browser accounts below). |
| H3 reports and notice | Empty ("No saved reports yet"), unavailable (fault-injected `OperationalError`, s16) and completed (s14, s15, browser) are distinct. |
| H4 settings messages | "Profile saved." and "Password changed." rendered as `role="status"` messages after native POSTs. |
| H5 dataset history and 429 | Each row shows the latest version plus the independent ready signal (s20, browser). A native POST over the limit returned the styled HTML 429. `Retry-After: 900` is asserted by `tests/test_p7b_adapter.py` and `tests/test_p4_identity.py`. |

## 7. Scenario matrix (20 required scenarios, plus s21)

Setup labels:
- **customer-created**: made through the real UI in the browser.
- **service-created**: made through the existing P5A, P5B and P6B services, as a customer would.
- **service + record**: made through those services, then a state field set directly, because eager validation cannot hold a version in that state.
- **fault**: a monkeypatched lookup failure.
- **fixture-only**: presentation-only context in `tests/p7b_states.py`, never used as functional evidence.

| # | Scenario | Test | Setup | Browser |
|---|---|---|---|---|
| s01 | Empty workspace | `test_s01_empty_workspace` | service-created | Avery; browser-registered account (customer-created) |
| s02 | Worksheet selection | `test_s02_worksheet_selection` | service-created | — |
| s03 | Mapping required | `test_s03_mapping_required` | service-created | Dana (November LTL) |
| s04 | Pending validation is a status | `test_s04_pending_validation_is_not_a_task` | service + record | Emery |
| s04b | Stale pending becomes attention with retry | `test_s04b_stale_pending_becomes_attention` | service + record | — |
| s05 | Blocking validation | `test_s05_blocking_validation` | service + record | — |
| s06 | Review without exclusions | `test_s06_review_without_exclusions` | service-created | Browser ingestion smoke (customer-created) |
| s07 | Review with exclusions | `test_s07_review_requires_exclusion_acceptance` | service-created | Blair |
| s08 | Failed, retry available | `test_s08_s09_failed_processing[retry]` | service + record | — |
| s09 | Failed, no retry | `test_s08_s09_failed_processing[no-retry]` | service + record | Finley ("Open version", no retry) |
| s10 | Ready dataset | `test_s10_ready_dataset` | service-created | Casey; browser smoke (customer-created) |
| s11 | Older ready plus newer unfinished | `test_s11_older_ready_plus_newer_unfinished` | service-created | Dana |
| s12 | Older ready plus pending | `test_s12_older_ready_plus_pending` | service + record | Emery |
| s13 | Multiple ready versions | `test_s13_multiple_ready_versions` | service-created | — |
| s14 / s15 | Report keeps its own dataset version | `test_s14_s15_reports_keep_their_own_version` | service-created | Dana |
| s16 | Report history unavailable | `test_s16_report_history_unavailable` | fault | — |
| s17 | Analytical features disabled | `test_s17_disabled_analytical_features` | service-created | — |
| s18 | Suspended workspace | `test_s18_suspended_workspace` | service + record | Gray: dashboard 404, settings without workspace links |
| s19 | Staff and unauthorized access | `test_staff_receive_no_customer_workspace_navigation`, `test_other_workspace_is_not_disclosed` | service-created | — |
| s20 | Dataset history latest plus ready | `test_s20_dataset_history_latest_and_ready` | service-created | Dana |
| s21 | Bounded queries: adding datasets adds no queries on the dashboard or dataset history (Codex's integration-report request) | `test_s21_rendered_pages_keep_query_counts_bounded` | service-created | — |

Fixture-only states (`tests/p7b_states.py`, 18 states) cover the same shapes for the template unit tests. They are not counted as route evidence.

## 8. Actual-browser results (native POSTs)

Environment:
- **Application:** the real application (real URLconf) on `127.0.0.1:8851`, settings `config.settings.local`, a disposable PostgreSQL 14 database `p7b_final` migrated fresh.
- **Services:** eager Celery and a console email backend.
- **Browser:** the Chromium-based Browser pane of the Claude desktop app.
- **Accounts:** seven synthetic accounts were created through services; one was registered through the browser.

Every POST below was the page's own form submission.

| Workflow | Result |
|---|---|
| Registration (375 px) | Check-email page |
| Verification resend, unknown email | Same generic check-email page |
| Email verification through the emailed link | Redirect to the clean session-bound `/account/verify/confirm/<uuid>/`; token in neither the URL nor the page; labelled password form; "Email verified" |
| Login | Empty-workspace dashboard with authorized navigation |
| Ingestion smoke | Upload (native multipart POST), "Queue validation" and "Finalize version" (native submit buttons) produced version 1 ready; the dashboard showed "Your dataset is ready". Mapping fields were set through the page script, then submitted natively. The test file was attached with a scripted `DataTransfer`, because the pane has no file chooser. |
| Profile update | "Profile saved." status message |
| Password change | `/account/password/changed/` with "Password changed." |
| Logout | Sidebar POST; `/workspace/` then redirects to login with `next` |
| Reset request and completion | Check-email; emailed link leads to the set-password form with no visible token; new password accepted |
| Account closure (disposable account) | A wrong password gave a focused `role="alert"` error summary and `aria-invalid`. The correct password led to "Closure requested"; the session ended; `/workspace/` redirects to login. |
| Authorized navigation | Overview, Datasets, Analyses, Reports, Opportunities, Account settings, Advisory. Suspended account: no workspace links and dashboard 404. |
| HTML 429 | The tenth reset POST inside the window returned the styled 429 page ("Too many requests", generic copy, homepage link). Response headers on private pages: `same-origin`, `no-store`, `noindex`, `nosniff`, `DENY`. |

In the browser, sign-in for the eight synthetic accounts was submitted through the page script, which filled the form and clicked its own submit button. This is still a native form POST with the page's CSRF token. No request was crafted by hand and no header was rewritten.

**Not run:** `tests/browser_p7b.py` (Codex's Playwright tests) was not run here. Playwright's browser binaries are not installed, and downloading them was not authorized in this session. Codex reported both browser tests passing on the combined tree.

## 9. No-override confirmation

- `P7B_HARNESS_REFERRER` was removed from the server environment and not used. The preview server (`serve.py`) was not used as functional evidence.
- No CSRF exemption, header rewriting, security setting change or browser security bypass was used.
- The CSRF middleware, the referrer policy, authentication, authorization, feature gates and token handling are unchanged.
- No real customer account was used.

## 10. Responsive and accessibility results

These are automated in-page checks plus manual keyboard checks in one Chromium engine. This is not a WCAG certification. No screen reader or other browser was tested.

| Check | Result |
|---|---|
| Horizontal overflow at 375, 768, 1280 and 1440 px | 0 px on 24 page and width pairs (dashboard, dataset list, dataset detail, settings, password change, closure). Each page was rendered in a frame of exactly that width. |
| Broken links | 18 unique internal links collected from those pages; none returned 4xx or 5xx |
| Text contrast (dashboard, mixed state) | 108 text elements computed against their backgrounds; 0 below AA |
| Structure | One `h1`, ordered headings, skip link to `main#main-content`, 2 labelled `nav`s, no duplicate IDs, no unlabelled input, no image without `alt`, decorative SVGs hidden |
| Keyboard and focus | Skip link first; two-ring focus indicator (white plus blue); the mobile menu opens with Enter and closes with Escape, returning focus to its summary |
| Error summaries and status messages | Closure error summary focused, `role="alert"`, field `aria-invalid`; success messages are `role="status"` |
| Destructive confirmation | Closure explains the consequences and needs the current password; the danger button is separate from Cancel |
| Colour-independent states | State chips carry text and icons; the pending dot is decorative next to text |
| Reduced motion | Global `prefers-reduced-motion` rule in `base.css`; the pending dot animation is off under reduced motion (`app.css`). Verified by inspection, not by emulation. |
| No JavaScript | Pages rendered in a sandboxed frame without scripts at 375 px: content present, the mobile menu opens (native `details`), POST forms present, no overflow |
| Console | No JavaScript errors from the application. The only entries were the expected 403 and 404 resource responses from the suspended-account checks. |
| `noindex` | `X-Robots-Tag: noindex` and the robots meta tag on private pages |

An automated axe or Lighthouse run was not available (not installed) and is not claimed.

## 11. Screenshot inventory

Path: `docs/design/screenshots/p7b-final/`. Every screenshot is from the actual route with actual backend context on the real application (no override, no preview route). The viewport is the emulated width.

| # | File | Route | Viewport | Account and setup | State |
|---|---|---|---|---|---|
| 1 | `01-route-empty-workspace-1440.jpg` | `/workspace/` | 1440 | Avery, service-created | Desktop empty |
| 2 | `02-route-empty-workspace-375.jpg` | `/workspace/` | 375 | Browser-registered, customer-created | Mobile empty |
| 3 | `03-route-attention-review-exclusions-1440.jpg` | `/workspace/` | 1440 | Blair, service-created | Attention: review exclusions |
| 4 | `04-route-ready-1440.jpg` | `/workspace/` | 1440 | Casey, service-created | Ready |
| 5 | `05-route-mixed-attention-and-older-ready-1440.jpg` | `/workspace/` | 1440 | Dana, service-created | Newer upload needs mapping plus older ready version |
| 6 | `06-route-latest-report-and-recent-datasets-1440.jpg` | `/workspace/` (scrolled) | 1440 | Dana, service-created | Completed report with its own version |
| 7 | `07-route-dataset-history-latest-and-ready-1440.jpg` | `/workspace/4/datasets/` | 1440 | Dana, service-created | Latest version plus earlier ready version |
| 8 | `08-route-settings-profile-saved-1440.jpg` | `/account/settings/` | 1440 | Browser-registered, customer-created | After profile save |
| 9 | `09-route-settings-375.jpg` | `/account/settings/` | 375 | Browser-registered, customer-created | Mobile settings |
| 10 | `10-route-login-375.jpg` | `/account/login/` | 375 | Signed out | Mobile login |
| 11 | `11-route-ready-plus-waiting-validation-1440.jpg` | `/workspace/` | 1440 | Emery, service + record | Pending status plus ready version |
| 12 | `12-route-html-429-1280.jpg` | `/account/password/reset/` | 1280 | Signed out | HTML 429 |

## 12. Regression results

Run locally on a disposable PostgreSQL 14 cluster (port 55499, synthetic data), CPython 3.13.18, `uv run --locked`.

| Check | Result |
|---|---|
| `uv lock --check` | Passed |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 154 files already formatted |
| `manage.py check` | No issues |
| `makemigrations --check --dry-run` | No changes detected |
| `migrate --check` | Exit 0 |
| Template compile | 86 compiled, 0 failed (every `.html` under `templates/`; Codex's count of 116 also includes `apps/*/templates`) |
| Focused P7B (`test_p7b_accounts`, `test_p7b_dashboard`, `test_p7b_final`) | 84 collected, 84 passed, 0 failed, 0 skipped (16.9 s) |
| Adapter and identity (`test_p7b_adapter`, `test_p4_identity`, `test_p5a_workflow`) | 51 collected, 51 passed, 0 failed, 0 skipped (36.4 s) |
| Full PostgreSQL suite | **422 collected, 422 passed, 0 failed, 0 skipped, 0 xfailed** (144.7 s). The previous baseline was 388 collected with 2 failures; the 34 new tests come from the reconciled and added P7B tests. |
| Browser tests (`tests/browser_p7b.py`) | Not run (section 8) |
| Final browser matrix | Section 8 and section 10 |

All results in this table are from the tree rebased onto `dd08088`. Feature freeze: `git diff c9ed015 -- apps config pyproject.toml uv.lock .github manage.py` is empty, and so is the same diff from `dd08088`. There is no change to:
- metric definitions, optimization maths or opportunity rules;
- AI interpretation, report calculations or numerical semantics;
- immutable evidence or the public sample;
- pricing, payment or entitlement policy;
- backend security policy.

No backend defect was found that needed reporting to Codex.

## 13. Limitations

- `tests/browser_p7b.py` was not re-run here (no Playwright binaries; no download authorized).
- One browser engine only. No screen reader, Safari or Firefox testing. No automated axe or Lighthouse run.
- The browser ingestion smoke attached its file through a scripted `DataTransfer` and set mapping selects through the page script. The submissions themselves were native.
- Pending, blocked and failed states can't be produced by clicking under eager validation. They use the "service + record" method, the same as Codex's adapter tests.
- The analysis-to-report path in the browser used a report created through services (Dana); no report was generated by clicking.
- On minimal synthetic data the readiness card lists many "Not supported by this data" capabilities. That is correct backend output, but long. A collapsed presentation could be a later design proposal; it was not changed here.

## 14. Final Git status

Implementation commit `ae8f3da5416dfe2e440900f3e72da4cfed54e396` is on `integration/p7b-workspace-dashboard`, fast-forward from Codex's `dd08088`. This report's CI evidence was then added in a docs-only follow-up commit on the same branch; that commit's SHA and its CI run are in the delivery message, because a commit cannot contain its own SHA. Committed: the files in section 4, this report, the updated P7B report, component catalog, project status and handoff, and the 12 screenshots. Not committed:
- `.claude/`, `deck/`, `docs/design/preview/*.html`, `docs/design/preview/static/` and `docs/design/references/`;
- scratch files, credentials, environment files, database files and browser profiles.

## 15. Hosted CI evidence

| SHA | Run | Result |
|---|---|---|
| `c9ed015` (start) | [49682771605](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49682771605) | Failure: 386 passed, 2 known failures |
| `ae8f3da` (this implementation) | [49687207841](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49687207841) | **Success**, Foundation workflow `verify` job: `422 passed in 96.55s`, every step successful |

The docs-only follow-up commit's run is reported in the delivery message.
