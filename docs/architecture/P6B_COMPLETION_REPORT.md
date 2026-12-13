# P6B · Report generation

2026-12-12 · Local implementation for owner review. Backend worktree `D:/django/bizanalytic-v2-backend`, branch `backend/p6b-report-generation`, base `31126d17174f6769efe6e1498e0cfc938aa7d6bd`. The hosted results cited here belong to the P6A integration baseline. [P6A integration CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48998771995)

## Deliverables

- Private diagnostic report and history. The projection covers dates, authorized population, gross and unit costs, component exposure, completion and timeliness, shipment-based concentration and investigation scope.
- Advanced web report and PDF attachment from one immutable `report-1` document. Finance, comparability, screening, optional optimization and opportunity evidence retain their original limitations. Full-population carrier and lane selection reuses existing analytics. The report discloses all presentation limits.
- Exact P6A snapshot reuse when selected. Otherwise the deterministic renderer produces a report interpretation offline. Both outputs use canonical section headings, opaque F-number citations, display-only entity labels and safe origin and reason copy. Private evidence maps stay inside the backend.
- PostgreSQL source-ownership guard, immutable snapshots and idempotent requests. Private scope is checked on each report read or export. Advanced verification is opt-in locally. Deployed environments deny both variants under this phase's policy.

Delivery uses the existing backend worktree and app-local verification pages. Claude's frontend worktree was left at `2eec191` on `frontend/p7a-public-website`. The existing P6A/P6B handoff section was preserved. [Report contract](../contracts/REPORT_GENERATION_CONTRACT.md)

## Dependency and verification choices

ReportLab 5.1.3 renders the advanced A4 PDF. The lock adds Pillow 13.0.0 and charset-normalizer 3.5.3 as transitive dependencies. Existing declared dependencies and locked versions are retained. The renderer embeds the package's Bitstream Vera fonts and resolves internal PDF links. The export is rendered in memory from the saved document. It has no public file path. [ReportLab package](https://pypi.org/project/reportlab/)

The synthetic fixture used 101 shipments with gross observed charges of USD 15,150. The pinned optimization produced modeled cost USD 151.2340 and signed conditional difference USD 50.0000. The test exercises web value parity, an actual PDF response, internal links, repeat-download bytes, frozen pins, idempotent creation, separate diagnostic access, CSRF, cross-workspace denial, closure, suspension, and a recoverable PDF error. A provider double verifies that assembling without a selected interpretation makes zero external provider requests. [P6B tests](../../tests/test_p6b_reports.py)

Visual inspection rendered the final synthetic PDF on all 22 A4 pages using Poppler. File size was 90,547 bytes. Headers, page numbering, currency, qualifications, citations and directional labels were present. The earlier render used a glyph that the PDF viewer failed to display. The final report uses embedded fonts and spells out direction. The initial account-closure fixture was corrected to set the account inactive and expect the established login redirect.

## Historical owner-review checkpoint and release work

D-058 and D-059 propose the report versioning and PDF implementation. Production access, payment entitlements, controlled regeneration, and public sample delivery remain phase work. The current fonts support the tested Latin-script content. A missing glyph returns a generic PDF error with continued access to the web report. Validate broader fonts, tagged PDF accessibility and actual deployment capacity before release. The synchronous renderer suits the local review path. Evaluate production concurrency and whether to move PDF generation to a queue or a protected artifact store based on release load tests. Reports currently have no public sharing workflow.

## Initial local checks

Commands used uv 0.13.13 through `uvx --from uv==0.13.13 uv`. Django and tests used the isolated backend environment.

| Check | Result |
|---|---|
| `uv lock --check` and `uv run --locked python --version` | 38 packages, CPython 3.13.18 |
| `uv run --locked --env-file .env python manage.py migrate reports --noinput` | PostgreSQL migrations `0001_initial` and `0002_seal_report` applied |
| `uv run --locked --env-file .env python manage.py` with `check`, `makemigrations --check --dry-run`, `migrate --check`, and `showmigrations reports` | No issues, model drift or pending migrations |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Both passed, 134 files formatted |
| `uv run --locked --env-file .env pytest -q --tb=short` | **225 passed in 112.71 seconds**. Includes all 218 baseline tests and seven P6B tests. |
| `pdfinfo` and `pdftoppm -r 84 -png` | Final 22-page synthetic export rendered and inspected. |

P6B changes are unstaged and local. Hosted P6B CI awaits publication. The owner review checkpoint precedes any further phase work.

