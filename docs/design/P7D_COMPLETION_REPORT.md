# P7D-CL completion report

> **Historical record of 2026-12-17.** Every result here belongs to the baseline `3f7a369`, before P8B. CR numbers follow the P6B list. Current status and results: [P7D final frontend report](P7D_FINAL_FRONTEND_REPORT.md).

**Assignment:** P7D-CL — Analytical Results, Optimization, Opportunities and Commercial Report Experience
**Implementer:** Claude Code
**Branch:** `frontend/p7d-reports-opportunities`, a separate worktree created from verified develop `3f7a369bd62e6a2b375269cbf1a85ea52f67953a` (includes the P7C technical integration `bdf4927`)
**State:** local and uncommitted for owner review. Nothing was pushed, merged or opened as a PR.

## 1. Outcome

The analytical journey, the authorized report page, the optimization tool, the opportunity review and their states are now styled production overrides on the P3/P7B design system. All of them run on real routes with synthetic data. Every value comes from the server as delivered. The frontend computes, parses, sums, converts and rounds nothing.

Report CRs that need values the frontend may not derive have reviewable components and a precise backend request. The guided scenario wizard (D-043, D-053) follows the same pattern. The temporary JSON entry stays in place and is clearly labelled. No submission is simulated.

## 2. Work packages

| WP | Delivered | Where |
|---|---|---|
| WP1 | Inventory of routes, contexts and gates; capability boundaries; journey; page, component and state plans. Written before implementation | [Analytical UX specification](P7D_ANALYTICAL_UX_SPECIFICATION.md) |
| WP2 | Polished preparation page that replaces the unstyled `p5b/start.html`. It shows the exact version, records, period, currency, charge basis, readiness, what the data supports and its limitations. It keeps one native CSRF POST with an unchecked `confirm`, and the GET creates nothing. Styled queued, running, failed and complete states; bounded polling (12 × 5 s) with a manual "Check status"; the only retry is the confirmed POST | `templates/p5b/*`, `components/analysis/*`, `static/js/app.js` |
| WP3 | Shared report components: identity and version, interpretation origin and fallback reason, numbered contents, sections, F-number citations with back links, closing advisory, and unavailable/empty/failed states. Diagnostic and advanced kinds stay separate. Adapter-ready KPI grid, comparison table and accessible bar chart with a data table | `templates/p6b/*`, `components/report/*` |
| WP4 | CR-01–CR-10 implementation and dependency matrix; review of the current pdf-1; pdf-2 refinement specification for Codex. Snapshots and the public pair are untouched | [Report presentation specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md) |
| WP5 | Styled scenario history, create (describe → review and confirm) and detail pages: readiness, outcomes with proof status, case navigation, signed differences, infeasible-baseline warning, cohorts. Wizard components for the six D-053 requirements are built and unwired | `templates/p5c/*`, `components/optimization/*` |
| WP6 | Opportunity history, start, register and finding pages: classification with basis, priority, strength, provisional effort, scope, coverage, assumptions, validation, overlap, scenario assessments and adjustments kept separate, "No portfolio total", zero-finding and unknown outcomes, review status apart from outcome | `templates/p5d/*`, `components/opportunity/*` |
| WP7 | Hierarchy, responsive layout (no horizontal scroll at 375 px on 14 pages), print stylesheet, keyboard anchors and focus, progressive enhancement, no added motion, states | `static/css/pages/analysis.css` |
| WP8 | Isolated stack; static checks; full suite; 16 focused tests; real-route browser journeys with 29 screenshots | §4, §5 |
| WP9 | Governance preserved; no backend change | §6 |

## 3. Files

All are new except `static/js/app.js` (one additive block) and `docs/design/COMPONENT_CATALOG.md` (new section and two behaviour entries).

- Templates: `templates/p5b/{start,detail,history}.html`, `templates/p5c/{history,create,detail}.html`, `templates/p5d/{history,start,detail,finding}.html`, `templates/p6b/{detail,generate}.html`, 28 components under `templates/components/{analysis,report,optimization,opportunity}/`.
- Styles and script: `static/css/pages/analysis.css`, `static/js/app.js`.
- Tests: `tests/test_p7d_reports.py`.
- Documents: this report, `P7D_ANALYTICAL_UX_SPECIFICATION.md`, `P7D_REPORT_PRESENTATION_SPECIFICATION.md`, `P7D_BACKEND_HANDOFF.md`, `COMPONENT_CATALOG.md`, `screenshots/p7d/` (29 JPEGs), plus entries in `PROJECT_STATUS.md` and `HANDOFF.md`.

