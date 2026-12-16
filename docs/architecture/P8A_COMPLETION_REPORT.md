# P8A commercial infrastructure completion report

## Final owner acceptance

The 438-test result below is the resumption baseline. The final local result is 442 PostgreSQL tests and both browser regressions. The owner approved A01–A12, D01–D15 and G01–G10. Exact CI and integration govern closure. [Final acceptance](P8A_FINAL_ACCEPTANCE_REPORT.md)


## P8A resumption on the P7B baseline

The preserved 21-file digest matched before edits. All original work, including eight documentation files, is retained in local recovery commit `accb937be8720ba8f83e94991a6418a15175713d` on the original `bfeee7b7dd47e6fad097cd6b819777b184b7aa7b` base. The local synchronization merge `cf9ca92d3d108e9798acc4ac9e3cdf0d9372278b` includes verified develop `1232c3033cdd60095daf9bd7dc1a78de80f099b7`. Subsequent implementation is in the backend working tree. The original fingerprint, file inventory, governance and report-policy conflict resolutions are in the [recovery report](P8A_RECOVERY_AND_SYNCHRONIZATION_REPORT.md).

### Commercial flow

1. The verified workspace owner starts or reuses analysis for a ready version. GET preflight and return URLs only read state.
2. A configured diagnostic cap is checked before request and under lock at delivery. Successful report sealing and consumption commit together. Two versions competing for the last allowance cannot both consume it.
3. An advanced purchase pins the immutable version, run, authorized interpretation, product price and currency. Reuse a compatible P6A interpretation, or prepare the deterministic fallback with compatible evidence before checkout. Existing purchases retain their original terms and evidence.
4. Card-only test Checkout uses the internal attempt UUID as its provider idempotency key. Ambiguous responses retain the original attempt. Beyond 23 hours support must reconcile the session before another outbound creation. Only a signed event and matching server-retrieved paid, completed session grant the entitlement.
5. A durable delivery request queues after commit. The worker checks the current actor, workspace, evidence and entitlement before invoking P6B. Success links one immutable report. PostgreSQL rejects an unauthorized linkage or a rewrite of a completed delivery. A failed attempt can retry against the existing purchase. Refunds and disputes record a review condition for new delivery.
6. The dashboard uses the authorized report history filtered by delivery and version. Raw tool links are hidden in commerce mode. Commercial polling returns bounded status and safe failure codes. Payment success and report availability remain separate.

### Verification and release boundaries

The final combined suite passed **438 PostgreSQL tests in 186.87 seconds** (the 422-test P7B baseline plus 16 commercial tests). CPython 3.13.18, Django 5.2.20, Stripe SDK 17.1.0, lock consistency, lint, formatting of 166 files, Django system check, migration drift and pending-migration checks passed. All six commerce migrations were applied locally and 118 templates compiled. An intermediate malformed-session test used a fixture that substituted the very adapter method under test. Correcting the fixture exercised the real adapter with a synthetic transport; both the focused and complete suites passed on the correction.

The focused commercial suite passed **16 tests in 41.95 seconds** using real PostgreSQL. Eight tests are preserved from the recovery checkpoint and eight were added during resumption. The suite includes actual concurrent checkout, webhook processing and allowance claims, safe retries, duplicate events, ownership/version restrictions, correction of ambiguous provider responses, and database constraints. Signed Stripe events and independent synthetic retrieval responses run offline. The final browser suite passed **2 tests in 26.47 seconds** using Chromium and trusted HTTPS Firefox with ordinary middleware.

The new worker regression ran a solo Celery worker on a unique loopback Redis queue with eager execution disabled. It produced a diagnostic, simulated an advanced generation fault after a signed synthetic payment, retried successfully, reused the paid report on duplicate delivery and rejected a stale attempt. The existing analytical service and P6A supplied the evidence. Cross-workspace denial, production restrictions and version isolation have separate PostgreSQL/route coverage.

Sandbox mode is off by default. The backend environment had no test API key or webhook signing secret. External Stripe sandbox delivery, merchant approval and live settlement remain unverified. Production access stays disabled. P9/P10 own production operations, capacity, alerting and scheduled reconciliation. No new runtime dependencies beyond the recovered lock were necessary. Both feature freezes and P7B identity/CSRF protections remain active.

