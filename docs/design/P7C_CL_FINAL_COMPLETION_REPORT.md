# P7C-CL-FINAL completion report · Stage B

**Author:** Claude Code (frontend) · **Date:** 2026-12-17 · **Branch:** `frontend/p7c-data-ingestion`

**Status:** Stage B frontend reconciliation is complete on this branch. Codex keeps the H10 run on the exact revision, integration into develop and post-merge CI. P7C stays open until those pass.

## 1. Baseline and published revisions

| Item | SHA | Evidence |
|---|---|---|
| develop (P8A-inclusive) | `ad4b4ebd134655e64ecc4aa9999956b1cb9c75fe` | P8A CI 49823696773 and 49825443564 |
| Accepted frontend (Stage A) | `33abb8b41513b50fa747ff7d209fc413fd13c043` | CI 49835227270 |
| Backend contract (Codex) | `62e9b4c0efab38ac3488f6fbfc8b9bc03322d634` | [Backend report](../architecture/P7C_BACKEND_FINAL_REPORT.md) |
| Combined technical merge | `71c4fc5710f100ce3c2c78be9cef314ac0613552` | Hosted CI 49922414069 (477 tests, 2 Playwright, 134 templates, smoke) |
| Published Stage A handoff | `f28e0cc4e886df269e6e5abecc4e9c53ddd309fc` | CI 49968011865 |
| Stage B starting point | `f28e0cc` | `frontend/p7c-data-ingestion` fast-forwarded to `origin/integration/p7c-ingestion`; every SHA above is an ancestor |
| Stage B code commit | `65535b35cf8c5fc381e16d843dfeec5790023632` | Hosted CI [49973612233](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49973612233): 486 passed plus worker smoke |

I did not push to `integration/p7c-ingestion`, which is Codex's coordination branch. The reconciliation is published on `frontend/p7c-data-ingestion`, which sits directly on top of `f28e0cc`. It preserves frontend, backend and P8A history, including PR #7.

## 2. Decision register

| ID | Status after Stage B |
|---|---|
| P7C-D1, D2 | Preserved. The journey, stepper, radio cards and reprocess disclosure are unchanged. |
| P7C-D3 | Consumed. H09 is enforced by the backend. The frontend only renders its 409. |
| P7C-D4 | Implemented: H01, H02, H03, H05 and H08 now consume Codex's context. |
| P7C-D5 | Published on a reconciliation branch. Integration stays with Codex. |
| P7C-G01 | Holding. No frozen functionality changed. H09 is the single exception and lives in the backend. |
| P7C-G02 | Holding. No P8A code, migration, test or record was modified. PR #7 is unchanged. |
| P7C-G03 | **Not yet met on this revision.** Codex ran both tests at `71c4fc5`. They must run again on the Stage B SHA. |
| P7C-G04 | **Not yet met.** Hosted CI on this branch is recorded in section 9. Hosted CI on the integration head and post-merge CI on develop are Codex's. |
| P7C-G05 | Holding. Production commerce is disabled, nothing is deployed and `main` is untouched. |

**One Stage A statement is superseded.** Stage A said the ready page never links to analysis start in commercial mode. Under H05 (D4) and Codex's [frontend handoff](../contracts/P7C_FINAL_FRONTEND_HANDOFF.md), the server now decides: the ready page shows **Prepare analysis** only when `analysis_available` is true and `analysis_start_url` is set. Commercial mode permits it in local and test environments. The link opens a confirmation page with no side effects. It never links to pricing, checkout or offers.

## 3. Handoff matrix (H01–H10)

