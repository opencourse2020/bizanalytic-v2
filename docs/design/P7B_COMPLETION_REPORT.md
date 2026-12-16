# P7B completion report · Customer accounts, workspace and dashboard

Date: 2026-12-13, updated 2026-12-16. Author: Claude Code. Assignment: P7B-CL, then P7B-CL-CHECKPOINT, then P7B-CL-FINAL. Status: **final acceptance evidence submitted for owner approval** (see section 0a). The checkpoint status below is kept as history.

## 0a. Final acceptance update (P7B-CL-FINAL, 2026-12-16)

- Starting point: combined branch `integration/p7b-workspace-dashboard` at `c9ed015` (frontend `e5858ac` plus backend `ecd63b1` on develop `bfeee7b`). It had 386 of 388 tests passing locally and a failing hosted CI run, [49682771605](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49682771605), caused by the two documented expectations in `tests/test_p7b_accounts.py`.
- Both expectations were reconciled to the dashboard contract without deleting, skipping or weakening them. The absence cases they used to cover became separate tests: production, suspended, no workspace, staff, and unauthorized access.
- The dashboard now renders `attention`, `pending`, `ready` and `latest_report` independently:
  - a newer unfinished upload never hides an older ready version;
  - pending work is a status, not a task;
  - the latest report names its own dataset version.
  The two adjustments listed in section 0 (P7B-D5, P7B-D7) are done.
- H0 is resolved on the combined branch by Codex's backend: native browser POSTs succeed with no override.
- Evidence, the 20-scenario matrix, browser results, screenshots and regression counts: [P7B final acceptance report](P7B_FINAL_ACCEPTANCE_REPORT.md).
- History kept: PR 7 merged into `docs/p0-knowledge-extraction` at `b964b62`, not `develop`; the two failures above are resolved by this assignment.

### Checkpoint status (historical)

Status at P7B-CL-CHECKPOINT: **P7B FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING.**

## 0. Checkpoint update (P7B-CL-CHECKPOINT)

- The owner approved P7B-D1 to P7B-D12 ([DECISIONS.md](../../DECISIONS.md)). This is conditional frontend acceptance; P7B stays open until backend integration and combined CI pass (P7B-D12).
- Claude publishes `frontend/p7b-accounts-dashboard` for hosted CI (P7B-D10). Nothing is merged into `develop` or `main`. The published commit and the CI run are recorded in the checkpoint delivery message and in `HANDOFF.md` once known.
- The frontend implementation is unchanged at this checkpoint. Only documentation was added: the decisions, the status entries, and the consumed-context and extension tables in the [backend handoff](P7B_BACKEND_HANDOFF.md).
- **H0 remains open and blocking.** The 357 local tests use the Django test client, which sends no `Origin`; they are not evidence that browser form submissions work without the review override. P7B-D11 requires real-`Origin` regression tests and a browser re-check with the override off.
- **P7B-CL-FINAL adjustments already identified (no redesign):** `home.html` include arguments for `dashboard.attention` / `dashboard.ready` (P7B-D5), and the state chip in `dataset_history.html` for `dataset.latest_version` (P7B-D7).
- Section 1 below describes the state before publication. Section 6 lists the questions the owner has now answered.

## 1. Status, reported separately

| | |
|---|---|
| Local | Complete in the working tree of `frontend/p7b-accounts-dashboard`. |
| Committed | Not at P7B-CL; committed at P7B-CL-CHECKPOINT under P7B-D10. |
| Published | Not at P7B-CL; pushed at P7B-CL-CHECKPOINT under P7B-D10. |
| Integrated | No. Nothing is merged into `develop` or `main`. |
| Branch base | `frontend/p7b-accounts-dashboard` was created from verified `origin/develop` `bfeee7b` (P7A, numerical revision 3 and the corrected public sample; hosted CI runs 49170454889 and 49170932154 show 307 passed). |
| Untouched | Codex's worktree, environment files and credentials. Python views, forms, models, settings, URLs, migrations, dependencies and CI. The frozen analytical and report engines. Untracked design references, `deck/`, previews and `.claude/` are preserved. |

## 2. What was built

All production templates override app templates through `templates/`. P7B needs no Python change.