The [commercial decision register](../product/P8A_OWNER_DECISIONS.md) separates approved boundaries from 15 proposed launch decisions. The $49 example and sandbox allowance do not set commercial terms. The [payment state contract](../contracts/PAYMENT_AND_ENTITLEMENT_STATE_MACHINE.md), [orchestration contract](../contracts/COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md), [infrastructure contract](../contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md) and [frontend handoff](../contracts/P8A_FRONTEND_HANDOFF.md) cover purchase, generation, error handling, polls and permissions. Existing equivalent contract filenames are retained for incoming links.

### Verification commands

Use uv 0.13.13 with the locked backend environment. Run `uv lock --check`, `uv run --locked ruff check .` and `uv run --locked ruff format --check .`. With `uv run --locked --env-file .env`, run Django check, makemigrations --check --dry-run, migrate --noinput and migrate --check, followed by pytest -q tests/test_p8a_commerce.py and pytest -q. The explicit browser suite uses the P7B reproduction command, existing Playwright Firefox binaries and its own isolated P8A browser database. The template compile covers root and application templates.

### Changed-file inventory against verified develop

- `.env.example`
- `DECISIONS.md`
- `HANDOFF.md`
- `PROJECT_STATUS.md`
- `apps/analytics/views.py`
- `apps/commerce/__init__.py`
- `apps/commerce/admin.py`
- `apps/commerce/delivery.py`
- `apps/commerce/middleware.py`
- `apps/commerce/migrations/0001_initial.py`
- `apps/commerce/migrations/0002_commercial_integrity.py`
- `apps/commerce/migrations/0003_pin_interpretation.py`
- `apps/commerce/migrations/0004_delivery_offer_offer_iso_code_shape_and_more.py`
- `apps/commerce/migrations/0005_reconciliation.py`
- `apps/commerce/migrations/0006_delivery_scope.py`
- `apps/commerce/migrations/__init__.py`
- `apps/commerce/models.py`
- `apps/commerce/provider.py`
- `apps/commerce/reconciliation.py`
- `apps/commerce/services.py`
- `apps/commerce/tasks.py`
- `apps/commerce/urls.py`
- `apps/commerce/views.py`
- `apps/reports/policy.py`
- `apps/reports/services.py`
- `apps/reports/views.py`
- `apps/workspaces/dashboard.py`
- `config/settings/base.py`
- `config/urls.py`
- `docs/architecture/P8A_COMPLETION_REPORT.md`
- `docs/architecture/P8A_RECOVERY_AND_SYNCHRONIZATION_REPORT.md`
- `docs/contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md`
- `docs/contracts/COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md`
- `docs/contracts/P8A_FRONTEND_HANDOFF.md`
- `docs/contracts/PAYMENT_AND_ENTITLEMENT_STATE_MACHINE.md`
- `docs/product/P8A_OWNER_DECISIONS.md`
- `pyproject.toml`
- `tests/test_p8a_commerce.py`
- `uv.lock`

## Historical pre-P7B implementation and verification

The record below describes the original preserved worktree. The resumption section above controls the current handoff.

### Original scope and revision

The local review package adds Stripe-hosted test Checkout and a one-time entitlement to an immutable advanced freight report. The free diagnostic uses an explicitly configured allowance. The analytical engines, report contents and public synthetic sample retain their accepted behavior.

| Item | Evidence |
|---|---|
| Worktree and branch | D:/django/bizanalytic-v2-backend, backend/p8a-commercial-infrastructure |
| Local HEAD and origin/develop baseline | bfeee7b7dd47e6fad097cd6b819777b184b7aa7b |
| P8A implementation revision | Uncommitted working tree on that HEAD. Publication, integration and P8A hosted CI await owner authorization. |
| P7A preflight | The integrated develop baseline passed hosted Foundation CI. [Exact run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49170454889) |
| Approved public sample | Revision 3 Dataset B JSON SHA-256 74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7. PDF SHA-256 29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54. Both are served by the existing public adapter independently of entitlement. |
| Verified runtime | CPython 3.13.18, Django 5.2.20, PostgreSQL and Stripe Python SDK 17.1.0. The lock adds stripe, requests, certifi, idna and urllib3. |
| Parallel development | Backend changes are confined to its worktree. Claude's P7B worktree remains independently owned. |

