# P5C mathematical freight optimization · 2026-12-07

Implemented, locally verified and owner-approved under P5C-C-FINAL (D-042 and D-043) on `backend/p5c-optimization` in D:/django/bizanalytic-v2-backend. The starting commit is `4065611e63684c8b68c2ead02553e3eb1589eb08`, the owner-approved P5B merge with [passing integration CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47926969680). At the local verification checkpoint, P5C changes were unstaged and unpublished.

## Model and evidence

- [allocation-1](../contracts/OPTIMIZATION_MODEL_SPECIFICATION.md) minimizes inclusive cost for integer shipments subject to demand, eligibility, local and shared capacity, minimum commitments, share limits, carrier qualification and weighted service. Recompute constraints and costs independently of CBC. Record signed differences against identical modeled demand and prices, including negative results and explicit baseline violations.
- [scenario-1](../contracts/OPTIMIZATION_SCENARIO_CONTRACT.md) screens every authorized READY observation using P5B exact peers. Tests recover all 101 labels where the analytical projection displays 100. Historical alternatives provide descriptive Level 1 evidence. Explicit confirmation supports Level 2. Level 3 requires independently provisioned references bound to the exact request. Only synthetic review records were tested. Actual document verification is external, and the register defaults to empty.
- [optimization-1](../contracts/OPTIMIZATION_EVIDENCE_CONTRACT.md) records the historical population separately from the modeled selection, constraints, baseline, utilization, slack, proof status and each sensitivity. No cost extrapolation or procurement action follows.
- [Private interfaces](../contracts/OPTIMIZATION_INTERFACE_CONTRACT.md) provide local/test-only screening, JSON entry, signed review, confirmation, history and results. CSRF, escaped rendering, workspace scoping and reauthorization protect every request and publication.
- Scenario combines immutable configuration and input version. Execution combines attempt lifecycle and completed JSONB evidence. PostgreSQL migrations 0001_initial and 0002_guard enforce relationships, evidence consistency and update protection. One signature reuses one execution. A new attempt replaces failed or stalled work. Redis messages carry identifiers. Two transactional locks guard claim and publication. Worker soft/hard limits are 90/110 seconds. Stale recovery is available after five minutes.

## Solver choice and limits

The trial PuLP 4.3.1 CBC extra provided cbcbox 2.929 whose executable reported Devel (unstable). Removed the trial packages and pinned PuLP 3.3.2 with bundled CBC 2.10.3 using uv. This is the only new lock entry. Package metadata identifies PuLP as MIT and the bundled CBC license file identifies EPL 1.0. Retain applicable notices on redistribution. No additional solver backend.

Windows AMD64, CPython 3.13.18 and the native Linux x86-64 executable under Ubuntu WSL solved the synthetic single-cohort problem. The Linux test used the same generated MPS and returned scaled objective 1,512,340. Full Linux Django CI and deployment testing remain pending. CBC is a legacy bundled release. Reassess binary maintenance and platform support before deployment.

The 200-variable test initially caught sparse CBC output. The verifier rejected missing variables. Requesting full solution output fixed the issue without imputing missing zeros. Small problems use hand-calculated values and exhaustive two-cohort enumeration. Controlled doubles exercise time limits, feasible incumbents, unavailable solver and bad integer/objective results.

Conservative ceilings are 30 cohorts, 200 offers/variables, four one-at-a-time sensitivities and five seconds per CBC solve. At most five solves with a two-second watchdog margin each leave time for source and database work. The 200-variable benchmark exercised the variable ceiling. The cohort and runtime budgets are provisional. Reject oversized requests. Production capacity, hard worker interruption and retention need P9/P10 review.

## Executed verification

Use `uvx --from uv==0.13.13 uv` for uv. Tests used synthetic records, disposable PostgreSQL and loopback Redis.

| Command | Actual result |
|---|---|
| `.venv/Scripts/python.exe -V` and `uv run --locked --env-file .env pytest -q --tb=short` at entry | 3.13.18 and 101 passed in 38.12 s |
| `uv lock --check` and `uv sync --locked --check` | 35 entries resolved, 34 installed packages checked, environment current |
| `uv run --locked --env-file .env python manage.py makemigrations optimization` then `uv run --locked --env-file .env python manage.py migrate optimization --noinput` | Initial migration generated, custom guard added and both applied |
| `uv run --locked --env-file .env python manage.py` with `check`, `makemigrations --check --dry-run`, `migrate --check`, `showmigrations optimization` | Zero issues, no drift or pending migrations, both applied |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed, 97 files formatted |
| `uv run --locked --env-file .env pytest -q --tb=short` | **144 passed in 60.06 s**, including 101 regressions and 43 new cases |
| `uv run --locked --env-file .env pytest -qs tests/test_p5c_math.py::test_benchmark` | Optimal 4,030.8500 in 0.219 s for 25 cohorts, 200 variables, 250 shipments. Includes model, process and verification. Excludes queue, ingestion and database time. |
| `wsl -d Ubuntu -- .venv/Lib/site-packages/pulp/solverdir/cbc/linux/i64/cbc <temporary-synthetic.mps> -solve -quit` | Optimal with CBC 2.10.3. Temporary file removed. |

The documented JSON example produced baseline 201.2340, optimum 151.2340 and conditional difference 50.0000. Reducing A capacity to two changed modeled cost to 181.2340 and difference to 20.0000. [Mathematical tests](../../tests/test_p5c_math.py)

The real worker test started a Celery solo worker on an isolated Redis queue with eager mode disabled, invoked CBC and persisted the validated 151.2340 result. Concurrent duplicate deliveries produced one completion and one stale response. Tests cover account closure, suspension during computation, wrong scope, stale attempts, retries, input and completed evidence mutation. [Lifecycle tests](../../tests/test_p5c_runs.py)

## Owner acceptance

The owner approved allocation-1, scenario-1, optimization-1 and the optimization interface, including integer carrier allocation, independent verification and four-decimal rate precision. PuLP 3.3.2, CBC 2.10.3 and current resource limits are provisional. Linux CI, solver maintenance, licensing and deployment verification remain release requirements. Exact peer matching is approved subject to pilot coverage evaluation.

Level 2 conditional modeling is the normal self-service capability. Level 3 requires independently documented operational evidence. JSON scenario entry is temporary and P7D must provide a guided scenario configuration wizard. Exclude transition costs unless separately supported and preserve unknown implementation costs as unknown. Conditional differences never establish realized savings. Verify hard worker interruption recovery in P9/P10. Production access remains disabled pending approved reporting and entitlement integration.

## Handoff

P5D can reference conditional evidence and baseline feasibility. P6 can project authorized facts with limitations and proof status. P7D can coordinate final forms and results using the interface contract. P5C-C-FINAL authorizes publication and integration after hosted checks. P5D implementation awaits P5D-C.