| Area | Files |
|---|---|
| Layouts | `templates/layouts/identity.html` (signed out) and `templates/layouts/app.html` (authenticated shell) |
| Account lifecycle | `templates/p4_accounts/` (`form.html` and `notice.html` dispatch on `url_name`; `login.html`, `verify.html`, `reset_confirm.html`, `settings.html`, `base.html` fallback) and `templates/accounts/` (register, resend, reset request, generic form, notices, password change, password changed, closure) |
| Shell components | `templates/components/app/`: navigation, account menu, logout form, messages, form field, error summary, state chip, pager |
| Dashboard | `templates/p4_workspaces/home.html` and `templates/components/app/dashboard/` (getting started, next action, readiness, side) |
| History | `components/app/{dataset,version,report}_history.html`; overrides `p5a_ingestion/history.html`, `p5a_ingestion/dataset.html`, `p6b/history.html` |
| Styles / behaviour | `static/css/pages/app.css` (new); `static/js/app.js`: error-summary focus and `details[data-bz-menu]` (Escape, click-outside, one open at a time) |
| Prototype cleanup | `dashboard/dashboard_prototype.html`: "$118K–$156K" and "est. annualized" removed (D-047); marked as superseded |
| Tests | `tests/test_p7b_accounts.py` (actual routes, PostgreSQL), `tests/test_p7b_dashboard.py` (fixture states), `tests/p7b_states.py` (synthetic context), `tests/p7b_urls.py` (review URLconf) |
| Review tool | `docs/design/tools/p7b_preview/serve.py` |
| Docs | this report; [P7B_BACKEND_HANDOFF.md](P7B_BACKEND_HANDOFF.md); [COMPONENT_CATALOG.md](COMPONENT_CATALOG.md) P7B section; `PROJECT_STATUS.md`; `HANDOFF.md` |
| Evidence | `docs/design/screenshots/p7b/` (19 JPEGs, `route-` = actual route, `preview-` = fixture) |

Out of scope and untouched: the P5A upload, mapping and version pages (P7C), report and opportunity detail pages (P7D), and commercial navigation (P8A).

### Design choices

- **Dashboard order follows decision value.** The page goes: next action, current dataset readiness, recent datasets, saved reports, opportunities (only when authorised), advisory. It has no KPI tiles, savings figures, invented activity or summed opportunity values.
- **The actual route renders an honest neutral state.** The P4 view supplies only `workspace`, so the page offers "Upload freight data" and "View your datasets" and claims nothing about either. States A–E render as soon as the H2/H3 context exists.
- **Navigation uses only real named routes.** Reports and Opportunities stay hidden, because those routes return 404 outside local and test and templates cannot see the environment (H1). There is no commercial or purchase link before P8A.
- **Identity copy is generic.** No screen says whether an address has an account. Verify and reset failures share one message. Closure links to the homepage, not to sign-in.

## 3. Tests

| Check | Result |
|---|---|
| `uv lock --check` | Pass (38 packages) |
| `ruff check .` / `ruff format --check .` | Pass / 149 files formatted |
| `manage.py check` | No issues |
| `makemigrations --check --dry-run` | No changes |
| Template compile | 83 templates, 0 errors |
| P7B tests | 50 passed: 16 actual-route on PostgreSQL, 34 fixture-rendered |
| Existing accounts, workspace, ingestion, reports and public suites | 100 passed in a targeted run; also included in the full run below |
| Full suite, PostgreSQL | **357 passed** in 140 s (307 baseline + 50 P7B), 0 failed, 0 errors |

PostgreSQL used: a disposable PostgreSQL 14 cluster created for this session under the scratch directory (127.0.0.1:55499, trust auth, database `p7b_dev`). The `postgresql-x64-14` service and port 55432 were not touched. Codex's credentials were not used. CI uses PostgreSQL 17, so hosted CI remains the authoritative run. Before any change, the baseline on the same cluster was 307 passed.

## 4. Browser verification

The in-app Chromium ran against `serve.py` (`config.settings.local`, the disposable database, eager Celery, console email). The accounts were synthetic: `p7b.review@`, `p7b.new@` and `p7b.signup@example.invalid`. Datasets came from the repository's synthetic fixtures. No email was sent and no paid API was called.

### Actual routes and views

| Flow | Result |
|---|---|
| 10 signed-out pages (register, login, resend, reset, check-email, verified, reset-complete, closed, verify, invalid reset) | Rechecked while signed out, with `.bz-identity` asserted in each render. One `h1`; `main#main-content`; `noindex`; no duplicate IDs; no unlabelled controls; CSRF on every POST form; no GET logout link. |
| 7 authenticated pages (overview, workspace detail, datasets, dataset detail, settings, password change, close) | Same checks pass. The only unlabelled input flagged was the `hidden`, `aria-hidden` username helper for password managers on password change and close, which is outside the accessibility tree. `aria-current` is correct (page versus section). No banned commercial strings. |
| Sign-in error (H0 override) | Generic summary, focused on load; email kept; `next` kept; password not echoed |
| Sign-in success (H0 override) | Redirected to `next`; dashboard neutral state |
| Registration errors, 375 px (H0 override) | Summary focused and linked; `aria-invalid` on both password fields; no echo |
| Registration success, then check email, then verify (H0 override) | Generic notice. The token never appears in the page, and the verify page has no external links. Valid password leads to "Email verified". Reusing the link gives a generic 400 with a resend link. |
| Profile save (H0 override) | Saved; the account menu shows the new name; no success message (H4) |
| Sign-out from the account menu (H0 override) | POST, then sign-in page; `/workspace/` then requires sign-in |
| Password reset with a valid link (H0 override, `p7b.new`) | Generic check-email notice. The link swaps the token for `/set-password/`, and the token is not in the page. The two fields are labelled with `new-password`. Submitting leads to "Password reset" with a sign-in action. Also covered by `test_valid_reset_link_renders_labelled_new_password_form`. |
| Empty workspace (`p7b.new`) | `/workspace/` shows the neutral next step (it cannot yet tell the workspace is empty; H2). Datasets shows "No datasets yet" with one upload CTA. |
| Closure (H0 override, disposable `p7b.signup` account) | "Closure requested" outside the shell, with only a homepage link; the session ends |
| Without the override | Sign-in, password-reset request and sign-out from `/workspace/` all returned 403, and the session stayed active (H0). The header is `no-referrer` on the account, workspace, dataset and upload pages. |
| Not walked in the browser | Password-change submission and the resend-verification POST (covered by tests: `test_profile_save_and_password_change_complete` and the P4 suite). P5A upload and mapping POSTs are P7C scope; under H0 they are inferred to fail. |
| Workspace isolation | Another customer's workspace and dataset history return 404 (test) |

