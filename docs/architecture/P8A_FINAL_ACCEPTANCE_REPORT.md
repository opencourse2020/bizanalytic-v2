# P8A final acceptance report

## Owner authorization and recovery

On 2026-12-16 the owner approved P8A-A01–A12, P8A-D01–D15 and P8A-G01–G10, including controlled publication and integration after passing CI. Permanent entries D-060–D-062 index the detailed technical decisions and safeguards in [DECISIONS.md](../../DECISIONS.md) and the [commercial decision register](../product/P8A_OWNER_DECISIONS.md).

The original 21-file fingerprint was c0942e9da71f7df4de4637bdb85bc93b4ba439f2a81ae8fae61f6c2f9c09d1aa. It was reproduced from recovery checkpoint accb937be8720ba8f83e94991a6418a15175713d with the original line endings. The ancestry-preserving synchronization merge cf9ca92d3d108e9798acc4ac9e3cdf0d9372278b contains that recovery commit and verified develop 1232c3033cdd60095daf9bd7dc1a78de80f099b7. That develop head includes P7B closeout and no integrated P7C changes. Claude’s frontend worktree remained independent. PR #7 remains merged at b964b62ccbd226462c86f6e22799d031ee9a2fcf on its historical documentation target. [Recovery audit](P8A_RECOVERY_AND_SYNCHRONIZATION_REPORT.md) · [Develop Foundation CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49765986257)

The final Windows worktree fingerprint covers 30 implementation files using the same path and raw-byte hashing procedure. Its SHA-256 is `612be3ed6c931e37d537bb51b35c54e543559d8b95d9d88106a124235d1aeb6f`. Git normalization can change raw byte digests.

## Accepted pilot and implementation

The configurable pilot is USD 49 (4900 minor units), one card payment per immutable authorized dataset version, and one diagnostic per verified workspace for its lifetime. Commerce is disabled by default and limited to local/test. The active Offer and independently verified provider Price determine checkout authority. The preflight exposes coverage limitations. The webhook now rejects malformed paid evidence, including a missing or malformed intent or noninteger amount. A browser return reads order state. The 23-hour reconciliation window and attempt-key reuse remain authoritative.

Current workspace access governs all private report reads. The 12-month direction is provisional pending legal and retention review. Automatic expiry and artifact deletion remain deferred. Adjustment events preserve delivered artifacts and hold new fulfillment for support review. Merchant identity, payouts, settlement, territorial eligibility, external Stripe sandbox acceptance, final refund and invoicing terms, tax and retention remain production gates. Production activation requires separate authorization.

| Scope or state | Commercial access |
|---|---|
| Anonymous, unverified, suspended, closed or different workspace | Deny private actions and report retrieval. |
| Verified workspace with non-ready or ineligible version | No commerce for that version. |
| Eligible ready version with remaining free allowance | Authorized POST requests diagnostic. Sealing and debit commit atomically. Failed delivery preserves usage. |
| Already delivered diagnostic after allowance reaches zero | Read or reopen the same report. Private advanced PDF is unavailable. |
| Checkout pending or no verified intent | Status only. Direct advanced web/PDF and fulfillment are denied. |
| Verified matching entitlement | POST queues or reuses delivery for that exact version. Report appears in authorized history after sealing. |
| Recoverable generation or dispatch failure | Retry against the existing entitlement. |
| Unresolved adjustment | Support review holds new fulfillment. Existing authorized report reads continue. |
| Legacy raw evidence and verification views in commerce mode | Raw analytical history, optimization, opportunities, interpretation and report-generation views are closed. Authorized analytical preparation and filtered report history remain available. |
| Public synthetic sample | Independent public JSON and PDF with approved canonical identities. |

## Final local verification

CPython 3.13.18, Django 5.2.20 and Stripe SDK 17.1.0. All commands exited successfully. The backend used isolated loopback PostgreSQL. Package checks used uv 0.13.13 and the existing lock. Commands below use the existing ignored local environment for Django and tests.

| Command or check | Result |
|---|---|
| uv lock --check | 43 locked packages |
| uv run --locked ruff check . / ruff format --check . | Passed, 166 files already formatted |
| manage.py check, makemigrations --check --dry-run, migrate --check | Zero issues, zero drift, zero pending migrations |
| manage.py showmigrations commerce | All six commerce migrations applied |
| Configured template-engine compilation | 118 templates, root and application |
| pytest -q tests/test_p8a_commerce.py --tb=short | 20 passed in 55.93 seconds |
| pytest -q --tb=short | 442 passed. Pytest reported 9353 seconds elapsed. |
| Explicit Playwright pytest run of tests/browser_p7b.py | 2 passed in 28.02 seconds |

Commercial tests cover signed Stripe events and deterministic synthetic provider responses, PostgreSQL races and constraints, policy caps, read safety, malformed settlement evidence, denied external interpretation setup and paid retry after broker failure. The actual solo Celery worker used an isolated Redis queue with eager mode disabled. It delivered a diagnostic, retained the advanced entitlement after simulated report failure, retried without payment, reused the report and rejected a stale attempt.

Chromium 158.0.8127.108 exercised account and ingestion routes and an authorized diagnostic through preflight, CSRF-protected POST, status and private report navigation. Firefox 162.0 verified the HTTPS password-reset request with the established disposable CA procedure. Ordinary middleware remained in use. Offline provider tests made no external Stripe calls. Live and external sandbox verification remain outside this acceptance.

## Freeze and handoff

P5A ingestion, P5B metric calculation, P5C solver, P5D opportunity semantics, P6A interpretation, P6B report assembly and numerical policy retain their accepted behavior. Changes in analytics and reports are commercial access and orchestration. External interpretation submission before checkout requires provider disabled and external false. P7B identity middleware and customer-form CSRF remain in force. Approved Dataset B revision 3 bytes match:

- `docs/samples/p6b-v2/B/report.json` SHA-256 `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7`
- `docs/samples/p6b-v2/B/report.pdf` SHA-256 `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54`

P7D and P8C use actual commercial routes and server-projected status. A separate customer opportunity surface requires review. P8B can use approved context with explicit customer permission. P9/P10 own production queue capacity, bounded recovery, alerting and reconciliation. [Frontend handoff](../contracts/P8A_FRONTEND_HANDOFF.md) · [Orchestration contract](../contracts/COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md)

## Publication readiness and changed files

Local acceptance passed. Exact-head hosted verification, the explicit develop PR, integrated develop verification and publication of closure evidence are required for formal closure.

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
- `docs/architecture/P8A_FINAL_ACCEPTANCE_REPORT.md`
- `docs/architecture/P8A_RECOVERY_AND_SYNCHRONIZATION_REPORT.md`
- `docs/contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md`
- `docs/contracts/COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md`
- `docs/contracts/P8A_FRONTEND_HANDOFF.md`
- `docs/contracts/PAYMENT_AND_ENTITLEMENT_STATE_MACHINE.md`
- `docs/product/P8A_OWNER_DECISIONS.md`
- `pyproject.toml`
- `tests/browser_p7b.py`
- `tests/test_p8a_commerce.py`
- `uv.lock`
