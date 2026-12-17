# P7C final integration verification

## Revisions and review

The owner authorized P7C integration through P7C-D5 and G01–G05. The source is `opencourse2020/bizanalytic-v2:integration/p7c-ingestion` at `64f340b091758240c5ee7ab3b84a57c14d769907`. The target is `develop` at `ad4b4ebd134655e64ecc4aa9999956b1cb9c75fe`. GitHub reported develop unprotected. [Controlled PR #11](https://github.com/opencourse2020/bizanalytic-v2/pull/11)

| Included history | Revision |
|---|---|
| P8A technical integration | `82ec031e173599fddcea11b003c457a770e3a14d` |
| Backend H01–H09 | `62e9b4c0efab38ac3488f6fbfc8b9bc03322d634` |
| Synchronized Stage A frontend | `33abb8b41513b50fa747ff7d209fc413fd13c043` |
| Combined Stage A handoff | `f28e0cc4e886df269e6e5abecc4e9c53ddd309fc` |
| Reconciled frontend implementation | `65535b35cf8c5fc381e16d843dfeec5790023632` |
| Combined technical PR head, including frontend evidence | `64f340b091758240c5ee7ab3b84a57c14d769907` |

The integration branch fast-forwarded from the published Stage A handoff. The change inventory against develop covers the ingestion backend, shared workspace actionability predicate, presentation templates/assets, tests, design evidence and governance. The frontend implementation and the integration branch each passed Foundation. The integration run passed all 486 tests and the worker smoke. [Frontend implementation CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49973612233) · [Integration head CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49974500413)

## Decision and acceptance register

| Items | Verified disposition |
|---|---|
| D1, D2, H10, G03 | Ingestion UX, charge-basis radio cards and reprocess disclosure accepted. Chromium and Firefox passed both shared browser tests on the combined head. |
| D3, H09 | A committed mapping rotates its revision under the PostgreSQL row lock. Two independent database clients competing on the same revision produced one 302, one 409 and one task publication. Browser tabs verified that a stale mapping preserves the winner's options and job. A stale finalize returned 409 after remapping. |
| D4, H01/H02 | Both upload forms consume the configured byte, row, column and worksheet limits. Both file-handler and early request-length 413 responses render the approved recovery destinations. |
| D4, H03/H08 | Retry eligibility comes from the service on each render. Dataset-wide latest, ready and action-required tags survive pagination. The backend query probe measured eight queries for both 1 and 29 versions. |
| D4, H05 | An authorized eligible version exposes an explicit preparation GET in local/test. The commercial-sandbox browser observed zero analytical runs, purchases, diagnostic uses and deliveries before and after following the exact-version link. Explicit confirmation begins analysis. Existing server policy governs the subsequent offer and delivery. |
| H04/H06/H07 | Choice labels and capability names remain P9 work. Stale forms discard superseded answers and require reconfirmation. |
| D5, G04 | Controlled merge-commit PR with exact source, merge-candidate and merged-develop CI gates. Final merged evidence belongs in the closeout report. |
| G01/G02/G05 | Both feature freezes remain active. H09 is the single approved ingestion integrity exception. P8A policy, PR #7 history and production restrictions are preserved. |

## Local verification on the published head

CPython 3.13.18 and uv 0.13.13. Tests used isolated loopback PostgreSQL test databases, temporary private storage and a disposable Redis 7.4 container with a dedicated worker. Browser settings retained native origin, referrer, CSRF and HTTPS trust behavior. Results below exclude tests that run only in Claude's frontend environment.

| Check | Result |
|---|---|
| `uv lock --check`, Ruff check and format | Passed. 43 packages resolved and 168 files formatted. |
| Django check, migration drift and applied migrations | System check clean. `makemigrations --check --dry-run` reported no changes. `migrate --check` passed. |
| Compile project and app Django templates | 135 compiled |
| `pytest -q tests/test_p7c_backend.py tests/test_p7c_ingestion.py` | 44 passed in 11.83 s |
| `pytest -q --tb=line` | 486 passed in 228.05 s, including the P8A commercial regressions and non-eager ingestion worker test |
| Local Celery worker smoke | Dedicated Redis broker, real task and worker callback returned SUCCESS and ok |
| `uv run --locked --env-file .env --with playwright==1.66.0 python -m pytest -q -s tests/browser_p7b.py --tb=short` | 2 passed in 24.83 s. Chromium 158.0.8127.108 exercised native identity, mapping, exclusions, P8A diagnostic delivery, reprocessing and XLSX. Firefox 162.0 passed the trusted HTTPS password-reset submission. |

**Additional browser evidence.** A separate Chromium probe passed in 91.49 s. With JavaScript disabled in the browser context, a synthetic customer signed in, uploaded native multipart CSV, chose the financial basis by keyboard, and submitted two mapping forms from the same revision. Only the first dispatch was accepted. A controlled pending job and backdated synthetic queue timestamp exercised manual **Check for results** and authorized retry. Remapping invalidated the old finalize token. The customer explicitly accepted exclusions, finalized and opened version-specific preparation. Both 413 paths returned their intended recovery links, activated by Enter. The simulation controlled queue timing only. The non-eager test above separately established broker execution.

With JavaScript enabled, dropping a synthetic file populated the native input, and a real upload reached mapping. A second submit event was cancelled while the form was busy. The pending page issued exactly 12 GETs to the version URL and then stopped. The manual link remained available. Later refreshes reflected stale retry eligibility and a transition to review. A separate 4.86 s browser check submitted an expired-cookie upload form through the native browser. CSRF middleware returned 403 and the database contained zero versions. These local probes ran separately from the 486-test suite.

Claude's Stage B real-route evidence adds XLSX replacement, page-2 tags, workspace isolation, keyboard focus and responsive widths of 375, 768, 1024, 1280 and 1440 px. The supplemental checks close the JavaScript-disabled and bounded-polling gaps. [Frontend evidence and screenshot index](../design/P7C_CL_FINAL_COMPLETION_REPORT.md)

## Freeze and release boundaries

The develop-to-integration diff contains no changes to analytics, optimization, opportunity rules, interpretation, report generation, numerical presentation, pricing, allowances, entitlements, dependencies, migrations or production settings. Production commerce and external AI stay disabled. The public Dataset B revision-3 bytes match the adapter's approved SHA-256 values.

| Asset | SHA-256 |
|---|---|
| `docs/samples/p6b-v2/B/report.json` | `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7` |
| `docs/samples/p6b-v2/B/report.pdf` | `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54` |

P7D owns styling the analysis preparation form. P8C owns the customer-facing commercial offer, currently raw JSON. The polling window is approximately 60 seconds and stale retry eligibility starts at 120 seconds. Customers can refresh or use **Check for results** after polling ends. P9/P10 retain capacity, production proxy-level 413 handling, accessibility audits, screen-reader evaluation and deployment verification. P8B advisory work awaits separate authorization.
