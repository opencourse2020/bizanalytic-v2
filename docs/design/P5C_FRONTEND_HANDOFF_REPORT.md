# P5C frontend handoff report

2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system`

This is a limited design checkpoint authorized in "P5C Frontend Coordination and Limited Optimization Prototype". It is not P7D. Nothing here is production-ready:
- There is no route, view, form or API.
- The prototype is a static template.
- All data is synthetic.

## 1. Backend revision consumed

| Item | Value |
|---|---|
| Backend | `develop` `0137d0e` (merge of `backend/p5c-optimization` `ffbdbae`) |
| Frontend merge | `bbddd7e` "Merge branch 'develop' into frontend/p3-design-system"; hosted CI passed |
| Preceding commit | `188b5d5` "feat(p3): align report prototypes with P5B evidence and document P5C integration" |
| Contracts | allocation-1, scenario-1, optimization-1, optimization interface v1 (D-042, D-043) |
| Solver | PuLP 3.3.2 with bundled CBC 2.10.3, one thread, from the lock file |

Backend code was imported and called, never modified. The only substitution is the database read (`ready_shipments`), which is replaced by an in-memory stand-in.

## 2. Synthetic inputs

The tool is `docs/design/tools/p5c_optimization/run_optimization.py`, with seed `20270101`. The workspace is "Rhodes Freight Co." (synthetic). Currency is USD.

**History** covers Oct 1 – Dec 31, 2026, with 170 shipments. P5B `analyze` runs first.

| Exact group | Carriers (rows) |
|---|---|
| Chicago, IL → Dallas, TX · truckload · dry van · 40,000 lb · 925 mi | A 30, B 18, C 12 |
| Chicago, IL → Atlanta, GA · dry van · 38,000 lb · 716 mi | A 22, B 14 |
| Joliet, IL → Indianapolis, IN · reefer · 36,000 lb · 203 mi | B 16, C 10 |
| Gary → Columbus | A 18 (one carrier, so no alternatives) |
| Memphis LTL | 12 singleton groups |
| Unmatchable | 18 (9 no load type, 5 no carrier, 4 no destination region) |

**Scenario** covers Jan 1 – Mar 31, 2027. Network totals: A 70, B 60, C 40, E 25.

| Group | Demand | Service | Offers (cost · source · capacity · extra · quality · baseline) |
|---|---|---|---|
| Dallas | 64 | target 92.00%, qualification 85.00% | A $2,610 · quote · 40 · share ≤ 60% · 93.00% · 34<br>B $2,725 · contract · 30 · minimum 12 · 96.00% · 18<br>C $2,580 · quote · 20 · — · 88.00% · 12 |
| Atlanta | 40 | target 90.00%, qualification 85.00% | A $2,050 · quote · 30 · 91.00% · 24<br>B $1,995 · contract · 20 · 94.00% · 16<br>E $1,960 · quote (new carrier) · 15 · 90.00% · 0 |
| Indianapolis | 28 | Not applicable | B $905 · contract · 20 · minimum 8 · 17<br>C $940 · quote · 20 · 11 |

**Sensitivities** (one field each):
1. Dallas C cost $2,700.
2. Atlanta E capacity 5.
3. B network total 40.
4. Dallas target 94.40%.

**Infeasible run:** the same scenario with the Dallas target at 95.00%.

## 3. Actual outputs

The command printed `ok 170 screening optimal ['optimal'x5] infeasible`. A second run reproduced all three evidence files and the generated template byte for byte.

**Screening (level 1).** 170 accepted, 152 in an exact group, 3 groups with alternatives out of 16. Historical observed gross is $323,881.83. Dallas carrier means are A $2,652.23, B $2,753.43 and C $2,593.59, a spread of $159.84 (descriptive).

**Base scenario (level 2, conditional; signature prefix `d27b828127d1`):**
- Outcome: optimal, proven by the solver.
- Comparison: conditional.
- Modeled baseline: $275,595.00.
- Scenario: $272,990.00.
- Difference: +$2,605.00 (+0.95%).
- Baseline meets every limit.

Changes by group:
- Dallas: A −2, B −6, C +8. B is held at its 12-shipment minimum.
- Atlanta: A −19, B +4, E +15.
- Indianapolis: B +3, C −3.

These were checked against hand calculations: the base difference of 2,605, and Dallas going from 168,750 to 167,820.

| Sensitivity | Outcome | Comparison | Difference |
|---|---|---|---|
| Dallas C cost $2,700 | optimal | conditional | +$2,185.00 (+0.79%) |
| Atlanta E capacity 5 | optimal | conditional | +$1,705.00 (+0.62%) |
| B network total 40 | optimal | infeasible_baseline | +$2,185.00 (+0.79%) |
| Dallas target 94.40% | optimal | infeasible_baseline | **−$415.00 (−0.15%)** |

**Infeasible run (signature prefix `7610a89dad24`).** The outcome is infeasible, with the diagnostic "Joint constraints are infeasible. Review service, capacity and commitments together." No difference is reported. The baseline is shown with "Service target not met", because the baseline's modeled on-time rate is 92.91% against the 95.00% target.

## 4. States delivered

The preview is `docs/design/preview/allocation.html`; the template is `templates/optimization/allocation_prototype.html`. Deep links use `#readiness`, `#configure`, `#results` (the default) and `#infeasible`.

