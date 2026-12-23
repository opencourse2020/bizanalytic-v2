# P8B advisory infrastructure · acceptance report

## Implementation

`backend/p8b-advisory` starts at the verified P7C closeout, `3f7a369bd62e6a2b375269cbf1a85ea52f67953a`, including technical integration `bdf4927e25bb7701999efee86a23f4da61e7628f`. All P8B changes are local to `C:/Users/akaab/.codex/worktrees/p8b-advisory/bizanalytic-v2`. [Baseline CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49976845790)

Freight and E-commerce Advisory use separate native Django forms and one PostgreSQL lead queue. Prospects can submit anonymously. Eligible signed-in customers can opt in to sharing one exact report. Authorized staff can assign the lead, record qualification and discovery notes, set follow-up dates and record proposal and engagement outcomes. Each accepted staff edit adds a timestamped history entry.

| Area | Implementation and evidence |
|---|---|
| Intake | Existing marketing, pricing and contact CTAs resolve `advisory:inquiry`. Each form includes a signed session- and service-bound submission identifier. Concurrent replay creates one lead and one pair of notification attempts. |
| Database and staff workflow | `apps/advisory/models.py`, `admin.py` and `migrations/0001_initial.py` provide the lead, audit events, constraints, staff permissions, assignment and stale-edit protection. |
| Report privacy | Sharing is unchecked by default. Submission and subsequent staff display use the current report access policy. The additional staff permission grants only report ID, type and creation date. An ordinary inquiry stores no report reference. |
| Notifications | Local in-memory email provides an acknowledgement and staff notice after commit. Failed, disabled and ambiguous delivery states are visible for review. Message bodies omit inquiry text and report data. |
| Contracts and decisions | [Advisory workflow, model and consent](../contracts/P8B_ADVISORY_CONTRACT.md) · [Frontend route and form handoff](../contracts/P8B_FRONTEND_HANDOFF.md) · [Owner decision register](../product/P8B_OWNER_DECISIONS.md) |

## Local acceptance checks

The checks used CPython 3.13.18, Django 5.2.20, uv 0.13.13, worktree-local storage, disposable PostgreSQL test databases, a dedicated loopback Redis broker and isolated email. The browser cases ran separately from the main regression suite.

| Check | Observed result |
|---|---|
| `uv sync --locked`, `uv lock --check` | Lock consistent, 43 packages resolved |
| `uv run --locked ruff check .`, `uv run --locked ruff format --check .` | Both passed, 177 files passed the formatter check |
| `python manage.py check`, `makemigrations --check --dry-run`, `migrate --noinput`, `migrate --check`, `showmigrations advisory` under the locked environment | System check passed. PostgreSQL applied `advisory.0001_initial`. Migration drift and unapplied-migration checks passed. |
| `uv run --locked --env-file .env pytest -q tests/test_p8b_advisory.py --tb=short` | 11 passed in 9.46 s. Coverage includes both services, concurrent replay, invalid submissions, rate limits, staff permissions, consent and entitlement checks, notifications and database constraints. |
| `uv run --locked --env-file .env pytest -q --tb=line --junitxml=.runtime/p8b-regression.xml` | 497 passed in 288.76 s, including all 486 baseline regressions and 11 P8B cases. Zero skipped, failed or errored. |
| `uv run --locked --env-file .env --with playwright==1.66.0 python -m pytest -q -s tests/browser_p8b.py tests/browser_p7b.py --tb=short` | 3 passed in 32.33 s. JavaScript-disabled Chromium followed both marketing CTAs, submitted native CSRF-protected forms and reached confirmation. The existing Chromium customer workflow and trusted HTTPS Firefox regression passed. |
| `uv run --locked --env-file .env python manage.py shell -c "from tests.worker_smoke import run; run()"` | Non-eager Redis/Celery worker returned `postrun SUCCESS ok`. |

The first full run passed 496 tests and exposed a contact-page expectation from before advisory activation. The updated real-route test verifies both inquiry links when the adapter is mounted and the configured contact email when intake is unavailable. The P7A preview harness retains its fallback coverage. The existing marketing and contact templates required no edits.

## Owner acceptance and release boundaries

PD-09 and FR-CON-001/002 establish the service and consent requirements. The owner approved current required fields and workflow, the provisional qualification bands and rate budgets, and the limited report-metadata consent scope. Consent withdrawal, retention and production notification policies remain deferred. P8C owns final presentation. P9/P10 retain production mail, proxy, capacity and accessibility verification.

For synthetic local review, run `uv run --locked --env-file .env python manage.py runserver 127.0.0.1:8003` in the P8B worktree. Start at `/freight-advisory/` or `/ecommerce-advisory/`. Authorized staff use `/admin/advisory/lead/`.

Both feature freezes and P8A commercial policies remain in effect. The owner authorized controlled publication and integration subject to local, browser and hosted verification. Production activation remains disabled.
