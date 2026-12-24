# P7D backend Stage A completion

The feature branch is backend/p7d-report-integration in D:/django/bizanalytic-v2-p7d-backend. Its common baseline is develop `27d49d43c19a486a61c7199292759c77a6046c85`, verified against origin with passing [Foundation CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51300987459). The frontend Stage A revision `a3c16fbc154ed354797995ff3d3887d9652dcd75` includes Claude's canonical approval block. This branch adopts that block once.

## Implementation disposition

| Requirement | Stage A result |
|---|---|
| B-01 | HTML status for explicit browser Accept, JSON compatibility, Vary and no-store, terminal next URL without a polling redirect. |
| B-02 | Exact-version commercial context and authorized existing delivery links. |
| B-03 | Shared lifecycle retry predicate used by both display and the locked start service. |
| B-04 | Central display formatting for private optimization and opportunity views. |
| B-05 | Immutable presentation-1 sealed with report-1 revision 4 and exact typed evidence. Six existing KPIs, scoped comparisons, monthly series and opportunity register. |
| B-06 | Stable section metadata assigned by assembly order, preserving historical sections. |
| B-07 | Django forms/formsets construct scenario-1 and invoke the existing validator. |
| B-08 | Exact Decimal percentage conversion, bounded precision, no silent rounding. |
| B-09 | Directional labels and matching attributes retain canonical screening identity. |
| B-10 | Backend quote/contract/hypothesis choices and authoritative validation. |
| B-11 | Server pagination and locked revisioned private drafts preserve off-page selections. Combined review checks global constraints. |
| B-12 | Exact generation, finding, execution and case references with safe return navigation. |
| B-13 | Negotiated safe PDF errors preserve the report and applicable 503 status. |
| B-14 | Report-local citation titles and stable evidence targets. |
| B-15 | Formatted financial basis, coverage, classifications and overlap labels. |
| B-16 | Customer interpretation context excludes private alias maps, source pins and signatures. |

The [frontend integration handoff](../contracts/P7D_FRONTEND_INTEGRATION_HANDOFF.md) provides route names, methods, fields, status responses and required Stage B behavior. The [projection contract](../contracts/P7D_PRESENTATION_PROJECTION_CONTRACT.md) and [PDF contract](../contracts/P7D_PDF_RENDERING_CONTRACT.md) define version selection.

## Architecture and compatibility

Revision 4 is additive inside new snapshots before the existing database seal. Renderers consume that snapshot. Original calculations, optimization model and financial classifications are preserved. Read resolution explicitly handles historical revisions 1–3 and pdf-1, while checking the original identity and current authorized source scope. Historical paid fulfillment keeps its report association and consumes no further allowance. The paid-path regression uses offline checkout and verified payment-event fixtures.

The scenario draft introduces one migration. It is mutable customer planning input associated with an exact immutable screening execution. Locking that execution serializes draft writes. The existing scenario validator and submit service remain authoritative. No solver or opportunity prioritization algorithm changes.

## Verification

Verification uses CPython 3.13.18 and locked dependencies, a dedicated PostgreSQL database, a loopback Redis container, worktree-private storage and in-memory test email. Full regression and hosted CI results are recorded below once finalized.

Recorded browser verification passed four cases in 33.29 seconds using tests/browser_p7b.py, tests/browser_p8b.py and tests/browser_p7d.py. These exercised ordinary Chromium customer forms, Firefox same-origin HTTPS CSRF protection, advisory intake, and an offline-paid report with HTML status, evidence targets and matching PDF bytes at 375 px without JavaScript and 1440 px with JavaScript. This is backend-route verification. Combined frontend visual acceptance requires Claude's Stage B.

Ruff, formatting, Django initialization, migration drift and applied migration checks passed. The actual Redis/non-eager worker smoke returned SUCCESS ok. The earlier full run found a UTF-8 encoding defect in the opportunity display module, which was corrected before final verification.

