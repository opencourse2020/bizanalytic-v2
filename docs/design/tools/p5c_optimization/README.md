# P5C carrier-allocation prototype generator

This is design tooling, not product code. It builds `templates/optimization/allocation_prototype.html` from real P5C output on synthetic inputs. As a result, the prototype's semantics match allocation-1, scenario-1, optimization-1 and the optimization interface v1.

## The two scripts

**`run_optimization.py`** runs the approved backend pipeline unchanged:
- `apps.analytics.engine.analyze`
- `services.pin`
- `inputs.cases`
- `services.compute`, which calls `screening.screen`, `engine.optimize` and CBC.

Only `ingestion.services.ready_shipments` is replaced, by an in-memory stand-in that returns 170 synthetic shipments. The run needs no database and changes nothing in the backend. It writes three files:
- `evidence_screening.json`
- `evidence_optimal.json` (base scenario plus four sensitivities)
- `evidence_infeasible.json` (Dallas on-time target 95%)

**`gen_prototype.py`** only formats that evidence:
- It parses decimal strings with `Decimal` and rounds once (half-even).
- It divides basis points by 100 for display only.
- It never solves, sums or re-evaluates anything.
- Every label, reference and source value passes through `html.escape`.
- Rows are ordered by planned or historical shipments. This affects presentation only.
- The wizard's form field names are design proposals. The backend owns scenario-1 construction and validation.

## Regenerate

Run both commands from the repository root:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.test"; uv run --locked python docs/design/tools/p5c_optimization/run_optimization.py $env:TEMP\p5c
```

```powershell
python -I docs/design/tools/p5c_optimization/gen_prototype.py templates/optimization/allocation_prototype.html $env:TEMP\p5c
```

## Reproducibility

The run is deterministic: it uses a fixed seed and CBC, a single-threaded deterministic solver. On 2026-12-07 a second run reproduced all three evidence files and the template byte for byte.

The evidence files are not committed.

All names, rates, references and volumes are synthetic.