| ID | Backend context (Codex) | Frontend in Stage B | Evidence |
|---|---|---|---|
| H01 | `upload_limits` with bytes, rows, columns and sheets | New and replacement forms show readable limits in the help text and an "Upload limits" list (`filesizeformat`, grouped numbers, pluralized worksheets). Without context, the earlier general guidance is kept. | Tests: default, overridden settings, both forms, fallback. Browser: limits of 40,000 bytes, 5,000 rows, 60 columns and 4 worksheets render as "39.1 KB (40,000 bytes)" and so on. |
| H02 | Standalone 413 via `render_to_string`, no request, `recovery_url` only | Project override `p5a_ingestion/upload_too_large.html` on `layouts/base.html`. It shows a 413 code, an h1, a two-item checklist and one recovery link: "Choose a smaller file" for upload or replace URLs, "Return to your workspace" otherwise. It reads no request or customer data. | Tests: both paths keep status 413, no submitted values, no workspace name, no CSRF field. Browser: file-handler 413 (61,524-byte CSV) and early-length 413 (153,774-byte CSV), keyboard focus on the link, 375 px with no overflow. |
| H03 | `retry_available` | Retry is offered only when true. Failed: retry form gated on it. Pending: a warning note with a primary **Retry validation** button, or "If validation stalls, an option to run it again appears here." `data-bz-retry-available` lets polling reload when the value changes. | Tests: fresh pending (no retry), stale pending (retry), failed without mapping, ready. Browser: seeded stale v28 shows retry. A live pending v3 changed from `false` to `true` during a polling window, and the script navigated to the fresh page (see section 5 for the limits). Retry was then used from the keyboard. |
| H04 | — | Deferred to P9; fallback kept | — |
| H05 | `analysis_available`, `analysis_start_url` | "What next" shows **Prepare analysis** only when both permit it. The copy says the next page lists the records and asks for confirmation, and that nothing runs until then. "Earlier analyses" appears only when `app_features.analytics` is on. Otherwise: "An analysis can't be prepared for this version here." | Tests: commerce off and on (exact server URL, GET 200, no run, delivery, use or purchase), staging hides it. Browser: commerce off: prepare, confirm, run complete. Commerce sandbox: prepare, confirm, completion, offer JSON. |
| H06 | Unchanged | Kept. After a 409 the form shows the latest saved mapping and the attestation is unticked. | Browser: after the two-tab conflict, the form held tab B's label and `shipper_confirmed` was unchecked |
| H07 | — | Deferred to P9; fallback kept | — |
| H08 | `latest_version_number`, `latest_ready_number`, dataset and per-version `needs_attention` | Tags come from server metadata on every page. The CSS "first ready only" rule is removed. A dataset summary links the newest and latest ready versions, or says "none yet". A warning appears when any version needs attention, and says "it may be on another page" when paginated. Stale pending shows "Validation seems stalled. Open the version to run it again". | Tests: 28 versions across 2 pages, no ready version, missing metadata. Browser: page 1 tags v28 as Newest version and Action needed; page 2 tags v3 Latest ready (not v2, also ready) and v1 Action needed. |
| H09 | Opaque `revision`; 409 on a stale revision; finalize keeps its separate `review_token` | The 409 banner says nothing was saved, that the page shows the current state and latest saved mapping, and links to **Change the mapping** with a request to reconfirm. Stale answers are not reused. No JavaScript is involved. | Tests: two-tab transactional test. Browser: see section 5. |
| H10 | Shared Playwright regression | No selector change was needed. Stage B kept every locator in `tests/browser_p7b.py`, including the retry form, finalize, reprocess disclosure, worksheet and the default submit. | **Not executed here.** Playwright is not installed, and I did not download it. Codex must run both tests on the Stage B SHA. |

## 4. Changed files

| File | Change |
|---|---|
| `templates/p5a_ingestion/upload.html` | H01 help text and limits list |
| `templates/p5a_ingestion/upload_too_large.html` | New. H02 standalone 413. |
| `templates/p5a_ingestion/version.html` | H03 retry gating and pending note, H05 preparation action, H09 409 recovery copy |
| `templates/p5a_ingestion/dataset.html` | H08 summary and attention notice |
| `templates/components/app/version_history.html` | H08 server-driven tags and stalled meta text |
| `static/css/pages/app.css` | `.bz-limits`, `.bz-dataset-summary`, `.bz-retry-note`, 413 sizing. Removed the CSS-only latest-ready rule. |
| `static/js/app.js` | Polling also reloads when `data-bz-retry-available` changes. It still makes at most 12 GETs at 5 s intervals and stops on error. |
| `tests/test_p7c_ingestion.py` | 9 new tests and updated assertions (section 6) |
| Docs | This report, UX specification, component catalog, HANDOFF, PROJECT_STATUS and a DECISIONS status note |
| `docs/design/screenshots/p7c/stage-b/` | 11 screenshots (section 7) |

**Not modified:** backend models, services, views, forms, middleware, migrations, settings, CI, `tests/test_p7c_backend.py` and `tests/browser_p7b.py`.

## 5. Browser evidence (real routes, synthetic data)

All journeys ran in the built-in browser against `runserver` on isolated PostgreSQL. They used synthetic accounts in two workspaces, native form POSTs and normal CSRF, origin and referrer handling. I used no harness referrer, header rewriting, CSRF exemption or preview route. Limits were overridden to 40,000 bytes, 5,000 rows, 60 columns and 4 worksheets to exercise H01 and H02.

