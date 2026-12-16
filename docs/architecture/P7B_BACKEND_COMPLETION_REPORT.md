# P7B backend completion checkpoint

## Owner acceptance · 2026-12-16

The owner accepted H0–H5, the dashboard contract, local 338-test run, two browser checks, query measurements and P8A preservation under P7B-F1 through F16. The owner authorized backend publication and a separate integration checkpoint. The following records describe the earlier review stages. Combined acceptance requires Claude's final reconciliation, passing hosted CI and owner approval.

## Baseline amendment · 2026-12-16 · integration blocked

Git fetch, ls-remote and the GitHub branch API agree. The current develop tip is `bfeee7b7dd47e6fad097cd6b819777b184b7aa7b` with 307 hosted tests. Its tree lacks the P7B UI, the 50 frontend tests, the decision table and both design handoff files. The backend branch remains at that verified base.

[PR 7](https://github.com/opencourse2020/bizanalytic-v2/pull/7) merged into **docs/p0-knowledge-extraction** at `b964b62ccbd226462c86f6e22799d031ee9a2fcf`. [Hosted CI passed 357 tests in 64.24 seconds](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49183025876). This merge and the approved frontend head `e5858ac82b4d09a3b41869bd65affb4da0686cc4` share Git tree `c4ae7fb04022a58b7b9775411750935a3d50c6af`. The merge contains all twelve P7B-D decisions, docs/design/P7B_COMPLETION_REPORT.md and docs/design/P7B_BACKEND_HANDOFF.md. The two frontend test modules collected exactly 50 tests.

### Compatibility run

The ignored directory `.runtime/combined-b964b62` contains an archive of that exact merge with the 18 local application, configuration, response-template and test files overlaid. None collided with the frontend diff. Three governance files have changes on both sides, so the archive retained the published copies and local records remain in the backend checkout. No Git merge, cherry-pick, commit or publication was performed. The backend worktree and separate P8A implementation remain available in place.

- Full locked PostgreSQL run with `python -m pytest -q --tb=line` completed with **386 passed and 2 failed in 161.42 seconds**. The focused frontend and adapter run had 79 passes and the same two failures. All 50 frontend tests were included without modification.
- In tests/test_p7b_accounts.py, `test_settings_shell_password_change_and_closure_pages` expects no Datasets link even for an authorized owner. H5 supplies the workspace. `test_workspace_dashboard_actual_route_is_neutral` expects the pre-adapter neutral copy and hidden links. H1/H2 now supply enabled navigation and an explicit empty state. Claude should reconcile those assertions with the approved contract and retain the fallback tests for missing context.
- An independent temporary actual-route check passed for empty-state wording, authorized links, hidden production tools, settings without suspended-workspace navigation and denial of suspended workspace access. This check is outside the full-suite count.
- The original browser workflows below passed on the published templates, with Chrome HTTP and Firefox HTTPS, **2 passed in 23.10 seconds**. The runner now selects visible non-logout form buttons by default and a visible logout button explicitly. No security override was used. Django checks, migration drift and pending migrations passed with the isolated adapter database.
- The published dashboard still consumes current for both the action and readiness includes. Claude's final adjustment must independently render attention and ready, retain the waiting state and display per-dataset latest status. This remains separate from the passing form workflows.

### Owner checkpoint

Confirm the intended develop revision or authorize a separate promotion of the existing frontend head to develop. The frontend descends directly from the verified develop baseline. Preserve the existing PR history. Reconcile the two frontend assertions and shared governance records, then repeat the combined suite, browser acceptance and hosted CI on the authorized revision. The earlier backend-only evidence below remains historical.

## Result and provenance

H0–H5 are implemented in the dedicated local backend worktree. The owner approved P7B-D1–D12. Combined frontend/backend acceptance remains open under D12.

| Checkout | Revision and state |
|---|---|
| P7B backend | C:/Users/akaab/.codex/worktrees/p7b-workspace-adapter/bizanalytic-v2, branch backend/p7b-workspace-adapter. HEAD bfeee7b7dd47e6fad097cd6b819777b184b7aa7b with local unstaged changes. No P7B backend commit, publication, merge or hosted CI. |
| Verified develop baseline | Local and remote develop bfeee7b7dd47e6fad097cd6b819777b184b7aa7b. Hosted Foundation passed 307 tests in 71.77 seconds on this revision. [CI evidence](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49170454889) |
| Reviewed frontend | Local and remote frontend/p7b-accounts-dashboard at e5858ac82b4d09a3b41869bd65affb4da0686cc4. Inspected the published docs/design/P7B_BACKEND_HANDOFF.md (Git blob 5adc371a47dd3052d3f7953684500feeaddb7be8) and P7B_COMPLETION_REPORT.md (38652a2dd3fe32de672032cbb9d8012db1daadb9). Hosted checks passed on that frontend revision. [Frontend CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49183010777) No writes to that worktree. |
| Integration worktree | D:/django/bizanalytic-v2 still owns develop. The pre-existing untracked docs/architecture/P6B_P7A_OWNER_REVIEW.md was left in place. |
| Runtime | CPython 3.13.18, Django 5.2.20, PostgreSQL 17.12 on loopback. Dedicated local database bizanalytic_v2_p7b_adapter, separate PostgreSQL test databases, ignored private runtime and worktree-specific virtual environment. |

## H0 diagnosis and correction

On the unchanged develop checkout, Chromium navigated to the actual password-reset request page and submitted a normal HTML form. The GET returned Referrer-Policy no-referrer, zero referrer meta tags, and the native POST carried a null Origin and no Referer. Django returned 403. This independent baseline observation used an actual browser, the normal middleware and local PostgreSQL. Claude also directly observed failed sign-in and sign-out. The pre-fix effects on the other private forms were inferred from their shared decorator.

The shared private_page wrapper now defaults to same-origin and retains no-store and sensitive POST handling. Ordinary same-origin forms retain the browser's origin. Cross-origin navigations do not transmit private-page referrers. Django's CSRF middleware, trusted origins, session login/logout, password checks and throttling thresholds retain their enforcement.

A response middleware protects raw identity URLs even when a CSRF rejection, throttle or redirect returns before the view. Verification-link GETs use no-referrer. A signed, unexpired email link puts its token in the database-backed session and redirects to a clean form URL containing an independent UUID. The handle is usable only with its matching session entry. Opening a newer link invalidates the older form in that session. The original token is rechecked for age, nonce, password and replay when submitted. Direct POST to the emailed URL still works for existing clients. Invalid or expired signature GETs return a generic notice. The two verification POST routes use the same throttle bucket. Raw password-reset URLs also retain no-referrer and use Django’s token-to-session redirect before rendering the password form.

Same-origin resources may receive the clean form URL, including its opaque confirmation handle or reset user identifier. They do not receive the emailed secret. The application uses local assets and the existing safe log formatter. Deployment proxy/access-log configuration still needs release verification. No production or staging system was contacted.

## Implementation matrix

| Item | Delivered |
|---|---|
| H0 | Browser-compatible private forms, token-specific handoff and explicit enforced-CSRF tests covering legitimate, null and foreign origins, missing/invalid tokens and secure Referer fallback. Identity regressions retain expiry, replay, closure, session and rate-limit coverage. |
| H1 | Navigation flags use the private-view environment policy, P4 ownership and P6B report policy. Navigation does not imply version eligibility, a grant or PDF access. |
| H2 | Independent actionable, waiting and ready version selectors, stable ordering, existing P5A evidence, shared retry/analysis predicates and revision-3 count labels. No analytical work runs on a dashboard GET. |
| H3 | Up to five summaries from authorized P6B report history. Each preserves report and version identity. Transient history failure has a distinct notice, safe log and unavailable state. Unexpected errors remain visible. |
| H4 | Generic success messages for a successful profile save and password change. |
| H5 | Optional owned workspace on account settings, prefetched latest version and independent ready-version flag per dataset, styled generic HTML 429 with Retry-After, no-store and no-referrer. |

The [dashboard contract](../contracts/WORKSPACE_DASHBOARD_CONTRACT.md) defines every field, error state and selection rule. The [account contract](../contracts/ACCOUNTS_WORKSPACE_CONTRACT.md) and [ingestion contract](../contracts/INGESTION_CONTRACT.md) record the changed interfaces.

## Browser evidence

| Actual backend route or workflow | Result after correction |
|---|---|
| Register, request verification resend, open local verification email and submit password | Passed. Generic resend response. The actual emailed link redirected to the clean form. The synthetic user became verified. |
| Sign in, edit profile, sign out | Passed. Profile persisted, logout terminated the session and the private workspace required sign-in again. |
| Request password reset, follow local email, set the new password, sign in and change password | Passed. Django rendered the clean set-password URL. The new password worked. |
| Upload CSV, confirm mapping, recover from queue failure | Passed. One deliberate broker publication failure created a failed version. The browser submitted the authorized retry and reached validated review. |
| Review exclusions and finalize | Submission without acceptance returned the intended 409. Explicit acceptance finalized that exact version. |
| Reprocess, upload XLSX and select worksheet | Passed. Reprocessing created a separate version. Selecting a worksheet on the multi-sheet workbook reached mapping. |
| Close disposable account | Passed. Closure timestamp persisted and the customer became inactive. |
| HTTPS password-reset request | Firefox 162.0 loaded the actual TLS-served Django form and POSTed with the HTTPS Origin and same-origin Referer. Django returned 302. TLS verification was enabled using a one-day test CA trusted only by the disposable Firefox profile. |

Chrome 158.0.8127.108 exercised the full HTTP workflow on native top-level application routes. All 19 browser POSTs supplied the local origin. Both actual-browser tests passed in 25.66 seconds. An early failed Windows test-server run printed a disposable synthetic verification URL in its assertion output. The test now uses the standard Django WSGI handler with quiet request logging and generic identity-navigation failures. No link values are included in this report. The browser server used the app's real WSGI handler, PostgreSQL, normal middleware, in-memory outbound email and the existing test task execution mode. There was no preview URL, referrer override, CSRF exemption, insecure browser certificate setting or real email delivery. Only the password-reset request was also exercised over TLS. The full lifecycle under the combined frontend and a deployment proxy remains unverified.

## Regression and query evidence

Use uv 0.13.13 in this worktree. Test commands use uv run --locked --env-file .env. The verification commands were `uv lock --check`, `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, and `python manage.py` with `check`, `makemigrations --check --dry-run` and `migrate --check` through the locked local environment. Lock verification resolved the existing 38 packages. Ruff lint and format checks passed, Django reported zero issues, makemigrations --check --dry-run found no changes and migrate --check found no pending migrations. The dedicated database was migrated from the approved baseline. No new migration, production setting or project dependency is required.

The final backend-only PostgreSQL run on 2026-12-15 passed **338 tests in 160.01 seconds** with `uv run --locked --env-file .env pytest -q`. This single run includes the 307-test baseline and 31 new adapter and security cases. The two explicit browser tests are separate. The backend working tree has 18 modified tracked files and seven new files, all unstaged.

The focused command was `pytest -q tests/test_p7b_adapter.py tests/test_p4_identity.py tests/test_p5a_workflow.py`. It passed **51 tests in 25.55 seconds**. The isolated browser command was `uv run --locked --env-file .env --with playwright==1.66.0 python -m pytest -q -s tests/browser_p7b.py --tb=no`. Set PLAYWRIGHT_BROWSERS_PATH to the worktree's ignored .runtime/browser-tools and provision Playwright Firefox there. The runner used Playwright 1.66.0 as temporary verification tooling. It uses installed Chrome, OpenSSL and either P7B_NSS_CERTUTIL (Mozilla's utility) or a disposable NSS utility container. Only the profile and public test certificate are passed to that container.

Measured authenticated GET queries, including middleware and rendering, were **11 empty**, **12 with one dataset and report**, **12 with seven datasets and reports**, and **12 after an eighth unfinished upload**. Reading the five prefetched latest versions and report display fields added no per-row queries. The test verifies report IDs and version relationships and checks that shipment collections and full report documents are absent from the selected data.

## Files and integration handoff

Changed backend files comprise apps/accounts/{limits,middleware,services,urls,views}.py, apps/analytics/{services,views}.py, apps/ingestion/{models,services,views}.py, apps/reports/policy.py, apps/workspaces/{access,dashboard,views}.py and config/settings/base.py. The new generic response is templates/429.html. Tests are tests/test_p7b_adapter.py and tests/browser_p7b.py. Documentation changes comprise the three linked contracts, this report, PROJECT_STATUS.md, HANDOFF.md and DECISIONS.md.

Claude should render attention and readiness independently, show the exact report linked to its own version, display per-dataset latest/ready status and consume the shared success messages. Preserve neutral and temporarily unavailable states. On an authorized combined branch, confirm the frontend tests and real browser workflows, including the clean verification URL, the HTML 429 and production feature gates. The 357 tests previously reported by Claude refer to its separate checkpoint. P8A introduces additional commercial route restrictions and must be reconciled with navigation when its integration is authorized.

## Preserved P8A recovery state

D:/django/bizanalytic-v2-backend remains the recovery location. Its branch is backend/p8a-commercial-infrastructure at bfeee7b7dd47e6fad097cd6b819777b184b7aa7b, with an empty index and the implementation in the working tree. Its remote branch was absent at inspection. P7B was developed separately. The 21-file P8A implementation fingerprint matched its earlier completion record after P7B verification: c0942e9da71f7df4de4637bdb85bc93b4ba439f2a81ae8fae61f6c2f9c09d1aa.

- Tracked modifications were .env.example, DECISIONS.md, HANDOFF.md, PROJECT_STATUS.md, apps/analytics/views.py, apps/reports/policy.py, apps/reports/services.py, config/settings/base.py, config/urls.py, pyproject.toml and uv.lock.
- Untracked commerce files were apps/commerce/{__init__,admin,middleware,models,provider,services,urls,views}.py and apps/commerce/migrations/{__init__,0001_initial,0002_commercial_integrity,0003_pin_interpretation}.py.
- Other untracked files were tests/test_p8a_commerce.py, docs/architecture/P8A_COMPLETION_REPORT.md, docs/contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md, docs/contracts/P8A_FRONTEND_HANDOFF.md, docs/contracts/PAYMENT_AND_ENTITLEMENT_STATE_MACHINE.md and docs/product/P8A_OWNER_DECISIONS.md.

Both feature freezes remain active. Owner review precedes any backend publication or integration.
