# P7C-CL completion report · Production-quality data ingestion customer experience

**Prepared by:** Claude Code. **Date:** 2026-12-16. **Status:** ready for owner review, under the conditions in section 16.

Nothing has been committed, pushed or merged. P7D has not been started.

## 1. Starting SHA

- **Branch base:** verified develop closeout `1232c3033cdd60095daf9bd7dc1a78de80f099b7` ("docs(p7b): close phase after successful develop integration CI").
- **Technical baseline:** merge `a59b54c` (develop CI 49765477891). It has 422 PostgreSQL tests, 2 actual-browser regressions and 118 compiled templates.

## 2. Branch

- `frontend/p7c-data-ingestion`, local worktree `D:/django/bizanalytic-v2-frontend`. All changes are uncommitted.
- Codex's worktree (`D:/django/bizanalytic-v2-backend`) and P8A were not touched.

## 3. Route inventory

All 11 `ingestion:` routes are mapped to their views, methods, status codes and context in [the UX specification, section 1](P7C_INGESTION_UX_SPECIFICATION.md#1-route-inventory-wp1).

- P7C overrides `p5a_ingestion/upload.html` (routes `upload` and `replace`) and `p5a_ingestion/version.html` (`version`, plus the 400/409 re-renders of `worksheet`, `mapping`, `finalize`, `retry` and `reprocess`).
- It extends the P7B `dataset.html` and `components/app/version_history.html`.
- No URL, view or status code changed.

## 4. Screens and states

The screens and states are:

- upload, new and replace, including its 400 state;
- worksheet selection, and the inline worksheet switcher;
- inspection facts, duplicate-file note, formula-cell note and preview;
- mapping, including the 400 state (non-field and field errors);
- financial and measurement confirmations;
- pending, failed, blocked review, review with exclusions and ready;
- the 409 banner for every action;
- dataset version history with tags.

[UX specification, section 3](P7C_INGESTION_UX_SPECIFICATION.md#3-screens-and-states) gives the full state-to-screen table.

## 5. Contract compliance

| Rule | How it holds |
|---|---|
| `MappingForm` and ingestion Python unchanged | `git diff` shows no change under `apps/`, `config/` or migrations. `makemigrations --check` reports no changes. |
| Every mapping field rendered exactly once with its backend name | `test_mapping_form_renders_every_backend_field_exactly_once` |
| Hidden `revision`, `review_token` and CSRF kept | Tests and the browser: the 409 on a stale revision and on a stale token both came from the backend |
| Suggestions are not confirmations | "Suggested" chip on an unbound first render only. Charge basis, excluded components and the attestation are never preselected (tests) |
| Exclusion counts apart from issue occurrences | `test_review_with_exclusions_keeps_counts_apart_and_requires_acceptance` |
| Acceptance not preselected; no auto-launch | The finalize form tests. The ready page has no analytics start link or form |
| No percentages, ETAs or readiness score | `test_pending_is_truthful_bounded_and_has_no_progress_figures` (regex) |
| No hardcoded limits | `test_upload_page_is_a_native_multipart_form_without_hardcoded_limits` |
| Status codes unchanged; 413 plain | `test_oversized_upload_keeps_the_backend_plain_text_413` |
| No template queries | `test_version_page_query_count_is_bounded` (at most 15) |

## 6. UX decisions

1. **The stepper follows backend state only.** It shows 5 steps, no progress figures, and one row at every width.
2. **Upload:** native input with an optional drop zone, filename and size echo, a submit-once guard, generic limits copy and a "Your file stays private" note. After a 400 it says the file must be chosen again.
3. **Inspection before mapping.** "What we found in the file" shows format, worksheet, encoding, separator, records (with an approximate flag), columns and the duplicate and formula notes. The preview table scrolls inside its own region.
4. **Mapping in groups:**
   - the required fields first;
   - five disclosures labelled Recommended, Financial, Units, Delivery and Optional;
   - a group opens itself on an error or on ambiguity.
5. **Confirmations always visible**, with explanatory disclosures for the date and number format and for the file-wide defaults. Charge basis uses radio cards that spell out each consequence.
6. **Review:** records first, then exclusions by reason with a total, then issues with blocking ones first, then the presence table in a disclosure.
7. **Capabilities:** available first, then structure-only with a caveat, then unavailable in a disclosure.
8. **Processing:**
   - manual "Check for results";
   - bounded polling on the existing GET route (12 × 5 s);
   - retry behind "Validation seems stuck?" while pending, and primary when failed.
9. **History:** "Newest version", "Latest ready" and "Action needed" tags. The copy says new versions never change earlier ones or anything produced from them.
10. **Fixes found during browser verification:**
    - **Disclosure markers.** A flex `summary` lost its marker, so a turning chevron was added.
    - **Deep links.** `#change-mapping` now opens its disclosure on arrival.
    - **Polling target.** Polling now targets the version URL from `data-bz-poll`. Before this, a 409 page served at `/retry/` polled `GET /retry/` and got 405.
    - **Stepper layout.** It no longer wraps at 375 and 1024 px.

## 7. Accessibility

WCAG 2.2 AA is the target. **No certification is claimed.**

What the pages provide:

- Visible labels on every control and "Required" chips.
- A linked error summary that takes focus (`role="alert"`, `tabindex=-1`). Field errors are also shown inline and carry `aria-describedby`.
- `aria-current="step"` plus hidden "Step N of 5" text.
- `role="status"` for polling.
- Severity as text chips.
- A focusable, labelled preview region with a caption.
- 2.75 rem controls on mobile and a reduced-motion guard on the chevrons.

What was checked:

- In the browser: focus landing on the error summary after the 400s, label presence and no overflow at 375 px.
- By tests: `test_every_canonical_field_has_a_business_label`.

What was not done: no automated axe or WAVE run and no screen-reader session. This is listed in section 14.

## 8. Automated tests

All runs were local, on the disposable PostgreSQL 14 cluster (port 55499). Codex's credentials were not used.

| Check | Result |
|---|---|
| `uv lock --check` | OK |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 155 files already formatted |
| `manage.py check` | No issues |
| `makemigrations --check --dry-run` | No changes detected |
| Template compile (`templates/` and `apps/*/templates`) | 133 of 133 (baseline 118 plus 15 new) |
| Focused `tests/test_p7c_ingestion.py` | **26 passed** (after the final test-file edits) |
| Full PostgreSQL suite | **448 passed** in 138.32 s (422 baseline plus 26). This run came after the final template, CSS and JS changes. Later edits touched only documentation and `tests/browser_p7b.py`, which pytest does not collect, and no test reads the edited documents. |
| `tests/browser_p7b.py` (2 Playwright tests) | **Not run.** Playwright and its browsers are not installed and nothing was downloaded. As written, the test was incompatible with P7C markup at two selectors. The selectors were patched (P7C-H10), checked on the live pages, and **remain unexecuted**. |

The 26 new tests use real routes through the Django test client. Covered: upload, replace, 400, 413, CSV and XLSX inspection, the duplicate note, worksheet selection and 400, formula cells, escaping, mapping completeness, labels and suggestions, mapping 400 group opening, the stale-revision 409, CSRF enforcement (`enforce_csrf_checks`), exclusions, finalize 409s, ready, blocking and recovery, pending, retry 409 with the poll URL, failed, a bound form on an unavailable action, capability names, field labels, dataset tags and the query bound.

## 9. Browser results

**Environment:**

- The real app ran under `runserver` with `config.settings.local` on a separate local database (`p7c_app`) and a synthetic account, signed in through the real login form.
- Every action was a native POST through the real CSRF middleware. No `P7B_HARNESS_REFERRER`, header rewriting, exemption or preview route was used.
- In the two-tab steps of journey G, form **values were set by script** and only the submit was a native click.

| Journey | Result |
|---|---|
| A · clean CSV | Uploaded, then inspection (CSV, UTF-8-SIG, comma, 4 records, 24 columns), confirmations, Validate, review (4/4 accepted), Finalize, ready. The ready page's "What next" shows a link only. |
| B · XLSX worksheet | Upload 400 (no file) with focus on the summary and the name kept. Then upload of `two_sheets.xlsx`, `select_sheet`, Use this worksheet, mapping with the inline switcher. |
| C · exclusions | Double-clicking Upload created exactly one version. A mapping 400 ("Map a mode column or declare one mode for the file.") kept the answers and opened every group. After the fix: review with 8 records, 3 accepted and 5 excluded; reasons 4 + 1 with a total of 5; issues listed separately. Finalize without acceptance returned 409. |
| D · blocking and recovery | Slash dates with ISO order gave a blocking "A slash-date could be month-first or day-first.", no finalize form, and "Change the mapping and validate again". Remapping with month/day/year cleared the block and the finalize form appeared. |
| E · failure and retry | **Real queue failure:** an extra local server on the same database used an unreachable broker URL, giving `queue_unavailable`, "Validation didn't finish", Retry. Retry on the eager server reached review. **Real pending:** a server with an in-memory broker and no worker left the version pending, and polling was observed. An early retry got the backend's 409. After 2 minutes, retry reached review. Codex's broker was not used. |
| F · version lifecycle | Replacement uploads (v2, v3), reprocess of v1 into v4 at mapping, and tags "Newest version", "Latest ready" (v2 only) and "Action needed". |
| G · security and stale submission | A stale `review_token` (remapped in another tab) on finalize returned 409 "Validation changed…". A worksheet switch in another tab, then a mapping submit, returned 409 "The source preview changed…" with answers reset (H06). A remap from an older page with the same inspection was **accepted** (H09). CSRF rejection was exercised only by pytest; it was not reproduced in the browser. |
| Responsive | 375 px on upload, mapping, review and ready; 768, 1024 and 1440 px measured on one mapping page; 1280 px across the desktop journeys. No horizontal overflow was found, the stepper stayed on one row, and mapping cards stacked on mobile. |
| No JavaScript | **Not run with JavaScript disabled** (the pane cannot disable it). The baseline rests on native forms and `<details>`, plus the test client, which runs no JavaScript. |

## 10. Screenshots

All are actual routes on `localhost`, under `docs/design/screenshots/p7c/`.

**Desktop (1280 px emulation, or the pane's own width):**

- `01-upload`, `01b-upload-error`
- `02-inspection`, `02b-worksheet`
- `03-mapping`, `04-financial-confirmations`, `05-mapping-400`
- `06-pending`, `06b-failed`
- `07-review-exclusions`, `08-ready`, `09-blocking`
- `10-version-history`, `10b-version-lifecycle`
- `15-stale-revision-409`

**Mobile (375 px):** `11-upload-mobile`, `12-mapping-mobile`, `13-review-mobile`, `14-ready-mobile`.

The mobile review shot shows a review without exclusions; the desktop shot `07` shows exclusions. Screenshots `01`–`05`, `07`–`09` and `02b` predate two late fixes: the stepper connector rules (1199 px and below) and the disclosure chevrons (every width, so earlier shots show `<details>` summaries without a chevron).

## 11. Changed files

**New:**

- `templates/p5a_ingestion/upload.html`, `templates/p5a_ingestion/version.html`
- `templates/components/ingestion/`: `stepper`, `form_errors`, `map_select`, `option_select`, `mapping_form`, `source_preview`, `worksheet_form`, `field_name`, `capability_name`, `validation_review`, `issue`, `capabilities` and `finalize_form` (13 files, each `.html`)
- `tests/test_p7c_ingestion.py`
- `docs/design/P7C_COMPLETION_REPORT.md`, `P7C_INGESTION_UX_SPECIFICATION.md`, `P7C_BACKEND_HANDOFF.md`
- `docs/design/screenshots/p7c/` (19 images)

**Modified:**

- `static/css/pages/app.css` (appended P7C section)
- `static/js/app.js` (P7C enhancements block)
- `templates/components/app/version_history.html` (tags)
- `templates/p5a_ingestion/dataset.html` (one sentence)
- `templates/p5a_ingestion/history.html` (comment)
- `tests/browser_p7b.py` (two selector hunks, P7C-H10)
- `docs/design/COMPONENT_CATALOG.md`, `PROJECT_STATUS.md`, `HANDOFF.md` (additions only)

**Not part of the change, and never to be committed:**

- `.claude/launch.json`
- the scratch runners and seed scripts
- `deck/`, `docs/design/preview/*` and `docs/design/references/`

## 12. Handoffs

The handoffs are P7C-H01 to P7C-H10, in [P7C_BACKEND_HANDOFF.md](P7C_BACKEND_HANDOFF.md). Each lists route, template, existing context, missing information, proposed additive context, justification, security, query implications, required test, blocking status and fallback.

- **H01–H09** are non-blocking and have fallbacks in place.
- **H10** needs Codex's coordination, because it touches a shared end-to-end test that was not executed here.

## 13. Feature freeze

- Both feature freezes still hold.
- Nothing was changed in P5A–P5D or P6A/P6B logic, the public sample, billing, P7D or P8A.
- No dependency, framework, setting, migration, URL, CI or infrastructure change was made.
- Nothing was deployed.

## 14. Limitations

1. `tests/browser_p7b.py` was not executed. Its selectors were patched for P7C markup and are unverified in Playwright (H10).
2. No run was made with JavaScript disabled, and no automated accessibility scanner or screen-reader session was run.
3. CSRF rejection is evidenced by pytest only, not by a browser.
4. Journey E used extra local server instances with substitute brokers to produce real failed and pending states. Journey G set form values by script.
5. The upload limits, styled 413, retry availability, analysis availability, capability names and the tags beyond page 1 rely on fallbacks until H01–H08 are decided.
6. Concurrent mapping is last-write-wins (H09). Only finalize is stale-protected.
7. Not exercised in the browser:
   - the drag-and-drop path of the drop zone (the native input was used);
   - the poller's reload on a state change and its 12-attempt stop.
   The poller's GETs to the version URL were observed, including from a 409 page.

## 15. Proposed owner decisions (none recorded as approved)

- **P7C-D1:** accept the journey, the stepper and the state presentation in sections 3–6 of the UX specification.
- **P7C-D2:** accept charge-basis radio cards and reprocess-in-disclosure, together with the coordinated `tests/browser_p7b.py` selector change (H10). The alternative is a `<select>` and a visible reprocess button.
- **P7C-D3:** decide H09. Either accept last-write-wins for mapping, or ask Codex to rotate a mapping revision.
- **P7C-D4:** prioritise H01–H08 for Codex (suggested order: H03, H05, H02, H01, H06, H08, H04, H07).
- **P7C-D5:** authorize commit, publication and hosted CI for `frontend/p7c-data-ingestion` once H10 is run.

## 16. Readiness

The implementation is complete and verified locally:

- 448 of 448 PostgreSQL tests pass;
- 133 of 133 templates compile;
- browser journeys A–G pass on real routes, with the exceptions listed in section 14.

No backend contract issue blocks the frontend: every gap has a working fallback. Before integration, Codex must run the shared Playwright regression with the H10 selector update. It remains unexecuted here.

**P7C-CL COMPLETE — READY FOR OWNER REVIEW**
