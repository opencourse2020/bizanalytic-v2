# P2 foundation · owner-approved closeout · 2026-12-07

**P2 is complete and owner-approved under P2-C-FINAL (D-025).** All reported local acceptance checks passed. The original P2 implementation began on `backend/p2-foundation` at `2d42372447fde33d5293838f28bcb4d5ea32e69d`. The P1 closeout was in its ancestry, satisfying D-018. The accepted baseline includes the CPython 3.13.18 upgrade.

## Implementation and files

| Paths | Delivered |
|---|---|
| `manage.py`, `config/` | Environment-specific configuration, URL routing, ASGI/WSGI and Celery |
| `apps/accounts/` | Email identity, Django password and admin integration, initial migration |
| `apps/core/`, `templates/`, `static/.gitkeep` | Liveness, temporary page and error templates, private storage, restricted logging, smoke task |
| `pyproject.toml`, `uv.lock`, `compose.yaml`, `.env.example`, `.gitignore` | Reproducible packages, loopback infrastructure and ignored runtime files |
| `tests/`, `.github/workflows/foundation.yml` | PostgreSQL, request, authentication, settings and task tests, standalone worker probe, read-only CI |
| `docs/architecture/`, `docs/contracts/` | [Architecture](ARCHITECTURE.md), [ownership](DATA_OWNERSHIP.md), [setup](LOCAL_DEVELOPMENT.md), this report, [contract](../contracts/FRONTEND_BACKEND_CONTRACT.md) and [P3 handoff](../contracts/CLAUDE_P3_HANDOFF.md) |
| `README.md`, `AGENTS.md`, `CLAUDE.md`, `PROJECT_STATUS.md`, `DECISIONS.md`, `HANDOFF.md` | Startup, phase gate, D-019–D-023 and ownership |

Only core and accounts are installed project apps. BigAutoField keys, a canonical unique email identifier, PostgreSQL enforcement and Django auth establish the P4 identity baseline. Shared workspace-scoped data is a design boundary. No workspace model, customer workflow, business task or frontend design was added.

## Original local verification · CPython 3.12.0

Windows, CPython 3.12.0, uv 0.12.2, Docker Desktop. `uv lock` and `uv sync --locked` installed 30 packages including Django 5.2.20, Psycopg binary 3.3.9, Celery 5.7.0, redis-py 8.2.0, pytest 9.2.0, pytest-django 4.14.0 and Ruff 0.17.6. No application dependency outside the foundation was installed.

The table uses `M` for `uv run --locked --env-file .env python manage.py`. The [PowerShell guide](LOCAL_DEVELOPMENT.md) supplies complete commands.

| Executed | Observed |
|---|---|
| `docker --context desktop-linux compose config -q` and `docker --context desktop-linux compose up -d --wait`, `docker compose ps` | Healthy PostgreSQL 17.12 and Redis 7.4.12 on loopback ports 55432 and 56379, separate V2 volumes |
| `M makemigrations accounts`, `M migrate --noinput`, `M showmigrations --plan` | Generated 0001_initial, 19 migrations applied and listed |
| `M check`, `M makemigrations --check --dry-run`, `M migrate --check` | Zero issues, no changes, exit 0 |
| `uv lock --check`, `uv run --locked ruff check .`, `uv run --locked ruff format --check .` | Lock current, lint clean, 28 files formatted. Initial formatting touched two P0 code examples. Restored both and excluded documentation. `git diff --exit-code -- docs/p0-discovery docs/product` passed. |
| `uv run --locked --env-file .env pytest -q` | **22 passed** in 8.72 s with an isolated PostgreSQL test database, including admin login and account creation, password checks, migration consistency and eager task |
| `uv run --locked pytest -q -m "not django_db"` | 15 passed, 7 deselected |
| `python manage.py check --deploy --settings=config.settings.staging` and production equivalent via pytest subprocesses | Synthetic environment, zero errors, two warnings each. Missing or unsafe settings failed closed in negative tests. |
| `M shell -c "from tests.worker_smoke import run; run()"` | Actual Redis delivery to embedded solo Celery worker with eager mode off. Matching task ID, SUCCESS and `ok` observed. |
| `M runserver 127.0.0.1:58173 --noreload` via local subprocess and HTTP GET | `/`, `/health/live/`, `/admin/login/` and `/static/admin/css/base.css` returned 200. Separate local WSGI probe verified HTML, CSRF field and health body. Servers stopped. |
| `Get-Content -Raw .github/workflows/foundation.yml \| docker run --rm -i --network none rhysd/actionlint:1.7.9 -` | Exit 0. No remote GitHub Actions execution. |

The first pytest run passed 20 tests and failed two because the initial check treated all deployment warnings as errors. The final tests require precisely W005 (HSTS subdomains) and W021 (preload) with zero silenced checks. Host-only HSTS remains enabled. Confirm TLS coverage and domain ownership before broadening policy in P10.

## Python upgrade verification · CPython 3.13.18

P2-C-PYTHON-UPGRADE authorized the move from 3.12.0 to standard CPython 3.13.18. uv 0.12.2 lacked the download entry. uv 0.13.13 installed the preferred runtime under `.runtime/uv-python/` and rebuilt `.venv`. `uv run --locked python` reported 3.13.18 with the GIL enabled, Django 5.2.20 and executable `D:\django\bizanalytic-v2\.venv\Scripts\python.exe`. CI reads the same exact patch from `.python-version`.

- `uv lock --check` and `uv sync --locked --managed-python` passed. All 31 locked package versions match the original P2 commit. The lock now selects CPython 3.13 wheels for Psycopg and omits its Python 3.12 typing dependency edge.
- `M check`, `M showmigrations --plan`, `M makemigrations --check --dry-run` and `M migrate --check` passed. The existing PostgreSQL 17.12 database had all 19 migrations applied. The 22 tests passed in 10.46 s with a separate PostgreSQL test database. The database-independent invocation passed 15 tests. The deployment checks again reported only W005 and W021 for staging and production.
- `M shell -c "from tests.worker_smoke import run; run()"` delivered a task through Redis 7.4.12 to the embedded solo worker with eager mode disabled. The matching task returned `SUCCESS` and `ok`. Redis returned `PONG`. A loopback `M runserver 127.0.0.1:58173 --noreload` probe returned 200 for the landing page, admin login, admin CSS and liveness endpoint.
- Ruff lint and format checks and the actionlint 1.7.9 command above passed. The running development services and database were preserved.

See D-024 in the [decision register](../../DECISIONS.md) for runtime patch maintenance and deployment.

## Limitations and gate

- The generated local `.env` and `.venv` are ignored. The development database contains migrations only. Superuser creation ran in the disposable test database. No real credentials, paid APIs, mail or payments were used.
- The worker probe validates broker delivery within a local process. Production-specific checks for supervision, concurrency, throughput, outages, backup restoration, TLS and proxy configuration are deferred to P9/P10.
- The Foundation workflow passed on the Python upgrade branch. Remote GitHub Actions verification of the integrated `develop` revision remains pending. [Branch workflow run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47804760470)
- P3 and P4 are authorized to begin after successful integration into `develop` and passing required CI checks there. Claude Code and Codex will use separate Git worktrees from the verified baseline. [Frontend/backend integration contract v1](../contracts/FRONTEND_BACKEND_CONTRACT.md) is the shared development baseline.

**P2 COMPLETE AND OWNER-APPROVED. P3/P4 START AFTER INTEGRATION AND CI VERIFICATION.**
