# P7A backend integration

**Final revision-3 checkpoint.** The public page now renders the approved corrected document and supplies its verified PDF. The accepted JSON and PDF live in `docs/samples/p6b-v2/B/`. The original F7 references and pending-page descriptions below document the earlier checkpoint. The current page retains noindex protection and sitemap exclusion. [Final acceptance evidence](../architecture/P7A_FINAL_ACCEPTANCE_REPORT.md)


The integration branch combines the closed P6B develop baseline `0196dc70eaa116e2affd8b7a4e9947a154e17397` with the approved frontend checkpoint `d8db3a0eec5d8d8a721f958166a04a0b8bc68616`. The P6B Commercial Report Feature Freeze remains active. The backend correction worktree and Claude’s worktree retain their separate work. [P6B baseline CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059832484) · [Frontend checkpoint CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49023182564)

## Adapter recovery

Both review patches came from `D:/django/bizanalytic-v2-p7a-review-d8db3a0/`.

| File | SHA-256 | Integration |
|---|---|---|
| backend-adapter.patch | `7b750a73fa0fd8bf292af384a3961ff230ea538ea28bd17a9341df7c42c438f8` | Reused the actual routes, safe views, homepage, crawler header and route tests. The middleware hunk was reconciled manually because P6B had added the reports app. |
| claude-test-fixture.patch | `c4e5b07b96cc5e80746ce415d064defce8aa11bb18a924745e1a58a76498c639` | Applied the isolated URLconf for testing fallback links. |

Both histories and their governance decisions were retained. The combined phase table records the current P6B and P7A states.

## Actual public interface

The twelve HTML routes, names and templates are listed in the [route and context contract](../design/PUBLIC_WEBSITE_ROUTE_CONTRACT.md#routes). `core:home` renders `public/home.html`. All public views accept GET and HEAD. The URLconf retains the health, account, admin and workspace routes, including private report access. Anonymous page rendering and sample delivery do not require customer records.

The context processor supplies `public_site.indexable`, `canonical_origin` and `contact_email`. Production requires a validated explicit HTTPS origin. The optional public address is empty by default. The two existing blog drafts have trusted metadata and fixed template paths. Published articles appear newest first, and unknown or draft slugs return 404. Provisional one-time pricing, free diagnostic positioning and the contact fallback remain in the approved frontend.

Indexing is disabled by default. Non-production responses carry `X-Robots-Tag: noindex`. The disabled robots policy disallows all and the sitemap returns 404. An explicitly enabled production configuration lists only the approved public pages and published articles in the sitemap, using the configured origin. The private area, pending sample presentation, PDF, pending legal pages and unpublished articles are excluded. No deployment or live indexing setting is changed by this integration.

## Static sample delivery

| Fixed packaged file | SHA-256 |
|---|---|
| docs/samples/p6b-v1/B/report.json | `ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1` |
| docs/samples/p6b-v1/B/report.pdf | `ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147` |

`public:sample_report` supplies the canonical JSON fields and a server-generated `pdf_url`. Both hashes must match the bytes read before the JSON metadata is validated. The adapter preserves section order, entry text, local references and citations without recalculation. `public:sample_pdf` at `/sample-report/download.pdf` returns those exact bytes as `application/pdf` with the attachment filename `BizAnalytic-Synthetic-Sample.pdf`. If either file fails validation, the page receives `sample_report=None` and the PDF returns 404. Requests take no file path or report identifier. The adapter uses neither private storage nor an analysis, rendering or AI service.

## Frontend and release handoff

Claude owns rendering the supplied sample text, synthetic provenance, local anchors, citations and PDF link, followed by actual-route browser and accessibility checks. The current sample page still shows its pending state. The pending legal pages and both editorial drafts await separate content approval. P8 owns commercial entitlements and inquiry persistence.

P10 must package the two pinned files at the paths above relative to Django’s BASE_DIR, preserve their exact bytes and give the service read access. Verify both SHA-256 values in the built deployment artifact. Keep the developer CSV and configuration files outside any public static-file mapping. Protect staging independently of robots controls and verify header, origin, HTTPS, caching and exclusion behavior before any authorized indexing change.

## Combined verification

On CPython 3.13.18 with uv 0.13.13, `uv sync --locked` installed the locked dependencies in the dedicated integration environment. `uv lock --check` resolved 38 packages. `ruff check .` and `ruff format --check .` passed, with 143 formatted Python files. Django `check`, `makemigrations --check --dry-run` and `migrate --check` succeeded against local PostgreSQL.

The single full `uv run --locked --env-file <backend-local-env> pytest -q --tb=short --show-capture=no` run passed **282 tests in 121.25 seconds**. It exercised the real routes, anonymous and authenticated CTAs, trusted contact, draft restrictions, disabled and simulated enabled indexing, sitemap exclusions, production settings validation, F7 pair and exact PDF bytes, failed pair handling, historical immutable reports and the existing analytical regressions. The actual public pages retain their existing template state. This run preceded branch publication. The exact hosted run and commit are identified in the delivery checkpoint.
