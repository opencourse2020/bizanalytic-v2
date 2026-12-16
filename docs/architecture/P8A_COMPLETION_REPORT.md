# P8A commercial infrastructure completion report

## Scope and revision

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