Not touched: models, views, services, forms, middleware, migrations, settings, CI, CSRF, authentication, feature gates, analytics, optimization, opportunity rules, formulas, evidence selection, report assembly, entitlements, providers, `apps/reports/pdf.py`, `docs/samples/`.

## 4. Verification

### 4.1 Environment

Own containers only: `p7d-claude-postgres` (postgres:17-alpine, 127.0.0.1:55471) and `p7d-claude-redis` (redis:7.4-alpine, 127.0.0.1:56471). The shared dev Redis on 56379, Codex's containers, worktree and credentials, and `.env` files were not used. `P7B_HARNESS_REFERRER` was unset; no header rewriting, CSRF exemption or preview route was used.

### 4.2 Static checks and tests (all run on this branch)

| Check | Result |
|---|---|
| `uv lock --check` | Resolved 43 packages |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 169 files already formatted |
| `manage.py check` | No issues |
| `makemigrations --check --dry-run` | No changes detected |
| `migrate --check` | Exit 0 |
| Templates | 175 compile (baseline 135; +40) |
| Baseline full suite before P7D | 486 passed in 254.44 s (some P7D templates were being written while it ran) |
| Focused `tests/test_p7d_reports.py` | 16 passed |
| Full suite with P7D | 502 passed in 252.70 s (486 existing + 16 P7D), run again after the last template and test change. An earlier run gave 502 passed in 252.12 s |
| Worker smoke (`tests.worker_smoke`, local settings, eager off, isolated Redis) | "Redis worker postrun SUCCESS ok" |

The focused tests cover:

- the preparation GET creating nothing and showing the exact version;
- the invalid POST (400) and real CSRF enforcement (403);
- the commercial sandbox promising nothing;
- access boundaries for anonymous users, strangers, production and commerce;
- every status state and failure code, and reuse;
- the complete evidence page;
- report generation: a 400 with a linked `#id_kind` summary that creates nothing, then the diagnostic and advanced report pages, covering citations, origin and the PDF link;
- the public sample document rendering, including its partial-coverage lines kept beside their values, and escaping of every string;
- the optimization review and its 400 summary link, case anchors, and no signatures printed;
- the opportunity start GET and its 400 (`#id_service`, `#id_dependency`), the register, the finding page, radio ids, the 400 summary link and review recording, with no references or signatures printed;
- zero findings;
- the adapter components;
- template compilation and project-override resolution;
- the exact public sample hashes.

### 4.3 Browser evidence

All checks ran in the built-in browser on real routes (`runserver` with local settings and isolated services), signed in as synthetic accounts. Screenshots are in `docs/design/screenshots/p7d/`.

| Journey | Result | Screenshot |
|---|---|---|
| Preparation at 1280 and 375 | Exact version facts, capabilities, limitations, confirm card | 01, 19 |
| Preparation POST without confirm | HTTP 400; summary focused and linked to the field | 02 |
| Queued → running | The page reloaded on its own when the run changed state; repeated GETs seen in the network log | 03 |
| Failed | Mapped message; "Review and start again" goes to the preparation page | 04 |
| Complete | Limitations, stored evidence table, next links | 05 |
| Advanced report | 22 sections, 64 citations, 0 unresolved anchors; origin "Rule-based interpretation" | 06, 08 |
| Citation round trip | F1 → evidence entry marked and focused → "Back to the reference" returns to the exact citation. The landing (88 px below the top, clear of the 66 px bar) was measured with scrolling forced to `auto`, as reduced-motion users get. The smooth-scroll animation does not run in an unwatched browser pane: hash and focus moved, but the animation never finished, so the animated landing was not observed | 07 |
| PDF | 200 `application/pdf`, `%PDF-1.4`, 92,694 bytes. Diagnostic PDF 404, no link | — |
| Diagnostic report | 6 sections, no citations, no origin, "no PDF and no interpretation" note | 09 |
| Optimization scenario and screening | Proof-status chips, readiness, cases, cohorts | 10, 11 |
| Optimization states | Running execution 6: polling made exactly 12 checks, then showed "Still in progress. Refresh the page later to check again." with no 13th request (207 s observed; background-page timer throttling stretched 60 s to about 180 s). Failed execution 7 (`processing_failure`) and 8 (`unsupported_size`) and failed generation 4 show mapped messages, no raw code, no polling, and a review link. These rows were cloned for the check in the synthetic database | 27, 28, 29 |
| Report and opportunity forms | `reports:generate` GET 200, empty POST 400 "Kind: This field is required." with a resolving link. `opportunities:start` GET 200; `service=abc`, `dependency=20001` give 400 with both links resolving and `aria-invalid`. Every `label[for]` resolves. The empty opportunity POST is valid (all fields optional) and created synthetic generation 2 | — |
| Partial coverage | The live synthetic reports have full or zero coverage only. Partial coverage was checked on the public sample document ("1,079 of 1,080 eligible · Partial coverage" rendered beside its value, test) and seen in the pdf-1 sample. **Not seen on a live private route** | 23 |
| Scenario review | Invalid input: 400 with a linked summary; valid synthetic payload: "Confirm the scenario" with the signed revision (not submitted; the seeded execution covers the result page) | 12, 13 |
| Opportunities | "No portfolio total", outcomes by rule, register, finding, review recorded ("Reviewed" chip; priority unchanged); invalid review 400 links `#review-status-0` | 14, 15, 16, 20 |
| Foreign access | As the stranger: 10 owner URLs (preparation, status, reports, PDF, optimization, scenario, opportunities, finding, cross-workspace swaps) all 404 | — |
| Commerce sandbox | Sidebar has no Analyses or Opportunities; preparation renders; running status returns JSON `{"analysis": 2, "state": "running"}` (B-01); complete redirects; optimization and opportunities 404; reports created outside commerce 404 because `reports.services.history` filters through `commerce.permitted_reports`. The report page was seen only under `REPORTS_VERIFY_ADVANCED`, never with a sandbox entitlement. Commerce views render no template | 17 |
| 375 px | No horizontal overflow on 14 P7D pages; contents become a disclosure | 18, 19, 20 |
| No scripts | Server HTML alone: 292 in-page links, 0 unresolved; native POST with CSRF; "Check status" link; retry link; PDF link | — |
| Print | `@media print` rules applied on screen as a stand-in: shell, contents, actions and closing hidden; identity black on white | 21 |
| pdf-1 sample, visual | Pages 1, 5, 8, 20 and 30 viewed in Chromium's PDF viewer from bytes loaded in memory (nothing saved) | 22–26 |

