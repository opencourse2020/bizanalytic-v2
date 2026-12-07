# P4 accounts and workspace security · owner-approved closeout · 2026-12-07

P4 is complete and owner-approved under P4-C-FINAL (D-029). P4-C was implemented and locally verified on `backend/p4-accounts` in `D:/django/bizanalytic-v2-backend`. The integrated, owner-approved P2 base is `f31076d76d0dd42c22314f690dedc4ddad6dde40`. Foundation CI passed for that commit. The owner confirmed CPython 3.13.18 for P4. The backend interpreter reported that patch, and the locked environment used Django 5.2.20. [Base CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47809215979)

## Implementation

- `accounts` extends the P2 email user with verification and closure timestamps plus a rotating verification nonce. The incremental migration also adds the database rate buckets and prevents active accounts with a closure request. No replacement auth model or dependency was needed.
- Registration accepts one canonical email and a validated password. The email link is signed, expires after 24 hours and requires the registration password. Verification consumes it and provisions the workspace in one transaction. Resends rotate the nonce after a cooldown. Django handles customer login, POST logout, password recovery, password change and session validation. Unverified, inactive, closed and staff accounts cannot enter customer workspaces.
- `workspaces.0001_initial` creates the BigAutoField workspace, unique owner, display name, status and timestamps. Authorization looks up the owner and workspace at the database boundary. The vetted private-file helper enforces workspace scope and returns an uncached attachment. No public upload or download route was introduced.
- The account settings allow first and last name changes. Closure records the request, requires the current password, disables sign-in and retains related records. Admin inspection and workspace status changes need explicit permissions. User activation edits are restricted to superusers. Django admin records successful changes with their actor and changed fields.
- Identity messages dispatch after commit through Django email. The default backend is in memory. For manual loopback smoke testing only, set `IDENTITY_EMAIL_CONSOLE=1` in the ignored backend environment or shell. Use synthetic addresses and treat console links as sensitive. The notification flow has no Celery dependency.
- The [accounts and workspace contract](../contracts/ACCOUNTS_WORKSPACE_CONTRACT.md) adds fields and route names to the v1 baseline. Minimal app-local templates support verification without changing the shared design files. Review integration with Claude Code as layouts and components are adopted.

## Verification

Run these commands from the backend worktree. This checkout used `uvx --from uv==0.13.13 uv` in place of the system `uv` executable.

| Command | Observed result |
|---|---|
| `.venv/Scripts/python.exe -VV`, `uv lock --check`, `uv sync --locked --check` | CPython 3.13.18, lock consistent, installed environment current after syncing 30 locked packages |
| `uv run --locked --env-file .env python manage.py migrate --noinput` | All 21 migrations applied on the dedicated PostgreSQL 17.12 backend database, including the two P4 migrations |
| `uv run --locked --env-file .env python manage.py check`, `makemigrations --check --dry-run`, `migrate --check` | Zero system check issues, no migration drift or pending migrations |
| `uv run --locked --env-file .env pytest -q --tb=short` | 39 passed in 16.02 s. Includes 22 preserved P2 tests and 17 P4 tests. Database tests used a disposable PostgreSQL test database on the local V2 instance. |
| `uv run --locked --env-file .env python manage.py shell -c "from tests.worker_smoke import run; run()"` | Real Redis broker and solo worker returned `SUCCESS ok` with eager mode disabled. The backend uses Redis DB 4 on the existing loopback service. |
| `uv run --locked ruff check .`, `uv run --locked ruff format --check .` | Passed. 45 files already formatted. |

The suite checks registration, neutral duplicate and recovery responses, expiry and replay, committed mail, two concurrent verification/provisioning attempts, CSRF, redirect validation, throttling, session revocation, two-owner workspace isolation, file access and permissioned admin changes. Staging and production settings checks continue to report the two documented HSTS warnings. One earlier suite run failed in the two streaming test cases because closing the response closed Django's test transaction connection. Switching those cases to transaction-level tests exercised normal connection lifecycle handling and the full rerun passed.

## Operational boundaries and P5A handoff

- Application throttles use PostgreSQL counters in 15-minute windows, keyed by the trusted `REMOTE_ADDR` and, for login and recovery, by canonical email. Keys are HMAC digests and have no raw addresses. Traffic through a proxy can share a peer limit. P9/P10 must validate the proxy’s trusted client addressing, redact token-bearing paths from access logs, apply edge abuse controls and schedule `manage.py prune_identity_limits`. That command removes buckets older than one day.
- Email transport, support-assisted unverified recovery, email address changes and retention periods remain open. Closure blocks access immediately and preserves records for an approved retention workflow. Production email delivery and proxy behavior require separate verification.
- P5A can attach datasets to the existing workspace and reuse the scoped query and private storage conventions. Future views must check record-level authority before streaming a file. P5A is authorized after integration into `develop` and passing hosted CI. Implementation begins with the P5A-C prompt.
- P4-C-FINAL authorizes publishing the approved P4 commit, integrating it after successful hosted CI, and preparing the existing backend worktree for P5A after integration CI passes. P3 continues independently in the frontend worktree. Production email, proxy configuration and operational maintenance are deferred to P9/P10. Retention and deletion terms await owner approval during launch preparation.