The [review candidates](../samples/p7d-review-1/README.md) reconcile both existing synthetic datasets to their independent expected values. Dataset A retains 359 accepted shipments and USD 68,932 gross. Dataset B retains 1,080 accepted shipments and USD 287,915 gross. JSON round-trip rendering and historical canonical PDF byte identity are tested. Contact sheets across 67 candidate pages were reviewed; full-resolution examples were checked for readable tables, headers, navigation and clipping.

## Freeze and release boundaries

The source diff leaves analytics formulas, metric registries, optimization engine and solver, opportunity engine, interpretation providers, commerce implementation and advisory implementation unchanged. The narrowly authorized presentation/privacy corrections and mutable draft are documented above. Core Intelligence and Commercial Report freeze approvals remain in force.

Canonical p6b-v2/B SHA-256 values remain JSON `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7` and PDF `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54`. Production commercial, external AI and outbound production notification gates retain their accepted configuration. Existing PR #7 history and independent worktrees are preserved.

## Remaining work

Claude must consume the published backend revision, reconcile the actual frontend context and wizard, render all projection fields, verify signed chart axes, and perform combined responsive, keyboard, no-JavaScript and commercial access testing. The current pdf-2 candidates retain all detailed evidence and are 24/43 pages. Combined hierarchy and visual acceptance remain review items.

PDFs are untagged under the provisional approval. Full accessibility audit, capacity testing and operational production configuration remain P9/P10 requirements. The review candidate pair awaits internal review and separate approval for any future public adoption.

Stage B and final combined merge remain gated by the owner's instructions. This checkpoint publishes the backend handoff and waits for Claude.

## Final local results

| Command | Actual result |
|---|---|
| `uv sync --locked` | CPython 3.13.18, locked environment installed without dependency changes. |
| `uv run --locked --env-file .env pytest -q --tb=short --junitxml=.runtime/p7d-final-regression.xml` | 527 passed in 247.11 seconds, zero failures/errors/skips. |
| `uv run --locked --env-file .env pytest -q tests/test_p7d_opportunity_display.py --tb=short` | Additional HHI formatting regression passed in 0.06 seconds after correcting the unit-label encoding. 528 local passing tests in total. |
| `uv run --locked --with playwright==1.66.0 --env-file .env python -m pytest -q tests/browser_p7b.py tests/browser_p8b.py tests/browser_p7d.py --tb=short` | 4 passed in 33.29 seconds. Used worktree-local Firefox installation and a separate PostgreSQL browser database. |
| `uv run --locked ruff check .` / `ruff format --check .` | Clean, 188 Python files formatted. |
| Django `check`, `makemigrations --check --dry-run`, `migrate --noinput`, `migrate --check` under the locked environment | Passed; optimization.0003_scenario_draft applied to isolated development PostgreSQL. |
| `uv run --locked --env-file .env python manage.py shell -c "from tests.worker_smoke import run; run()"` | Real Redis/non-eager worker returned SUCCESS ok. |
| `pdfinfo` on review PDFs | Dataset A 24 pages/102,194 bytes; Dataset B 43 pages/150,330 bytes. |
| Canonical public SHA-256 and source diff audit | Approved pair unchanged; frozen computational engines and commerce/advisory implementation unchanged. |

The first browser attempt lacked the required Firefox binary. After installing it in the ignored worktree-local runtime folder, all browser cases passed. The intermediate 504-test run occurred before all new tests were present and caught the opportunity module's encoding defect. The final regression results supersede that checkpoint.

## Published source identity

Backend implementation source is `7257a079e5c8fd346b504c64e63cb4c268fdf6fe` on backend/p7d-report-integration. The following documentation successor records this identity and candidate provenance. Its source files are identical to the tested implementation. Use the final published branch HEAD supplied in the Stage A handoff for reconciliation. Hosted Foundation CI for that exact HEAD is linked in the delivery message; it must pass before the handoff is declared complete. The [branch CI history](https://github.com/opencourse2020/bizanalytic-v2/actions?query=branch%3Abackend%2Fp7d-report-integration) retains the results.