The print check applied the print rules to the screen, not a real print preview. The Playwright suite `tests/browser_p7b.py` was **not run**: Playwright is not installed and was not downloaded. Hosted CI was not run; nothing was pushed.

### 4.4 Defects found and fixed during verification

1. Error summaries on the scenario and review forms were empty (`hide_field_links`); they now name and link the field error.
2. Review radios rendered `id="None"` because the backend field is a select; the page now assigns `review-status-N` ids.
3. Followed anchors landed under the sticky top bar; anchors now have `scroll-margin-top: 5.5rem`.
4. The contents rail did not stick (it had a wrapper of its own height); it is now the grid item and sticks below the top bar.
5. Rule ids wrapped ("OPP-" / "01") in the outcomes grid; they no longer wrap.
6. A reduced-motion rule in `analysis.css` had no effect; it was removed, because `base.css` already covers reduced motion.
7. The failure map now names `processing_failed` and `processing_failure` explicitly; before, both reached the same message through the fallback.

## 5. Coordination with Codex

- Backend adapters B-01–B-16 are in the [backend handoff](P7D_BACKEND_HANDOFF.md). The largest are B-05 (structured report projection for CR-01/04/05/06) and B-07–B-12 (the guided scenario wizard).
- The pdf-2 refinement for CR-08 and CR-10 is specified in the [report presentation specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md#6-pdf-refinement-specification-for-codex). ReportLab and the projection stay with Codex.
- Please run `tests/browser_p7b.py` with these templates. The preparation page keeps the confirm button as the first visible form button.

## 6. Governance

- The feature freezes, the P8A decisions and the PR #7 history are preserved. Production commerce and external AI remain disabled. No route is reachable outside local/test that was not before.
- Public sample identities are unchanged and asserted by a test: `p6b-v2/B/report.json` `74d716d7…66b1b7`, `report.pdf` `29bc532a…daeb54`.
- Untracked and never to be committed: `.claude/`, `deck/`, `docs/design/preview/`, `docs/design/references/` and scratch files.
- No commit, push, PR or merge. Those wait for owner authorization.

## 7. Open owner decisions

1. Approve B-05 (additive structured report projection) and the KPI set for the executive dashboard (CR-01).
2. Approve B-07–B-12 so the guided wizard can replace the temporary JSON entry (D-043, D-053).
3. Decide whether CR-02, CR-07 and CR-09 justify a report assembly change under the freeze.
4. Choose for CR-10: an untagged PDF with the web report as the accessible alternative, or an evaluation of a tagging renderer.
5. Decide whether a refreshed public sample (`p6b-v3`) should follow pdf-2.
6. Approve B-01 and B-02 for the commercial processing page, with P8C owning the offer.
7. Authorize a local commit, a push and a PR for this branch.
