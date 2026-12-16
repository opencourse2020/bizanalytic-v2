# P7B combined integration and Claude handoff · 2026-12-16

**P7B COMBINED INTEGRATION PUBLISHED — FRONTEND RECONCILIATION PENDING**

The owner approved P7B-D1–D12 and P7B-F1–F16. F15 permits an intermediate checkpoint with the two identified frontend mismatches. Final acceptance and promotion to develop require updated frontend tests, browser acceptance, successful combined CI and owner authorization.

## Git reconciliation

| Revision | Evidence |
|---|---|
| Verified origin/develop | `bfeee7b7dd47e6fad097cd6b819777b184b7aa7b` · [307 passed](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49170454889) |
| Approved frontend | `e5858ac82b4d09a3b41869bd65affb4da0686cc4` · [357 passed](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49183010777) |
| Historical docs/p0-knowledge-extraction merge | `b964b62ccbd226462c86f6e22799d031ee9a2fcf` · [PR 7](https://github.com/opencourse2020/bizanalytic-v2/pull/7) · [357 passed](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49183025876) |
| Published backend/p7b-workspace-adapter | `ecd63b133bebec21d1171b8e164acf597a4df8d6` · [338 passed, worker SUCCESS](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49681827688) |
| Combined implementation on integration/p7b-workspace-dashboard | `c9ed0153be9d22eb6d9960968c11c3e4ce04fae7` · [Hosted CI failed with the two known assertions, 386 passed in 99.96 seconds](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49682771605). The worker step follows pytest and was skipped. |

Both feature tips descend from the verified develop SHA. The integration branch started there, fast-forwarded to the approved frontend and merged the verified backend with both parent SHAs preserved. The frontend tree matches the historical merge tree `c4ae7fb04022a58b7b9775411750935a3d50c6af`. PR 7 and its documentation branch retain their original ancestry. Develop and main received no changes.

Only DECISIONS.md conflicted. Its shared prefix was retained once followed by the frontend and backend additions. All 12 D and 16 F entries were checked in order. Git combined PROJECT_STATUS.md and HANDOFF.md automatically. Current summaries precede the earlier records. AGENTS.md now requires both agents to verify and report repository, source and target branches and SHAs, required checks and owner authorization before opening or merging a PR. Always specify the target explicitly. Historical documentation targets require specific owner permission.

## Verification

CPython 3.13.18, Django 5.2.20, loopback PostgreSQL 17.12 and uv 0.13.13. The backend run passed 338 tests in 157.25 seconds and both browser tests in 23.27 seconds. The following results are from the actual combined Git worktree.

- Full PostgreSQL suite on the merge commit produced **386 passed, 2 failed in 162.84 seconds**, including all 50 published frontend tests. The failure names and expected contract adjustments appear below.
- All 51 focused security, identity, workspace and ingestion tests passed in 35.87 seconds.
- Lock consistent, 38 packages. Ruff passed with 153 files formatted. Django reported zero issues, no drift and no pending migrations. All 116 HTML templates compiled with the configured Django engine.
- Both actual-browser tests passed in 24.03 seconds. Chrome exercised registration, resend, local email verification and session-bound clean confirmation, login/logout, reset, password change, profile update, CSV mapping, synthetic queue failure and retry, review, 409 without exclusion consent, explicit acceptance, finalization, reprocessing, multi-sheet XLSX selection and disposable-account closure. Firefox verified a password-reset request over HTTPS with a disposable profile and trusted one-day test CA.
- Browser requests used real routes, ordinary middleware, test PostgreSQL, synthetic fixtures and in-memory email. The tests observed the browser's own Origin and Referer. Enforced-CSRF and identity regressions cover invalid, null and foreign origins, missing tokens, secure Referer checks, expiry, replay, session mix-ups and no-store/no-referrer on raw link responses including early failures. Full HTTPS lifecycle and deployment proxy checks remain P9/P10 work.
- No new migrations or dependency changes. The frozen analytical engines, report assembly and approved canonical sample match develop. Production gates remain enforced. No payment, paid AI call, external email or deployment was performed.

### Reproduction commands

Run from the combined checkout with the dedicated local environment. The browser command uses an isolated test database name, installed Chrome and the existing Playwright Firefox tools. Use a separate shell for the browser variables.

```powershell
uv lock --check
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked --env-file .env python manage.py check
uv run --locked --env-file .env python manage.py makemigrations --check --dry-run
uv run --locked --env-file .env python manage.py migrate --check
uv run --locked --env-file .env python manage.py shell -c "from pathlib import Path; from django.template import engines; paths=list(Path('templates').rglob('*.html'))+list(Path('apps').glob('*/templates/**/*.html')); engine=engines['django']; compiled=[engine.from_string(p.read_text(encoding='utf8')) for p in paths]; print('Templates compiled',len(compiled))"
uv run --locked --env-file .env pytest -q --tb=line
uv run --locked --env-file .env pytest -q tests/test_p7b_adapter.py tests/test_p4_identity.py tests/test_p5a_workflow.py --tb=line
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path (Get-Location) ".runtime/browser-tools")
$env:POSTGRES_DB = "bizanalytic_v2_p7b_browser"
uv run --locked --env-file .env --with playwright==1.66.0 python -m pytest -q -s tests/browser_p7b.py --tb=no
```

## Claude Code reconciliation

From the existing D:/django/bizanalytic-v2-frontend checkout, inspect local changes and stop if any path would be overwritten. Preserve local previews and unrelated files. After Codex releases the integration branch, run the following commands. The local branch already exists in the shared repository.

```powershell
git status --short --branch
git fetch origin
git worktree list
git switch integration/p7b-workspace-dashboard
git rev-parse HEAD origin/integration/p7b-workspace-dashboard
```

Confirm both tips agree and include the combined implementation above. The handoff documentation commit follows the implementation merge. Keep the frontend feature branch intact.

Both failures are in `tests/test_p7b_accounts.py`. Retain the other assertions and add coverage for both available and unavailable states.

1. `test_settings_shell_password_change_and_closure_pages` expects the Datasets URL to be absent for an authorized owner. Verify the link is present for that owner and absent without an active workspace. Preserve settings access for an eligible customer without workspace access.
2. `test_workspace_dashboard_actual_route_is_neutral` expects the historical neutral copy and hidden local links. Verify the explicit first-upload state, authorized feature links and the production-disabled case. Keep the missing-context fallback covered.

| Template under templates/ | Remaining checks or adjustments |
|---|---|
| p4_workspaces/home.html | Replace the shared current-only selection with independent attention and ready includes. Show pending as waiting. Preserve notices, empty and neutral states. |
| components/app/dashboard/next_action.html, readiness.html, side.html, getting_started.html | Use the corresponding card, eligibility and backend labels. Exercise simultaneous unfinished work and earlier readiness. |
| components/app/report_history.html | Preserve up to five authorized reports. Use latest_report and its own dataset_id, version_id, document.dataset_version and report pk. Avoid duplication and keep the unavailable state distinct. |
| components/app/dataset_history.html, version_state.html | Render dataset.latest_version and independently acknowledge dataset.has_ready_version. Avoid related-manager queries. |
| layouts/app.html, components/app/messages.html, components/app/nav_links.html, p4_accounts/settings.html | Verify existing success banners, workspace navigation and feature gates. |
| 429.html | Verify the styled generic throttle response, 429 status and Retry-After without changing enforcement. |

Repeat full regression, browser and bounded-query checks after reconciliation. Review the [dashboard contract](../contracts/WORKSPACE_DASHBOARD_CONTRACT.md), [backend evidence](P7B_BACKEND_COMPLETION_REPORT.md) and [frontend handoff](../design/P7B_BACKEND_HANDOFF.md).

## Preserved work

P8A remains at D:/django/bizanalytic-v2-backend on backend/p8a-commercial-infrastructure. The verified 21-file fingerprint is `c0942e9da71f7df4de4637bdb85bc93b4ba439f2a81ae8fae61f6c2f9c09d1aa`. The independent owner-review document in the develop checkout and Claude's existing worktree remain outside this integration. Both feature freezes continue.
