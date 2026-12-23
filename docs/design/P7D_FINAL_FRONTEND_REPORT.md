# P7D final frontend report

**Assignment:** P7D-CL-FINAL · Claude Code · 2026-12-23
**Branch:** `frontend/p7d-reports-opportunities`
**Status:** Stage A complete. Stage B has not started; it waits for Codex's verified backend contract and exact SHA. P7D is not closed.

## Stage A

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

Not started.
