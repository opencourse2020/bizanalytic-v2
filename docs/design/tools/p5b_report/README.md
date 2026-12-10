# P5B report prototype generator

Design tooling, not product code. It builds `templates/reports/report_prototype.html` from real P5B engine output on synthetic shipments, so the prototype's semantics match metrics-1, evidence-1, screen-1 and monthly-1 exactly.

- `run_engine.py` calls `apps.analytics.engine.analyze` read-only on seeded synthetic records and writes `evidence_q3.json` and `evidence_screen.json`. It changes nothing in the backend and needs no database.
- `gen_report.py` only formats that evidence. It parses decimal strings with `Decimal`, rounds once (half-even) and never recalculates a figure. Every label, ID and source value passes through `html.escape`.
- It also draws the report's data visuals (charges per unit, months, carriers, lanes) from the same evidence. The only arithmetic is geometry: each bar's length is its value divided by the largest value on that scale. The tables stay below every visual.

Regenerate after an engine or registry change, from the repository root:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.test"; uv run --locked python docs/design/tools/p5b_report/run_engine.py $env:TEMP\p5b
```

```powershell
python -I docs/design/tools/p5b_report/gen_report.py templates/reports/report_prototype.html $env:TEMP\p5b\evidence_q3.json $env:TEMP\p5b\evidence_screen.json
```

The run is deterministic (fixed seed): on 2026-12-07 a second run reproduced both evidence files and the template byte for byte. The evidence files (about 1.6 MB) are not committed.