| Journey | Result |
|---|---|
| CSV upload, inspection, mapping, financial confirmations, validate, review, finalize | Passed (dataset 1, v1) |
| XLSX replacement with two worksheets | Worksheet select, mapping 400 with a linked error summary ("Map a mode column…"), corrected, review, ready (v2) |
| Review with exclusions | 8 source, 3 accepted, 5 excluded with reasons; finalize required explicit acceptance; ready |
| 413, file handler | 413; "Choose a smaller file" leads back to the same form; Enter on the focused link returned to it |
| 413, early request length | 413; "Return to your workspace"; no customer data |
| Two-tab H09 | Both tabs loaded the same revision. Tab B submitted first and moved to review. Tab A then submitted and got **409**. Its label "Tab A stale label" was not shown, and the database held tab B's label and charge basis. Tab A followed the alert link, reconfirmed and submitted successfully. Tab B, still on the old results, tried to finalize and got **409** "Validation changed…". On the re-rendered page it finalized with the current token. |
| Retry while pending (H03) | A live pending v3 on the no-worker server changed `data-bz-retry-available` from `false` to `true` during a polling window. The page script then navigated to the fresh page (navigation type `navigate`, not my reload). **Limit:** the poll window is about 60 s and the backend stale threshold is 120 s. The reveal happened only because I reloaded the page at 71 s. On an uninterrupted visit, polling ends first, and **Check for results** or a refresh shows the retry. |
| Pagination and latest ready (H08) | Seeded through the ORM: 28 versions, 25 per page. Tags and summary are correct on both pages, and multiple ready versions are handled. |
| Analysis, commerce off (H05) | Prepare GET created no run. Confirm started run 1, which completed. |
| Analysis, commercial sandbox (H05, P8A) | Prepare GET created no run, purchase, delivery or diagnostic use. Confirm led to completion and then the offer JSON: `sandbox: true`, `provisional: true`, `remaining_diagnostics: 1`, `purchase: null`. **Diagnostic and checkout were not exercised;** Codex's P8A tests and H10 cover them. Navigation hid Analyses and Opportunities. |
| Ready, analysis unavailable | An ORM-seeded ready version without validated records showed "An analysis can't be prepared for this version here." and no link |
| Signed out | Version and upload routes redirect to sign-in with `next` |
| Foreign workspace | Signed in to workspace 2: dataset, page 2, version, analysis start and upload routes returned 404. A POST to retry with a valid CSRF token also returned 404, and the database showed v28 unchanged. |
| Widths | 375, 768, 1024, 1280 and 1440 px on upload, dataset (paged), stale pending and ready; no horizontal overflow. The 413 page at 375 px had no overflow and a 45 px tall link. |
| Keyboard | Native Tab and Enter: 413 recovery link, dataset summary links (logical order, visible focus ring), **Prepare analysis of version 1**, then Enter opened the preparation page, and **Retry validation**. Form fields in the journeys were set by script; only submits were native clicks or keys. This is not a full keyboard-only journey. |
| No JavaScript | **Not run with JavaScript disabled**, which the pane cannot do. As a proxy, I parsed server HTML without running scripts. It shows the native **Check for results** link, a CSRF-protected retry POST, the multipart upload, the limits list and server-rendered tags. The Django-client tests cover the same markup. |

**Gaps found, outside P7C scope.** The analysis preparation page (`p5b/start.html`) is the backend's unstyled local-review template. The commercial offer is raw JSON. Both are customer-visible once H05 links to them. I recorded them for P7D/P8C and did not change them.

The local server used `DEBUG=True` scratch settings, so its 404 page was Django's technical page. Production settings are unchanged.

## 6. Tests

| Check | Result |
|---|---|
| `uv lock --check`, `uv sync --locked` | OK (43 packages) |
| `ruff check`, `ruff format --check` | Passed; 168 files formatted |
| `manage.py check`, `makemigrations --check --dry-run` | No issues; no changes |
| Template compile | 135 of 135 (134 plus the new 413 override) |
| Focused `test_p7c_ingestion.py` and `test_p7c_backend.py` | **44 passed** (37 plus 7) |
| Full suite, isolated PostgreSQL and Redis | **486 passed** in 224.81 s (477 at `f28e0cc` plus 9 new) |
| `tests/browser_p7b.py` | **Not executed** (Playwright not installed) |