## Commercial adjustment checkpoint · 2026-12-12

The initial 225-test checkpoint above remains the historical P6B baseline. The adjustment retains the report model, immutable snapshots, owner checks, pinned sources, `report-1`, `pdf-1`, ReportLab and both report variants. It adds the missing diagnostic next step and exclusion reasons, distinguishes shipment and gross-charge share, corrects before/after coverage labels, and rebuilds matched detail from the pinned population when the stored cohort list is truncated. Detailed output now includes financial/operational qualifications, modeled assignments and distinct navigation anchors. The original presentation remains readable on earlier snapshots. [Commercial matrix, ranking and orchestration](../contracts/REPORT_GENERATION_CONTRACT.md)

### Reference cases and measured resources

| Synthetic case | Accepted / input | Advanced JSON | Assembly | PDF render | PDF | A4 pages |
|---|---:|---:|---:|---:|---:|---:|
| A · incomplete | 359 / 360 | 64,549 bytes | 0.217 s | 0.125 s | 85,259 bytes | 19 |
| B · commercial public sample | 1,080 / 1,080 | 122,336 bytes | 0.358 s | 0.246 s | 121,714 bytes | 35 |

One local export on Windows AMD64 with CPython 3.13.18, locked ReportLab 5.1.3, PostgreSQL and no provider. Assembly includes source checks, reading rows, projection and snapshot creation after interpretation completed. PDF timing covers in-memory rendering. JSON sizes are the distributed, indented UTF-8 artifacts. These two sequential cases measure latency at their respective sizes. They do not establish production throughput or memory capacity. [Inputs, confirmations, expected outcomes and reproduction](../samples/p6b-v1/README.md)

The 20,000-row ceiling is checked before materializing accepted rows. The compact JSON presentation budget is 1,000,000 ASCII-encoded bytes. Upstream limits, including at most four selected executions, still apply. One render at a time within a process protects the ReportLab fonts and bounds concurrent layout work. A busy renderer follows the recoverable PDF error path. Concurrent assembly, total memory across workers, total response time, output pages/bytes and cross-process PDF concurrency have no independent production quotas. Production enablement requires P9/P10 load and failure tests. Queueing and protected caching are deferred pending those results.

### Local verification

| Check | Result |
|---|---|
| `uv lock --check`, `uv run --locked python --version` | 38 packages, CPython 3.13.18. No dependency change in this adjustment. |
| `uv run --locked --env-file .env python manage.py` with `check`, `makemigrations --check --dry-run`, `migrate --check`, `showmigrations reports` | No issues, drift or pending migrations. Both reports migrations applied. |
| `uv run --locked ruff check .`, `uv run --locked ruff format --check .` | Passed, 136 Python files formatted. |
| Export opt-in and `uv run --locked --env-file .env pytest -qs tests/test_p6b_references.py --tb=short` | Five passed in 9.29 s. Generated both reference sets through the services with external interpretation disabled. |
| `uv run --locked --env-file .env pytest -q --tb=short` | **230 passed in 126.93 s** on PostgreSQL, including all 225 previous tests. The fresh reference cases reproduced both published fixture documents and identical PDF bytes. |
| Poppler rasterization, PDF text and link comparison | Inspected 54 rendered pages. All 780 A and 1,495 B section titles, entry titles, lines and citation labels matched extracted PDF text after whitespace normalization. All 60 A and 106 B link annotations target pages inside their PDF. Page numbers matched throughout. |

The original seven report tests cover authentication, CSRF, closure, suspension, cross-tenant access, immutability, concurrent idempotency, exact source selection, stable citations, offline fallback, PDF repeatability and recovery. The five added cases cover both complete pipelines, diagnostic HTML/JSON isolation, full-population ranking, shipment and gross-share denominators, financial sign and zero/null distinctions, overlap, infeasible cases, solver proof, baseline feasibility, empty versus omitted register, section order after PostgreSQL storage, escaped long labels, unsupported glyphs, renderer contention and sample isolation. The two reference cases independently sum eligible CSV charges and verify the actual HTML contains the advanced document's entry content. P5C's numerical regression tests continue to cover zero and signed differences. [Original tests](../../tests/test_p6b_reports.py) · [New tests](../../tests/test_p6b_references.py)

### PDF design handoff for P7D