For exact comparison of this uncommitted build, the implementation fingerprint is `c0942e9da71f7df4de4637bdb85bc93b4ba439f2a81ae8fae61f6c2f9c09d1aa`. It covers 21 changed or new paths under apps, config and tests plus .env.example, pyproject.toml and uv.lock. Sort the repository-relative paths, concatenate each UTF-8 path, a NUL byte, the lowercase SHA-256 hex digest of its raw contents and a linefeed, then SHA-256 the result. Documentation is outside this fingerprint.

The preflight included AGENTS.md, CLAUDE.md, PROJECT_STATUS.md, HANDOFF.md and DECISIONS.md, the approved product requirements, commercial model, report products and owner decisions in docs/product, the accounts/workspace, P6A, numerical and report-generation contracts in docs/contracts, and the P7A final acceptance report in docs/architecture.

## Implemented behavior

- The server snapshots the authorized workspace, dataset version, analysis, compatible interpretation, price and currency. Only a current paid, complete sandbox session matching the expected financial and ownership relationships grants access.
- Unique event, intent, order, attempt and consumption constraints combine with PostgreSQL locks and ownership/transition triggers. A customer returning from Stripe can inspect status. A repeat fulfillment request opens the same private report.
- The authorized diagnostic and advanced product use existing P6B services. Raw evidence pages are shielded in sandbox commerce mode. The existing analytical start route can prepare the evidence, and its detail route leads to the commercial preflight when ready.
- P6A snapshot reuse and deterministic fallback retain the frozen presentation and evidence contract. Support can inspect recorded adjustments and delivery failures independently of payment success.
- The frontend contract describes status, actions, CSRF, error codes and routing. No commercial frontend delivery or external AI activation was part of this change.

## Technical verification

From the backend worktree, use the locked project environment. Local verification used uv 0.13.13 via uvx, with the existing ignored .env for local services.

| Command | Actual result |
|---|---|
| uv lock --check | Consistent lock, 43 packages resolved. |
| uv run --locked ruff check . | Passed. |
| uv run --locked ruff format --check . | 154 files already formatted. |
| uv run --locked --env-file .env python manage.py check | Zero issues, zero silenced. |
| uv run --locked --env-file .env python manage.py migrate --noinput | PostgreSQL applied commerce migrations 0001_initial, 0002_commercial_integrity and 0003_pin_interpretation. |
| uv run --locked --env-file .env python manage.py makemigrations --check --dry-run | No changes detected. |
| uv run --locked --env-file .env python manage.py migrate --check and showmigrations commerce | No pending migrations. All three commerce migrations marked applied. |
| uv run --locked --env-file .env python manage.py shell -c "from tests.worker_smoke import run; run()" | Actual loopback Redis broker and solo Celery worker returned SUCCESS ok. Checkout and report delivery use synchronous requests in this phase. |
| uv run --locked --env-file .env pytest -q tests/test_p8a_commerce.py | 8 passed in 17.67 seconds on PostgreSQL. |
| uv run --locked --env-file .env pytest -q | **315 passed in 149.46 seconds** on PostgreSQL in a single combined run, including the existing 307-test baseline. |

The commercial suite exercises real routes, the Stripe signature verifier, PostgreSQL transactions and concurrent database connections. Cases cover client-supplied prices and CSRF, signature and timestamp failures, amount/currency/identity mismatch, duplicate and out-of-order events, delayed success/failure, refunds and disputes, closure and suspension, immutable report reuse, recovery after failure, cross-workspace and cross-version access, competition for the last diagnostic and the approved public PDF bytes. Provider API calls use synthetic responses.

## Release dependencies

Neither a sandbox test API key nor a webhook signing secret was configured in the backend environment. Consequently remote Stripe Checkout, provider delivery and settlement have no end-to-end verification in this package. The bounded sandbox procedure is in the commercial contract. Live capability remains disabled. The United States is the reported merchant country. Actual entity verification, bank location and account approval remain open. The owner still needs to set the allowance, purchase terms, final pricing/currencies, refunds and disputes, access duration, retention, tax and invoicing. Both feature freezes remain in effect.

[Commercial infrastructure](../contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md) · [Payment and entitlement states](../contracts/PAYMENT_AND_ENTITLEMENT_STATE_MACHINE.md) · [P8A frontend handoff](../contracts/P8A_FRONTEND_HANDOFF.md) · [Owner decisions](../product/P8A_OWNER_DECISIONS.md)
