# Local development · PowerShell

Use a dedicated V2 checkout, uv 0.13.13 and a local Docker engine with Compose v2. Run from the repository root in a clean shell without conflicting Django, PostgreSQL, Redis or Compose variables. Use synthetic inputs only. The local database role initializes this development cluster and can create test databases. Never reuse it in deployment.

## Python setup

`.python-version` pins standard CPython 3.13.18 for development and CI. To keep the interpreter inside this checkout, run the following in PowerShell. Repeat the environment variable assignment in a fresh shell when installing or locating the managed runtime.

```powershell
$env:UV_PYTHON_INSTALL_DIR = Join-Path (Get-Location).Path '.runtime\uv-python'
uv python install --no-bin
uv sync --locked --managed-python
uv run --locked python -VV
```

If the installed uv lacks the pinned build, invoke the pinned tooling using `uvx --from uv==0.13.13 uv` in place of `uv`. uv replaces a project virtual environment that uses an incompatible interpreter. To deliberately rebuild only `.venv`, run `uv venv --clear --managed-python` followed by the locked sync.

## First startup

```powershell
uv sync --locked
if (!(Test-Path .env)) {
    (Get-Content .env.example -Raw).Replace('POSTGRES_PASSWORD=', 'POSTGRES_PASSWORD='+[guid]::NewGuid().ToString('N')) | Set-Content -NoNewline -Encoding ascii .env
}
docker compose config -q
docker compose up -d --wait
docker compose ps
uv run --locked --env-file .env python manage.py migrate --noinput
uv run --locked --env-file .env python manage.py createsuperuser
uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8000
```

Compose initializes a fresh `bizanalytic_v2` database and role in its own volume. Keep the generated ignored `.env` private. Use a synthetic admin email and unique development password at the prompt. Admin creation is optional. Visit `http://127.0.0.1:8000/`, `/admin/` and `/health/live/`. Ctrl+C stops the server. The local secret rotates on restart unless you set a local-only `DJANGO_SECRET_KEY`. Local debug defaults on. Keep this server on loopback.

`pyproject.toml` declares Django 5.2, Psycopg binary and Celery with Redis support. The dev group provides pytest, pytest-django and Ruff. Use `uv sync --locked` to reproduce `uv.lock`. For intentional upgrades, run `uv lock --upgrade-package <name>`, review lock changes, sync and run all checks. No global application packages are needed.

## Worker

In a separate terminal from the same directory run

```powershell
$env:DJANGO_SETTINGS_MODULE='config.settings.local'
uv run --locked --env-file .env celery -A config worker --pool=solo --loglevel=INFO
```

Use solo for local Windows diagnostics. Stop the worker with Ctrl+C before the automated broker probe. With the standalone worker running, dispatch using `uv run --locked --env-file .env python manage.py shell -c "from apps.core.tasks import smoke; smoke.delay()"`. Dispatch alone does not prove completion. Set `CELERY_TASK_ALWAYS_EAGER=1` only for local in-process development without Redis. The test settings always run eagerly with a memory broker.

## Verification

```powershell
uv lock --check
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked --env-file .env python manage.py check
uv run --locked --env-file .env python manage.py makemigrations --check --dry-run
uv run --locked --env-file .env python manage.py migrate --check
uv run --locked --env-file .env pytest -q
uv run --locked --env-file .env python manage.py shell -c "from tests.worker_smoke import run; run()"
```

Run in a fresh terminal with `DJANGO_SETTINGS_MODULE` unset so pytest selects test settings. Pytest creates and drops a separate local PostgreSQL test database. To run without services use `uv run --locked pytest -q -m "not django_db"`. The final shell command starts an embedded solo worker, publishes to the dedicated loopback Redis broker and checks the matching success signal. Run it with no competing worker, no other queued jobs and eager mode disabled.

## Shutdown and recovery

`docker compose stop` preserves containers. `docker compose down` removes the stack and keeps named volumes. Restart with `docker compose up -d --wait`. If a port is busy, change `POSTGRES_PORT` or `REDIS_PORT` in `.env` and recreate the services. Defaults are 55432 and 56379. Check the Docker context, health and port bindings before migrations. A changed password in `.env` cannot update an initialized database. Restore the matching local configuration. Do not print resolved secrets in diagnostic output.

**Destructive reset for disposable local V2 only.** Verify the Docker context, project name `bizanalytic-v2-dev` and volume ownership. Back up needed data first. Only if you intend to discard both local database and Redis data, manually run `docker compose down --volumes`. Repeat startup and migrations. This is never part of routine setup.

Without Docker, provision a dedicated local PostgreSQL 17 database and login with test database creation rights, and an independent Redis 7.4 instance bound to loopback. Set `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` and `REDIS_PORT` in the ignored file. Use `127.0.0.1` for the smoke probe. Skip Compose commands. Never point these values to shared or live infrastructure.

## Deployment configuration boundary

Use `config.settings.staging` or `config.settings.production` with separately injected environment variables. Supply a random `DJANGO_SECRET_KEY` of at least 50 characters, comma-separated lowercase `DJANGO_ALLOWED_HOSTS` without ports or wildcards, all five PostgreSQL variables above, an isolated `CELERY_BROKER_URL`, and disjoint absolute `PRIVATE_ROOT` and `STATIC_ROOT`. CSRF origins derive from exact HTTPS hosts. Leave `TRUST_PROXY_HTTPS` off unless the [proxy controls](ARCHITECTURE.md) have been verified. Email stays in memory. P10 must validate the host, storage, TLS and service settings before any deployment.
