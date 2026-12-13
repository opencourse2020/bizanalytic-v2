# P5B deterministic freight analytics · 2026-12-07

Implemented, locally verified and owner-approved under P5B-C-FINAL (D-037 and D-038) on `backend/p5b-analytics` in `D:/django/bizanalytic-v2-backend`. The approved P5A baseline is [develop merge 2a730ab](https://github.com/opencourse2020/bizanalytic-v2/commit/2a730abc8f8c30c2db22c073de93bfdcfb0e6b4e) with [successful integration CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47852428827). At the local verification checkpoint P5B was unstaged and hosted results were pending. P3 ownership is unchanged.

## Delivery

- A/B cover reconciliation, observed gross, adjustments, distribution, daily/monthly spend and paired exposure rates. C/D cover exact labels, strict directed lanes, mix, identified shipment concentration, HHI and matched mean differences. E separates status completion, conflicts and clock-based delivery. F separates base, fuel, accessorial and other charges from total. G screens matching cohorts. H compares successive shipment months and reconciles volume and unit/mix changes when fully covered.
- [76 definitions](../contracts/ANALYTICAL_METRIC_REGISTRY.md) include an explicit unavailable contract difference. Only nonnegative confirmed inclusive totals support gross. Signed adjustments stay separate. Gross is never a net claim. Components never reconstruct totals. Absent evidence suppresses affected figures.
- [Evidence-1](../contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) pins input identity, methods, semantic options, limits and provenance. Interpolated quartiles use 1.5 IQR fences from eight rows. Modified median deviation screening uses 3.5 from nine rows. Skip zero spread. The owner approved exact peer matching and accepted the thresholds provisionally. Evaluate screening coverage during the pilot. Sparse data, skew, omitted service terms and mix restrict interpretation.
- [AnalyticalRun](../../apps/analytics/models.py) uses PostgreSQL relationships, a unique request signature and JSONB snapshots. Migration 0001_initial adds run state and constraints. 0002_protect_runs verifies scope and blocks changes to completed rows and pinned inputs. No shipment or ingestion schema changed.
- [Services](../../apps/analytics/services.py) use ready_shipments, shared capability predicates, identifier-only Celery messages, two transactional state checks and a fresh attempt on retry. Active ownership is rechecked before publication. The [private interfaces](../contracts/ANALYTICS_INTERFACE_CONTRACT.md) use CSRF, scoped queries, no-store responses and local/test settings only.
- No dependencies changed. PostgreSQL handles authorization, bounded ordered projection, locking and durable evidence. Python Decimal, sorted quantiles and standard-library collections reuse observations across eligibility rules. Separate SQL aggregates would duplicate predicates and still need matched records for screening. pandas, NumPy and SciPy provide no necessary method here.

## Local checks

Windows AMD64, standard CPython 3.13.18, Django 5.2.20, dedicated loopback PostgreSQL and Redis. Commands below use `uvx --from uv==0.13.13 uv` for `uv`. Tests used a disposable PostgreSQL test database and synthetic data.

| Command | Actual result |
|---|---|
| `.venv/Scripts/python.exe -V`, `uv lock --check`, `uv sync --locked --check` | 3.13.18, 34 lock entries resolved, 33 installed packages checked, no changes |
| `uv run --locked --env-file .env pytest -q --tb=short` before implementation | 69 passed in 24.10 s |
| `uv run --locked --env-file .env python manage.py makemigrations analytics`, then `uv run --locked --env-file .env python manage.py migrate analytics --noinput` | Generated initial migration, added the PostgreSQL guard and applied both migrations |
| `uv run --locked --env-file .env python manage.py` with `check`, `makemigrations --check --dry-run`, `migrate --check`, `showmigrations analytics` | Zero issues, no changes, no pending migrations, both marked applied |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed, 84 files formatted |
| `uv run --locked --env-file .env pytest -q --tb=short` after implementation | **101 passed in 34.36 s** including 69 regressions and 32 new tests |
| `uv run --locked --env-file .env pytest -qs tests/test_p5b_metrics.py::test_registry_and_representative_load` | 1 passed in 0.76 s. Engine 0.692 s for 20,000 generated shipments, ten labels, one lane and one day. Gross 1,010,000. Compact evidence 604,084 bytes. |

[Calculation checks](../../tests/test_p5b_metrics.py) use independent expected values including 300 / 100 = 3 per mile versus an individual mean near 6.111, identified HHI 5/9, and a 1,000 observation above an IQR fence of 108. [Lifecycle checks](../../tests/test_p5b_runs.py) include a real Redis producer and solo worker with eager execution disabled. The worker persisted a completed result with 0.5 on-time rate. Concurrent delivery produced one completion and one stale return. Tests also cover broker failure, retries, authority revocation, immutable evidence, CSRF and cross-owner isolation.

## Remaining gates

The timing excludes database reads, queue time, serialization and persistence. High-cardinality detail is bounded and disclosed. Flagged rows retain method-specific evidence. Local results establish no production capacity. Validate budgets, worker loss, retention and concurrency at P9/P10. Current comparisons stay within one version. No contractual equivalence, causal inference or savings claim follows from these calculations.

The owner approved metrics-1, evidence-1 and analytics interface v1, including financial semantics and weighted aggregation. Label HHI as shipment-based. Expenditure-based HHI is a future option. Completion rate does not establish carrier failure. Current group limits are provisional. Address commercially prioritized top-N projections before final report release. Contract discrepancies remain unavailable without commercial equivalence.

P5C must obtain complete authorized inputs and independently confirmed operational feasibility. Truncated evidence cannot supply a complete optimization input. P5D can reference findings. P6 can consume minimized, versioned facts. P7D has an additive interface for coordination. No subsequent phase, commercial entitlement or production exposure is implemented. Production analytics stays disabled pending approved reporting and entitlement integration. P5C implementation awaits P5C-C.