**New tests:** configured limits on both forms; limits fallback without context; early request-length 413; two-tab 409 that discards its answers (transactional); stale pending with retry; failed without mapping and ready with no retry; history tags across pages; history without ready or metadata; staging hides preparation.

**Updated assertions:** limits on the upload page; the 413 h1 and recovery link; the stale-revision copy and current revision; pending without retry; the exact analysis start link in the exclusions test; commercial boundary parametrized off and on with the exact server URL and no side effects.

The suite used its own PostgreSQL database and a throwaway Redis container on port 56393. The shared development Redis was not used.

## 7. Screenshots

New, in `docs/design/screenshots/p7c/stage-b/`:

| File | State |
|---|---|
| `01-upload-limits-desktop.jpg` | H01 limits on the new-dataset form |
| `02-413-file-handler-desktop.jpg` | H02 file-handler 413 with the focused recovery link |
| `03-413-early-rejection-desktop.jpg` | H02 early-length 413 |
| `04-two-tab-mapping-409-desktop.jpg` | H09 409 recovery |
| `05-ready-prepare-analysis-desktop.jpg` | H05 What next |
| `06-history-page1-tags-desktop.jpg` | H08 summary, notice and page 1 tags |
| `07-history-page2-latest-ready-desktop.jpg` | H08 Latest ready on page 2 |
| `08-stale-pending-retry-desktop.jpg` | H03 server-authorized retry |
| `09-replacement-upload-mobile.jpg` | H01 on the replacement form at 375 px |
| `10-retry-revealed-by-polling-desktop.jpg` | H03 retry after the polling navigation, which happened during a window I restarted (section 5) |
| `11-413-mobile.jpg` | H02 at 375 px |

**Superseded P7C-CL screenshots** (kept as history in `docs/design/screenshots/p7c/`):
- `01-upload-desktop` and `11-upload-mobile`: help text without limits.
- `06-pending-desktop`: the removed "Validation seems stuck?" disclosure.
- `06b-failed-desktop`: retry copy.
- `08-ready-desktop` and `14-ready-mobile`: What next.
- `10-version-history-desktop`: CSS-derived tags.
- `15-stale-revision-409-desktop`: 409 copy.

The screenshots contain only synthetic accounts and data. No token, cookie, password or secret appears.

## 8. Preservation

- Both feature freezes hold, and H09 stays in the backend. No status code changed: 413 stays 413, 409 stays 409.
- P8A terms, entitlement, sandbox gates and commercial navigation are unchanged. Production commerce and external AI stay disabled. No email was sent, no payment was processed and no paid API was called.
- CSRF, referrer policy, authentication, authorization, private storage and feature gates are untouched.
- P7D, P8B and P8C have not started.
- Not committed: `.claude/`, `deck/`, `docs/design/preview/`, `docs/design/references/`, credentials, environment files, databases, browser profiles and scratch files.

## 9. Publication and hosted CI

- **Code commit:** `65535b35cf8c5fc381e16d843dfeec5790023632`, pushed to `frontend/p7c-data-ingestion` as a fast-forward from `33abb8b` (it contains `f28e0cc`).
- **Hosted CI:** Foundation run [49973612233](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49973612233) succeeded on that exact SHA. Every step passed: lock sync, ruff check and format, `manage.py check`, migration checks, **486 passed** in 107.13 s, and the Redis/Celery worker smoke.
- **Branch head:** this report's docs-only follow-up commit, the direct successor of `65535b3`. It changes only documentation, and its own CI run is triggered by the push.
- **Not done:** no PR, no merge, no push to `integration/p7c-ingestion`, no deployment.

## 10. Handoff to Codex

1. Run both tests in `tests/browser_p7b.py` on the Stage B SHA, without disabling security controls (H10 / G03).
2. Merge `frontend/p7c-data-ingestion` into `integration/p7c-ingestion` (a fast-forward from `f28e0cc`). Confirm hosted CI on that exact head, then integrate into develop and confirm post-merge CI (G04).
3. Decide with the owner how to style or replace `p5b/start.html` and the JSON offer before customers reach them through H05 (P7D/P8C).
4. Note for the owner: the frontend polling window (12 × 5 s, in `static/js/app.js`) is shorter than the backend's 2-minute stale threshold. Retry therefore appears through refresh or **Check for results**, or through polling only on a visit that starts more than a minute after queueing. Lengthening the bounded window is a small frontend change if the owner wants it.