Review [A · incomplete evidence](../samples/p6b-v1/A/report.pdf) and [B · public sample](../samples/p6b-v1/B/report.pdf) together. Both use ReportLab, A4, embedded Vera regular/bold, a running brand header, page numbers, text qualifications and clickable evidence references. The public banner and document subject identify the synthetic artifact. The current renderer uses labeled text blocks. It has no charts, tables, repeated table headers, tagged reading order or final commercial branding. There were no visible clipped labels, blank pages or overlapping footers in these references. A long evidence appendix and continued entries across pages are visible design limitations.

For design review, give the executive figures and required action more prominence, place related evidence and qualifiers together, and retain a readable evidence appendix. If introducing tables, repeat column headers across pages. Charts need accessible equivalent values and explicit denominators. Preserve all financial qualifications, citation labels, reading order, signs and missing-data copy in both channels. Validate broader script support, tagged accessibility and long-content behavior before release. P7D owns the final visual design after approval.

### Historical adjustment review scope

Adjusted application files are `apps/reports/presentation.py`, `services.py` and `pdf.py`. Added the reference generator/tests and versioned fixtures in `docs/samples/p6b-v1/`. Updated the report contract and the four governance/completion documents. No changes to frozen analytical engines or Claude's checkout were made by this task. Hosted verification awaits authorization to publish. Owner decisions on D-058, D-059, the commercial boundaries and release of the synthetic pair remain pending.

## Final owner acceptance and deferred work

The Commercial Report Feature Freeze is active. Hosted Foundation CI passed on the integrated develop revision `c3a20d9a78baf8841cf7de40c429358e1e89486a`. [Integration verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059617199)

Accepted static Dataset B pair under docs/samples/p6b-v1/B/:

| File | SHA-256 |
|---|---|
| report.json | `ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1` |
| report.pdf | `ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147` |

The owner authorizes this exact public-sample-1 pair for P7A. It covers 1,080 accepted shipments in January–June 2026, including 1,079 financially eligible shipments and USD 287,915 in gross observed charges. The fallback interpretation and synthetic provenance are separate fields. The 35-page PDF is 121,714 bytes.

### Approved P7D objectives

| ID | Objective | Priority |
|---|---|---|
| CR-01 | One-page executive dashboard | Critical |
| CR-02 | Dataset-specific key findings | Critical |
| CR-03 | Professional financial and percentage formatting | High |
| CR-04 | Carrier and lane comparison tables | High |
| CR-05 | Monthly expenditure and service charts | High |
| CR-06 | Prioritized opportunity register | High |
| CR-07 | Management action plan with suggested responsibilities and time horizons | High |
| CR-08 | Separate technical evidence appendix | High |
| CR-09 | Reduce repetitive narrative | Medium |
| CR-10 | PDF navigation and accessibility improvements | High |

Preserve analytical definitions, validated financial evidence, coverage qualifications, scenario assumptions, evidence traceability, privacy and historical report immutability. Interpretation changes require the approved P6A contract and human evaluation. Other release work includes entitlement enforcement, regeneration, external AI activation and spending controls, font coverage, tagged PDF accessibility, deployment concurrency validation and production access policy.

### Finalization verification

The isolated backend PostgreSQL service was restarted after the initial connection timed out. With uv 0.13.13, `uv lock --check` resolved 38 packages. Both Ruff checks passed for 136 files. Under `uv run --locked --env-file .env`, Django `check`, `makemigrations --check --dry-run` and `migrate --check` passed. The full `pytest -q --tb=short` run passed all 230 tests in 137.07 seconds. The separate `pytest -q tests/test_p6b_references.py --tb=short` run passed all five tests in 9.80 seconds. Both runs used `P6B_EXPORT_REFERENCES=0`. The staged and local Dataset B files matched the accepted SHA-256 values. The sample directory pins the public JSON line endings and treats the reference PDFs as binary to preserve checkout bytes.

The P6B implementation was published at `c4d9c126258e1116fa568465a49a47eb6a0e52a1`. After integration CI passed, both Git blobs and checked-out Dataset B files matched the approved hashes. [Branch verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059438456) · [Integration verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059617199)

## Numerical correction after integration

The numerical portion of CR-03 is implemented and locally verified on `codex/p6b-numeric`. Revision 3 centralizes display rounding for both report products while preserving the sealed revision-2 documents. All 255 PostgreSQL tests passed in 136.46 seconds. The corrected Dataset B PDF retains 35 pages and 106 resolved internal links. Its 16 former long decimals are gone. The F7-approved public files retain their original hashes. Publication and replacement await supplementary acceptance. Other P7D objectives retain their existing scope and priority. [Verification, examples and artifact hashes](P6B_NUMERICAL_PRESENTATION_REPORT.md)