### Layout, keyboard, motion and no-JS (actual routes and fixtures)

- **Overflow:** 26 pages × 4 widths (375, 768, 1280 and 1440 px) gave 104 renders with no horizontal overflow and no element past the viewport. The 10 identity pages were re-measured while signed out (40 renders, all with the identity layout). The pages were rendered in same-origin `srcdoc` iframes, because the real pages are `X-Frame-Options: DENY`. Stylesheet application was confirmed: at 375 px the sidebar is `none` and the menu shows, at 1280 px the reverse.
- **Keyboard:** the first Tab reaches the skip link and the second the Menu button. Enter opens the menu, which lists Overview (current), Datasets, Account settings, Advisory services and Sign out. Escape closes it and returns focus to the button.
- **No-JS:** in a sandboxed iframe with scripts blocked, both `<details>` menus open natively, the mobile links become visible, and all three sign-out forms are POST.
- **Reduced motion:** every motion in `app.css` (`.bz-pending-dot`) has a `prefers-reduced-motion: reduce` guard, and `base.css` carries the global guard.
- **Console:** no errors on clean page loads, including the public homepage (which shares `app.js`). Errors captured earlier came from the 403 probe, the fixture link check, the sandbox test and the intentional reuse of a verification link.
- **Links:** every real-route link resolves. The only 404s are fixture links to the synthetic workspace 7, which does not exist in the review database (preview only).
- **Public and private separation:** identity pages use the identity layout with no shell, app pages use the shell, and the public layout is unchanged.

### Preview and fixture only

`/p7b-preview/dashboard/<state>/` renders the production template with `tests/p7b_states.py` for the 12 states (new, neutral, select-sheet, mapping, pending, review-exclusions, review-blocked, review-clean, failed, ready, reports, unavailable). These prove presentation only. They are not evidence that the backend supplies the context.

## 5. Backend dependencies

These are listed in [P7B_BACKEND_HANDOFF.md](P7B_BACKEND_HANDOFF.md):

- **H0, blocking for production use:** the P4 no-referrer header (`private_page`, also used by the workspace and ingestion views) causes CSRF 403s on every browser form POST there. Users cannot sign in, sign out, upload or map. This defect predates P7B, and P7B does not cause it.
- **H1:** `app_features`.
- **H2:** the `dashboard` / `dashboard.current` context.
- **H3:** dashboard reports and notices.
- **H4:** settings success message.
- **H5:** smaller proposals.

## 6. Owner decisions requested (answered by P7B-D1 to P7B-D12)

1. **H0 (first priority):** approve a fix by Codex in `private_page`, which is shared by accounts, workspaces and ingestion. Proposed: `Referrer-Policy: same-origin`, plus an `Origin: null` regression test. Until it lands, no browser user can sign in, sign out or upload.
2. **H1–H3:** approve the proposed dashboard and capability context as the P7B backend adapter, or defer it. Until then the actual dashboard stays neutral.
3. Whether the obsolete figures in the P3 dashboard prototype should go further (retire the prototype) or stay removed as done here. The opportunity-list prototype is left for P7D.
4. Authorisation to commit and publish `frontend/p7b-accounts-dashboard` for hosted CI.
5. Whether `.claude/launch.json` should stay local. It is not committed.

## 7. Limits

- The browser checks were automated in one engine (Chromium). There was no screen reader, no other browser, and no manual zoom to 400%.
- The local PostgreSQL is version 14; CI uses 17.
- Screenshots come from the browser pane at reduced scale. A 1440 px viewport is stored at 800×500; a 375 px viewport at 328–525 px wide.
- WCAG 2.2 AA is a target, not a certification.
