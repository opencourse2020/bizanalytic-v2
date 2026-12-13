# P5A ingestion foundation · owner-approved closeout · 2026-12-07

**Implemented, locally verified and owner-approved under P5A-C-FINAL (D-033).** P5A-C authorized work in `D:/django/bizanalytic-v2-backend` on `backend/p5a-ingestion`. The base is the owner-approved P4 merge `bf910d4777883f18f9278313e1974cc9cfa1b6bf`. The backend retained CPython 3.13.18, Django 5.2.20, its dedicated PostgreSQL 17.12 database and its local Redis broker. [Integrated P4 CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47827852878)

## Implementation

| Area | Delivered |
|---|---|
| Persistence | `Dataset`, `SourceFile`, `DatasetVersion` and typed `Shipment` rows. `ingestion.0001_initial` defines the data model and indexes. `0002_version_source_scope` enforces that a version and source belong to the same dataset at the database level. |
| File intake | Workspace-scoped private storage under the existing opaque-key convention. SHA-256 fingerprints surface identical sources within a workspace and verify bytes on processing. Dry-run orphan reconciliation only considers unreferenced reservations older than an explicit cutoff. |
| Parsing | Standard-library CSV supports UTF-8, BOM UTF-16, Windows-1252, quoted fields, and comma, semicolon, tab or pipe. openpyxl 3.1.5 reads bounded XLSX with defusedxml 0.7.1. Their only new transitive package is et-xmlfile 2.0.0. Worksheet selection is explicit when multiple visible sheets exist. OOXML expansion and complexity are checked before loading. Formula and error cells are unavailable and cached formula results are ignored. |
| Normalization and semantics | Confirmed columns, payer, reporting period, single currency, charge definition, and applicable units and clocks. Relational decimal amounts preserve source distinctions and never sum components. Shipment identifiers and directional locations preserve source meaning. |
| Lifecycle | Inspection, optional worksheet selection, mapping, asynchronous validation, review, ready or failed. PostgreSQL locks and persisted job identifiers reject repeated or superseded deliveries. Scope and actor are rechecked at execution. A ready version is immutable through supported workflows. |
| Validation and capabilities | Stable issue codes, bounded examples, source and exclusion counts, explicit partial acceptance, and observation-level coverage. Mixed currencies block finalization. All copies of repeated shipment IDs are excluded from the draft with duplicate or possible invoice-line evidence. |
| Administration and frontend | Permissioned read-only metadata and issue counts. Named, CSRF-protected Django routes and app-local temporary templates. The shared frontend contract and design files stay in their existing worktree. |

## Executed verification

`uvx --from uv==0.13.13 uv` was used as the `uv` command in this worktree.

| Command | Result |
|---|---|
| `.venv/Scripts/python.exe -VV`, `uv lock --check`, `uv sync --locked --check` | CPython 3.13.18. Lock resolved 34 entries and the project environment was current. |
| `uv run --locked --env-file .env python manage.py migrate --noinput` | Both ingestion migrations applied to the dedicated PostgreSQL development database. |
| `uv run --locked --env-file .env python manage.py check`, `makemigrations --check --dry-run`, `migrate --check` | No system issues, missing migrations or pending migrations. |
| `uv run --locked ruff check .`, `uv run --locked ruff format --check .` | Passed. 68 files already formatted. |
| `uv run --locked --env-file .env pytest -q --tb=short` | **69 passed in 23.91 s**. This preserves 39 P2/P4 tests and adds 30 P5A tests. PostgreSQL-backed cases used the dedicated instance and a disposable test database. |
| `tests/test_p5a_worker.py::test_ingestion_worker_via_real_redis` in that suite | The uploaded synthetic source validated through the actual loopback Redis broker and a Celery solo worker with eager mode disabled. The persisted version entered review and had two normalized shipments. |
| Saved synthetic XLSX check | The saved workbook matched the deterministic generator and both visible sheets parsed with their expected independent shipment IDs. [Fixtures](../../tests/fixtures/p5a/README.md) |

Access tests cover anonymous, unverified, suspended and cross-workspace cases, object ID manipulation, the private attachment route, and read-only support permissions. Tests also cover archive and row limits, missing and invalid cells, currency conflicts, duplicate exclusion, loss of authority, missing or changed source, retries, stale worksheet and review confirmations, and concurrent validation and finalization. Hosted CI had yet to run at the local verification checkpoint. Staging/production settings retain the documented HSTS warnings.

### Hosted CI correction

The first hosted run passed lint, Django checks and migrations. It failed only the real ingestion worker test. The full suite reproduced the pending job locally when the broker URL was omitted, as in hosted CI. The test now uses a fresh Redis producer and worker on its own Celery app and queue. Application code is unchanged. The full local suite then passed with the broker URL omitted, **69 passed in 24.27 s**, and Ruff checks passed. [Initial hosted run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/47851064380)

## Boundaries and handoff

- Default limits are 5 MiB source, 32 MiB expanded XML archive, 200 members, maximum 200× member expansion, 12 worksheets, 20,000 data rows, 80 columns, 4,096 characters per cell and 10 preview rows. Workbook XML depth is capped at 64 with a 900,000 element budget. File bytes, rows, columns, worksheet count and archive bytes can be tuned with the corresponding `INGESTION_MAX_*` environment settings. Reverse proxy request limits, concurrency and capacity testing are still P9/P10 work. A straightforward workbook has XML and relationship parts only. It excludes binary embeds, merged data cells, macros and external workbook links.
- Intake and worksheet inspection are synchronous within those limits. Full normalization runs asynchronously. A lost pending job may be retried after two minutes. The local solo worker demonstrates broker delivery. Production worker timeout enforcement and capacity are deferred to deployment verification.
- For stale reservations, use `manage.py reconcile_ingestion_sources --before <past-ISO-timestamp-with-offset>` to audit. Review the count before using `--apply`. This handles only unreferenced intake reservations. Retention and deletion of referenced sources and finalized versions remain governed by the future approved policy.
- The owner approved the supported currencies and canonical units, strict directed lane eligibility, explicit customer acceptance for duplicate exclusions, and immutable finalized versions. File limits are provisional until P9/P10 capacity testing. Confirmed inclusive charges establish all-in eligibility. Unknown, exclusive and component-only amounts remain ineligible for all-in expenditure. Preserve negative adjustments and exclude them from gross charge metrics. P5B must disclose them separately and distinguish gross observed charges from net expenditure. Export numeric Excel identifiers and postcodes as text to preserve leading zeros.
- P5B can use the [analytical data contract](../contracts/ANALYTICAL_DATA_CONTRACT.md) to consume ready-only normalized shipments and consistent coverage. P7C can use the [ingestion contract](../contracts/INGESTION_CONTRACT.md) and [canonical schema](../contracts/CANONICAL_SHIPMENT_SCHEMA.md). Design work, metrics, anomaly algorithms, optimization and later phases remain separate.
- P5A-C-FINAL authorizes publishing P5A, verifying hosted CI, integrating into `develop` and preparing the existing backend worktree for P5B. Implementation starts with the P5B-C prompt.
