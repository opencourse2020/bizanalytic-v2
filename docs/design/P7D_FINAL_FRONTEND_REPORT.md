# P7D final frontend report

**Assignment:** P7D-CL-FINAL · Claude Code · 2026-12-24
**Branch:** `frontend/p7d-reports-opportunities`
**Status:** Stage B complete; waiting for owner acceptance. P7D is not closed. [Go to Stage B](#stage-b)

## Stage A

History, as recorded on 2026-12-23. Stage B below is the current state.

### Revisions

| Item | Value |
|---|---|
| Common develop baseline | `27d49d43c19a486a61c7199292759c77a6046c85`, still the head of remote develop on 2026-12-23. Hosted CI [51300987459](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51300987459) passed on it |
| P7D checkpoint | `872fffa`: the accepted work, committed unchanged on `3f7a369` (4 files modified, 75 added) |
| Merge of develop | `5edf6b6`: a normal merge. Conflicts only in `HANDOFF.md` and `PROJECT_STATUS.md`, where both sides added an entry at the same place; both are kept word for word |
| Tested code | `c69a6909ab69e93f8155a2f80d68652e89751573`: the merge plus corrected CR numbers in two template comments |
| Branch head | A documentation-only successor of the tested code |

### Results on the new baseline

All of these ran on `c69a690` with my own isolated PostgreSQL and Redis. They replace the 502 tests and 175 templates recorded for the P7C-based revision.

| Check | Result |
|---|---|
| Full test suite | **513 passed, 0 failed.** 497 from develop plus 16 P7D tests. Run as six parallel parts split by file (60, 73, 67, 97, 106 and 110 tests), each with its own database and private storage folder; the parts add up to the 513 collected tests |
| Templates | 177 compile |
| Dependency lock, lint, format, Django check | Clean; 43 packages, 178 Python files |
| Migrations | No drift. `advisory.0001_initial` from P8B applied; P7D adds none |
| Redis and Celery worker smoke | Passed with a real, non-eager worker |
| Hosted CI on `c69a690` | **Passed:** 513 tests and the worker smoke. [Run 51311675031](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51311675031) |

**Not run on this baseline:** browser journeys, screenshots, and the Playwright suites `tests/browser_p7b.py` and `tests/browser_p8b.py`. The 29 existing screenshots show the earlier revision. New browser evidence belongs to Stage B.

### Protected files and feature freezes

- `git diff origin/develop HEAD` is empty for `apps/`, `config/`, `.github/`, `docs/samples/`, `docs/contracts/`, `docs/product/`, `docs/architecture/`, `pyproject.toml` and `uv.lock`. No backend, analytics, optimization, interpretation, report assembly, entitlement or CI file differs from develop.
- The tested code only adds to develop: no line of a develop file was changed or removed.
- The public sample in git still matches the approved hashes: `report.json` `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7`, `report.pdf` `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54`.
- Production commerce, external AI and external notifications stay off. No setting changed.

### Inconsistencies found

| Finding | Handling |
|---|---|
| The assignment numbers CR-04, CR-05, CR-08 and CR-09 differently from the list approved in P6B | The newer owner numbering is used. [Mapping](P7D_REPORT_PRESENTATION_SPECIFICATION.md#41-numbering) |
| The earlier KPI and chart proposal is narrower than the approved KPIs: no unit, currency, numerator, denominator or limitations, and no signed chart values | Recorded in [B-05](P7D_BACKEND_HANDOFF.md#b-05-structured-report-presentation-projection). The components are extended in Stage B, against the published contract |
| `AGENTS.md` still says "Current authorization · P2-C" and `CLAUDE.md` still says "P2 awaits owner review" | Out of date but harmless; the P7D authorization is later. Not edited; needs an owner or Codex update |
| P8B says P7D may link a report to an inquiry "when separately authorized" | Satisfied by P7D-D11 for a limited, consent-based link |
| In commercial mode the optimization and opportunity pages return 404, so an opportunity link (B-12) cannot open there | Consistent with P7D-D6. Commercial reports show no such link |
| No P7D decision was recorded in `DECISIONS.md` | Added as P7D-D1–D12 and P7D-G01–G06, as one block for Codex to amend |

### Waiting on others

- **Codex:** the backend contract and exact SHA for B-01–B-16, and the first pdf-2 candidate. [Dependency matrix](P7D_BACKEND_HANDOFF.md#contract-dependency-matrix-stage-a)
- **Owner:** whether Playwright may be installed here, or Codex runs those suites. Stage B needs a real browser with JavaScript turned off, which the browser tool used here cannot do.

## Stage B

**Finished 2026-12-24.** The integrated frontend is ready for owner acceptance. P7D is not closed and nothing was merged into develop.

### Outcome

- The report page now opens with the six KPIs, then comparison tables, monthly charts and the opportunity register, all read from the sealed report. No figure is calculated in the browser.
- All 16 backend items are integrated. No owner check is blocked.
- The web report is ready for review. **The pdf-2 layout needs corrections R1–R7 before a customer sees it.** They belong to Codex. [Visual review](P7D_COMMERCIAL_REPORT_VISUAL_REVIEW.md)

### Revisions

| Item | Value |
|---|---|
| Develop baseline | `27d49d43c19a486a61c7199292759c77a6046c85` |
| Integrated backend | `1488ab6b97641e7a52e5158a99ea7765b63d4c53` (implementation `7257a079e5c8fd346b504c64e63cb4c268fdf6fe`); [CI 51565649814](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51565649814) passed |
| Merge of the backend | `a3f070c0ce58749b25098939b3bfa0bd62e8c3c7` |
| Final frontend code | `46d8e28d657f8b4aeb1522ea5a48cadc0f4f4736` |
| Branch head | A documentation-only successor of the final code |

### Test results

| Check | Result |
|---|---|
| Full test suite | **551 passed, 0 failed**, in six parallel parts (83, 67, 72, 99, 134, 96) with separate databases |
| Playwright | **18 passed, 0 failed**. [Details and the 24 required checks](P7D_INTEGRATED_BROWSER_VALIDATION.md) |
| Templates | 189 compile |
| Lock, lint, format, Django check, migrations | Clean, no drift |
| Redis and Celery worker smoke | Passed |
| Hosted CI | **Passed** on the final code `46d8e28`: 551 tests and the worker smoke. [Run 51580773487](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51580773487) |

The full suite, templates and static checks ran on `58cf194a56376bfc1168236b46fdc05692121e0d`. The later code changes are in one browser test file only: a check of the processing state, and requests now sent by Chrome with its own headers. All 18 browser tests ran again after them. Hosted CI does not run the Playwright suites.

One existing test failed during the work: a page showed rounded amounts where the exact stored amount was expected. The page was corrected, not the test. In `tests/test_p7d_reports.py`, assertions about the Stage A placeholders were replaced by assertions about the real contract.

### B-01–B-16 disposition

Every item was authorized by the owner (D3, D4, D6), delivered by Codex and is now integrated.

| ID | Subject | Frontend result | Evidence | Left open |
|---|---|---|---|---|
| B-01 | Status page in commercial mode | Integrated. Shows progress as a page and links to the report options | Checks 11, 12, 20 | The link opens P8C's offer, which is still raw JSON |
| B-02 | Allowance and existing reports | Integrated on the preparation page | Checks 4, 5 | No visible button to request the diagnostic (P8C) |
| B-03 | Retry permission | Integrated. Retry appears only when the server allows it | Check 12 | None |
| B-04 | Formatted values | Integrated in optimization and opportunities | Finding and result tests | Percent of baseline and the opportunity register still arrive unformatted |
| B-05 | Report projection | Integrated: KPIs, tables, charts, register | Checks 5, 13; value-by-value comparison | Findings have no period or entity name |
| B-06 | Section types | Integrated: grouped contents, stable links, labelled appendix | Checks 14, 24 | None |
| B-07 | Guided scenario form | Integrated: lanes, offers, limits, variations, review, confirm | Checks 15, 17 | A refused entry shows the last saved values, not what was typed |
| B-08 | Percentages | Integrated as ordinary percentages | Check 15 | None |
| B-09 | Readable lanes | Integrated; only the group number is posted | Check 16 | Lanes on another page have no name in the review data |
| B-10 | Cost sources | Integrated: quote, contract, hypothesis | Check 15 | None |
| B-11 | Paging and saved draft | Integrated with 10, 20 or 30 lanes a page | Checks 16, 17 | None |
| B-12 | Exact modeled case | Integrated both ways | Check 18 | If the case is unavailable, the whole finding page is 404 |
| B-13 | PDF failure page | Integrated | Check 10 | None |
| B-14 | Citation titles | Integrated | Check 14 | Many titles are identical (V11) |
| B-15 | Opportunity labels | Integrated | Check 18 | None |
| B-16 | Private source map | Delivered by the backend. Not restyled, as decided | Backend tests | None |

### CR-01–CR-10 completion

| CR | Subject | Web report | PDF |
|---|---|---|---|
| CR-01 | KPI dashboard | **Complete.** Six approved KPIs with coverage, status, method and evidence | Complete; plain table |
| CR-02 | Executive summary | **Complete for presentation.** Same stored order as the PDF, reached by links in the dashboard (V3). The text states no figures (V6), which is an owner decision | Comes too late (V3) |
| CR-03 | Numerical presentation | **Complete** | Complete, except internal codes in the register (V4) |
| CR-04 | Charts | **Complete.** Zero line, signed values, gaps named, values always in text | Complete; one chart splits over two pages (V8) |
| CR-05 | Carrier and lane tables | **Complete.** Shown and omitted counts stated | Complete; layout corrections (V8–V10) |
| CR-06 | Opportunity register | **Complete.** No sum of findings | Complete; codes and missing contents entry (V4, V5) |
| CR-07 | Action plan | **Complete.** Conditional steps, roles only, no dates. Near the end of the page, reached by a dashboard link (V3) | Complete; comes too late (V3) |
| CR-08 | Evidence traceability | **Complete.** Every citation opens its entry and leads back | Links complete; duplicated labels (V1) |
| CR-09 | Technical appendix | **Complete.** Separate group with its own introduction | Not separated from the body (V12) |
| CR-10 | HTML and PDF alignment | **Complete for content.** No value or evidence line is missing from either | Layout corrections R1–R10 open; untagged (D9). R3 changes the PDF's order, so the web order should follow it |

### Protected scope

- Nothing under `apps/`, `config/`, `.github/`, `docs/contracts/`, `docs/samples/`, `pyproject.toml` or `uv.lock` differs from backend `1488ab6`. Both feature freezes hold.
- The public sample still has the approved hashes: `report.json` `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7`, `report.pdf` `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54`.
- P8A, P8B and PR #7 history are untouched. Git history was not rewritten.
- Production commerce, external AI and external notifications stay off. The optimization and opportunity tools stay closed in commercial mode.

### Remaining work

| Owner | Item | Blocks |
|---|---|---|
| Codex | PDF corrections R1–R7, then R8–R10 | A pdf-2 report reaching a customer |
| Codex | Smaller interface requests in the [backend handoff](P7D_BACKEND_HANDOFF.md#stage-b-result) | Nothing |
| Owner | Whether the Executive Assessment may state the main figures (V6). It changes the frozen interpretation contract | Nothing; it affects commercial value |
| Owner | Final acceptance before any merge into develop (D12) | Merge |
| P8C | A visible offer page, buttons for diagnostic and purchase, and styling of the advisory form | Customer launch |

**Not tested:** Safari, physical phones, screen readers, printing on paper, a live payment or AI provider, and deployment.

[Screenshots](P7D_FINAL_SCREENSHOT_INDEX.md)
