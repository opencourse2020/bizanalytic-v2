# P5B frontend handoff report

2026-12-08 · Claude Code → owner, Codex · P3-CL-FINAL · `frontend/p3-design-system`

The P5B report prototype was accepted under D-044. This report records what was delivered, how it was built, and what remains for P6B and P7D. It is not a production report.

## 1. Backend revision consumed

| Item | Value |
|---|---|
| Contracts | metrics-1, evidence-1, screen-1, monthly-1, analytics interface v1 (D-035–D-038) |
| Backend | `develop` `4065611` (P5B), merged into the frontend branch at `a529947`; later `0137d0e` at `bbddd7e` |
| Frontend commit | `188b5d5` "feat(p3): align report prototypes with P5B evidence and document P5C integration" |
| Generator | `docs/design/tools/p5b_report/` (`run_engine.py`, `gen_report.py`, README) |

## 2. Synthetic inputs

The inputs are seeded synthetic shipments that reproduce the ingestion prototype's ready version 2:
- 1,310 raw rows, 1,284 accepted, 26 excluded;
- USD, July 1 – September 30, 2026.

A separate, labelled synthetic run of 44 loads supplies the peer-screening layout example. The main dataset maps no load type, so no peer cohort can form in it.

## 3. Actual outputs

- Gross observed charges: $1,169,012.72.
- On-time rate, charge components and peer screening in the main dataset render "Not available", with the backend's reason. The dataset maps no delivery clock, components or load type.
- A second run on 2026-12-08 reproduced the evidence and the template byte for byte.

## 4. States and sections

**Seven run states:** `#history`, `#start`, `#start-error` (400), `#queued`, `#running`, `#failed` (safe codes only) and `#complete`.

**Sections of `#complete`:**
- scope and limitations, verbatim;
- KPIs with coverage;
- charges, with negative adjustments in their own table;
- charges per unit;
- months and adjacent-month changes within one version;
- carriers and lanes, with truncation lines, unattributed rows and shipment-based concentration;
- delivery, with completion apart from on-time;
- peer screening as "For investigation";
- contract-rate candidates;
- a "Not part of this analysis yet" card.

On 2026-12-08 that card was corrected. P5C allocation scenarios run as a separate conditional flow; opportunities, AI and PDF wait for P5D and P6.

## 5. Contract alignment

The generator architecture and the full set of rendering rules are in the [report prototype specification](REPORT_PROTOTYPE_SPECIFICATION.md). The main points:
- Format only, with `Decimal` and a single half-even rounding.
- `null` renders "Not available" with its reason, never 0.
- Shares of all shipments and shares of identified shipments are labelled apart.
- monthly-1 `percent` is not multiplied again.
- Everything is escaped.

## 6. Verification

| Check | Result |
|---|---|
| Report states | All seven fit 375 px; all 12 report tables fit 1280 px. No duplicate IDs, no unlabelled controls. |
| Escaping | Markup injected into 12 evidence fields rendered escaped. |
| Generator lint | `ruff check` and `ruff format` are clean on `docs/design/tools/`. The 2026-12-08 fixes: import order, an unused import and loop variable, and escaping of the label fallback. Output was unchanged apart from the corrected card. |
| Preview audit (P3-CL-FINAL) | 18 pages × 375/768/1280 px: no overflow, one visible `h1`, no failures in the heuristic contrast check (6,929 text nodes). |
| Repository gates | Lock, Ruff, format, Django check, migration check and 90 non-database tests pass. PostgreSQL tests were not run locally (see the P3 completion report); hosted CI is the gate. |

## 7. Owner decisions recorded (D-046, D-047)

- Metric display labels (`LABELS`) are adopted provisionally, pending backend semantic confirmation.
- Advanced reports may include grouped detail, statistical findings and supported monthly comparisons.
- Source row references are visible only to authorized workspace owners for their own files. They never appear in public reports or unnecessary external AI inputs.
- Codex owns commercially prioritized top-N projections. Claude presents them with truncation disclosure.
- Free and advanced reports share components but consume separate server-authorized projections. The public sample report gets its own layout.

## 8. Remaining work

- **P6B and P7D:**
  - comprehensive synthetic reference dataset;
  - top-N projections;
  - production report presentation;
  - print and PDF integration;
  - Opportunity Intelligence and AI interpretation presentation.
- **P7A:** public sample report layout.
- **Prototype-only copy:** "no load type, so no shipment could join a matched cohort" is hand-written. P7D should show the backend limitation, or Codex adds a reason code.