1. **Shipment groups (`#readiness`).**
   - KPIs for accepted, grouped and alternative groups, plus historical gross with its own period.
   - A screening-only callout.
   - The group table: a readable lane label with the hash kept as an 8-character code (the full hash is in `title`), a rowgroup checkbox, and nested carrier rows.
   - Pagination defaults to 10 per page with a 10/20/30 page-size choice, "Page 1 of 2", and the selected groups and shipments counted across all pages (updated 2026-12-08).
2. **Configure scenario (`#configure`).** A 7-step wizard, with all steps shown at once for review:
   - plan scope;
   - demand and service, as percentages with "On-time rate" or "Not applicable";
   - carrier offers per group: every optional limit is an explicit "Not applicable" or "Limit" choice, and the rate source is shown read-only;
   - network capacity;
   - sensitivities;
   - review, with the exact `ScenarioForm` confirm label.
3. **Results · optimal (`#results`).**
   - The outcome chip, then KPIs: modeled baseline, scenario, conditional difference and baseline feasibility.
   - A callout: conditional and not realized; transition costs not included and unknown; modeled on-time is not a guarantee.
   - The allocation table: baseline, scenario with its change, share, capacity room, above commitment, dependency room.
   - The network table and the scope block: solver, pins, limits, coverage, and historical gross kept apart.
   - Sensitivities with signed differences and the infeasible-baseline note.
   - "Before you act on this" (level 3 requirements), then assumptions and limitations.
4. **Results · infeasible (`#infeasible`).**
   - An error summary with the diagnostics.
   - KPIs show "Not available".
   - The baseline allocation with its breach, plus network and scope.
   - "Edit inputs as a new version".

**Not drawn**, deferred to P7D: queued and running, feasible (not proven optimal), time limit, failed, the 400 validation error, and insufficient evidence. The real run did not produce them, and none of them is to be invented.

**Homepage revision** (`templates/marketing/homepage_prototype.html`):
- The headline and supporting copy are as recommended; the title and meta are updated.
- The annualized ranges ($46K–$61K and $12K–$19K), "$1.84M in spend" and "7 candidates" are removed.
- The hero shows the real base scenario: "$2,605 lower modeled cost than the current split, for one quarter at the rates supplied · not a realized saving", with transition costs "Unknown".
- Pipeline step 03 shows "$1.17M observed" (P5B gross, credits apart). Step 04 is now "Model · carrier scenarios", replacing "Rank".
- "Anatomy of a result" labels observed figures (60 Dallas loads), descriptive ones ($159.84 spread, carrier means) and modeled ones (8 loads moved to C within capacity, the commitment and the 92% target), and states that unknown costs are not treated as zero.
- The house rules are rewritten: "A modeled difference is conditional. It is never called a saving."
- Every figure carries the synthetic tag.

## 5. Contract alignment

| Rule | How the prototype meets it |
|---|---|
| No realized, annualized or recovery claim | "Conditional difference", "not a realized saving", one planning period only; nothing is annualized |
| Unknown costs are not zero | "Transition and implementation costs: not included, unknown" on both result states and the homepage |
| Modeled service is not guaranteed | "Modeled on-time rates are weighted expectations … not a delivery guarantee" |
| Negative and zero differences are kept | −$415.00 is shown with a Unicode minus. Zero renders as "$0.00 no modeled difference" (supported by the formatter, but not produced by this run) |
| Infeasible baseline | Shown before any difference; no equivalent saving is claimed |
| Historical gross is kept apart | It has its own period and population and never supplies a cost |
| `na` constraints | An explicit choice, rendered as "—" with visually hidden "Not applicable" |
| The backend owns scenario-1 | The wizard collects structured values; field names are proposals; percentages are converted to basis points by the backend |
| Group hashes are kept | The canonical hash stays visible as a code. The readable label comes from `definition` only, not reconstructed |
| Offer source values | Confirmed by Codex on 2026-12-08 as `quote`, `contract` and `hypothesis`. A select shows "Carrier quote", "Contract rate" and "Hypothesis (rate not yet quoted)" and posts the canonical tokens unchanged. The rate-change sensitivity shows the source the backend set (`hypothesis`) |
| P5D links | None; no live navigation to opportunities |
| No frontend solving | Nothing is computed in JavaScript; the generator only formats evidence |

## 6. Tests and actual results

| Check | Result |
|---|---|
| `uv lock --check` | Resolved 35 packages |
| `ruff check .` / `ruff format --check .` | All checks passed / 97 files already formatted |
| `manage.py check` / `makemigrations --check --dry-run` | No issues / No changes detected |
| `pytest -q -m "not django_db"` | 90 passed, 54 deselected (database tests need Codex's PostgreSQL; none were created) |
| `ruff check` / `ruff format --check` on `docs/design/tools/p5c_optimization` | Clean, after removing an unused loop variable (B007) and formatting both scripts. Their outputs were unchanged byte for byte. One import-order finding remains in the committed `p5b_report/gen_report.py`; `docs/` is outside the gate. |
| Preview audit, 18 pages × 375/768/1280 px | No horizontal overflow and exactly one visible `h1`. The heuristic contrast check (WCAG 1.4.3 thresholds) found no failures in 6,929 text nodes across all states (36 skipped on gradients). This is an aid, not a certification. No keyboard or screen-reader pass was run in this session. |
| Homepage after the final copy edits, 375/768/1280 px | No overflow, one `h1`, no duplicate IDs |
| Allocation, 4 states × 3 widths | No overflow, no duplicate IDs, no unlabelled inputs |
| Escaping | `<script>` and `<img onerror>` injected into a source reference and an assumption came out escaped (3 and 2 occurrences, 0 raw) |
| Reproducibility | Evidence ×3 and the template are byte-identical on a second run |
| Homepage without JavaScript | Scripting off (sandboxed iframe): all 5 hero lines have opacity 1 at 0.5 s, from the base layout's `<noscript>` style. |
| Homepage when `app.js` fails | With the `app.js` tag removed, the lines are hidden at 1 s and all visible by 3.5 s. A new CSS failsafe in `motion.css` brings them in at 2.5 s. Checked twice. |

**Fixes made during verification:**
- Absolutely positioned visually hidden text inside `.table-responsive` widened the page at 375 and 768 px. `.table-responsive { position: relative; }` now anchors it.
- A long homepage card label overflowed at 375 px; it was shortened.
- The hero's range of sensitivity results was removed, because two of the four sensitivities have an infeasible baseline. It now reads "4 what-if sensitivities shown with their own results".

## 7. Screenshots

The screenshots are in `docs/design/screenshots/p5c/`:

| File | Shows |
|---|---|
| `01-homepage-hero-1280.jpg` | Homepage hero |
| `02-homepage-anatomy-1280.jpg` | Homepage "Anatomy of a result" |
| `03-allocation-groups-1280.jpg` | Shipment groups |
| `04-allocation-configure-1280.jpg` | Configure scenario |
| `05-allocation-results-1280.jpg` | Results, optimal |
| `06-allocation-infeasible-1280.jpg` | Results, infeasible |
| `07-allocation-results-375.jpg` | Results, optimal, at mobile width |

## 8. Remaining questions and blockers

**Update 2026-12-08.** Codex answered questions 1–5 in HANDOFF ("P5C/P5D contract answers"). The owner approved the answers as P7D requirements under P5D-C-FINAL. The prototype now follows answers 1, 3 and 5 where a static page can; P7D implements all six (see section 9). The original questions are kept below.

1. **Offer source enum (Codex).** The code accepts `quote`, `contract` and `hypothesis`, but these are unconfirmed for customers. The UI shows the value read-only until they are confirmed.
2. **Readable group projection (Codex).** Which `definition` fields are guaranteed, which may be null, and the wording of directional lane labels. The prototype uses origin → destination, mode, equipment, weight and distance.
3. **Wizard field names (Codex).** All names are proposals; the backend assembles scenario-1.
4. **Percent to basis points (Codex).** Conversion and rounding happen on the backend. The prototype accepts at most 2 decimals.
5. **Pagination (Codex).**
   - Page 2 is drawn but not functional.
   - Groups need server-side ordering, 10 per page, and a selection that persists without changing the population.
   - Ordering by demand is presentation only.
6. **States not produced** (feasible, time limit, failed, insufficient evidence, 400, queued and running). They are deferred to P7D.
7. **Other pages still show pre-contract figures.** The dashboard KPI "$118K–$156K", the opportunities page and the report's "Not part of this analysis yet" card were out of scope for this checkpoint. They remain labelled pre-contract illustrations until P5D-C.
8. **Mixed synthetic periods on the homepage.** "$1.17M observed" comes from the P5B Q3 dataset. The hero and anatomy come from the P5C Q4 history and Q1 plan. Each is labelled, but they are not one dataset.
9. **Homepage link to the allocation prototype.** It works in the preview only. A public route needs P7 and an owner decision.

## 9. Approved P7D requirements (2026-12-08)

These come from Codex's six P5C/P5D answers and the owner's P5D update. P7D implements them; the prototype shows only what a static page can.

1. **Scenario construction.**
   - Django forms and formsets collect the business inputs. A backend adapter builds and validates the exact scenario-1 envelope through the existing validator.
   - Browser checks are hints only.
   - Any change invalidates confirmation, and the signed revision is checked again on POST.
2. **Percentages.**
   - Plain text with up to two decimals, 0–100 inclusive, converted exactly with `Decimal` × 100: 95.25% becomes 9525, 0.01% becomes 1.
   - 95.251% and 100.01% are rejected, never rounded.
   - Zero, an explicit "Not applicable" and an omitted optional P5D target stay three distinct states.
3. **Group labels.**
   - The lane label reads city, region, postal, country → the same for the destination, skipping blank parts and keeping direction.
   - Attributes come from `definition`; missing ones stay unavailable.
   - `group_id` is the only selection value. Labels can collide and are never used to rebuild identity.
4. **Offer source.** The canonical tokens are `quote`, `contract` and `hypothesis`, in one backend-owned choices definition. The page shows friendly labels and posts the tokens unchanged.
5. **Pagination.**
   - Pages of 10 (default), 20 or 30.
   - Order: descending observed carrier gross (`Decimal`), then eligible rows, then canonical key. This orders by exposure only, never by saving or feasibility.
   - Carrier rows nest under each group in stable label order.
   - Selections and offers persist in a private server-side draft across pages.
   - Totals are never computed from the current page.
6. **Optimization references.**
   - From a modeled opportunity finding, "View supporting optimization" opens that exact execution and case (`?case=0` is the base), with a return link to the finding.
   - Hidden for non-modeled findings.
   - A missing or incompatible source shows a generic unavailable state and is never redirected.
   - Never the latest run, never a silent default to the base.

## 10. Git status

Branch `frontend/p3-design-system`, based on `bbddd7e`; nothing pushed or merged.

**Committed on 2026-12-08** on the owner's authorization ("Commit the P5C prototype and homepage revision"), as a single commit on top of `bbddd7e`.

Modified:
- `static/css/components.css`
- `static/css/motion.css`
- `templates/marketing/homepage_prototype.html`
- `docs/design/preview/render_previews.py`
- `docs/design/preview/_audit_runner.js`
- `HANDOFF.md`, `PROJECT_STATUS.md`, `docs/design/UX_PROTOTYPES.md`

New:
- `templates/optimization/allocation_prototype.html`
- `docs/design/tools/p5c_optimization/` (README, `run_optimization.py`, `gen_prototype.py`)
- `docs/design/screenshots/p5c/`
- this report

**Untracked generated previews** from earlier sessions are also present: `docs/design/preview/*.html`, `preview/static/` and `docs/design/references/`. They were left out of the commit.

Not touched: models, views, forms, settings, migrations, URLs, dependencies, CI, backend optimization code and the backend worktree.
