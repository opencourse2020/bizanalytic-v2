# P7C backend handoff · Claude Code to Codex and owner

**Status:** proposals only. P7C changed no Python, model, form, view, URL, setting, migration, middleware or CI file. Every item below has a frontend fallback, which is already in place. The owner decides each item. None is recorded as approved.

- **Starting point:** develop `1232c3033cdd60095daf9bd7dc1a78de80f099b7`; technical baseline `a59b54c`.
- **Branch:** `frontend/p7c-data-ingestion`, uncommitted.
- **Scope:** the P5A ingestion routes, rendered through the P7C template overrides in `templates/p5a_ingestion/` and `templates/components/ingestion/`.

Field legend for each item:

1. route
2. template
3. existing context
4. missing information
5. proposed additive context
6. justification
7. security
8. query implications
9. required test
10. blocks acceptance?
11. fallback in place

## Summary

| ID | Item | Blocks P7C acceptance | Kind |
|---|---|---|---|
| P7C-H01 | Upload limits are not in the upload context | No | Additive context |
| P7C-H02 | 413 responses are plain text | No | New template, status unchanged |
| P7C-H03 | `retry_available` is not in the version context | No | Additive context |
| P7C-H04 | Some choice labels read as code ("Usd", "Ltl", "Mi") | No | Label text only |
| P7C-H05 | `analysis_available` is not in the version context | No | Additive context |
| P7C-H06 | A mapping 409 re-renders an unbound form and the customer's answers are lost | No | View behaviour |
| P7C-H07 | Capability display names exist only as a dashboard derivation | No | Additive context or shared mapping |
| P7C-H08 | "Latest ready" and "needs attention" are only knowable on page 1 of a version list | No | Additive context |
| P7C-H09 | Concurrent mapping submissions are last-write-wins | No (finalize is protected) | Decision or behaviour |
| P7C-H10 | `tests/browser_p7b.py` selectors updated for P7C markup; not executed here | Owner review: no. Integration: **yes**, until Codex runs the file | Shared end-to-end test |

---

## P7C-H01 · Upload limits

1. **Route:** `ingestion:upload`, `ingestion:replace`.
2. **Template:** `p5a_ingestion/upload.html`.
3. **Existing context:** `form`, `workspace` and, for the replace route, `dataset`.
4. **Missing information:** the configured `settings.INGESTION_LIMITS` (bytes, rows, columns, sheets, archive bytes).
5. **Proposed additive context:** `upload_limits = {"bytes": int, "rows": int, "columns": int, "sheets": int}` from `INGESTION_LIMITS`. Values are read-only, and `archive_bytes` is omitted because customers cannot act on it.
6. **Justification:** WP3 forbids hardcoded limits. Customers should see the real limits before choosing a file.
7. **Security:** these limits are not secret. They already appear indirectly in error messages. No user data is involved.
8. **Query implications:** none, because the values come from settings.
9. **Required test:** the upload page renders each configured limit, and overriding the setting changes the page.
10. **Blocks acceptance:** no.
11. **Fallback in place:** generic copy: "Upload limits for file size, rows, columns and worksheets apply; if a limit is reached you'll be told which." No number is invented.

## P7C-H02 · Styled 413

1. **Route:** `ingestion:upload`, `ingestion:replace` (view), and `apps/ingestion/middleware.py` (request body).
2. **Template:** new, for example `p5a_ingestion/upload_too_large.html`. It is not created by P7C, because P7C must not change view behaviour.
3. **Existing context:** none. The responses are `HttpResponse("Upload one file within the configured limit.", status=413)` from the view and `HttpResponse("The upload exceeds the size limit.", status=413)` from the middleware. Both are plain text.
4. **Missing information:** a customer-facing page with a way back to the upload form.
5. **Proposed additive context:** render the template with status **413 unchanged**, plus `workspace`, an optional `dataset` and `upload_limits` (H01). The middleware may lack a resolved workspace; it can render a minimal standalone page.
6. **Justification:** WP12 says "A styled 413 is a backend handoff". A plain-text dead end breaks the journey.
7. **Security:** the status code must stay 413. Do not echo the filename or size back, and do not reflect request headers.
8. **Query implications:** one workspace lookup at most. None in the middleware.
9. **Required test:** an oversized upload returns 413 with the styled page, a link back to the upload route and no echoed input. `tests/test_p7c_ingestion.py::test_oversized_upload_keeps_the_backend_plain_text_413` would then be updated deliberately, with owner approval.
10. **Blocks acceptance:** no.
11. **Fallback in place:** none possible from templates. P7C keeps the plain body, and a test pins the current behaviour.

## P7C-H03 · `retry_available` in the version context

1. **Route:** `ingestion:version`. Also the 400 and 409 re-renders from `_render_version`.
2. **Template:** `p5a_ingestion/version.html`, in the pending and failed states.
3. **Existing context:** `version` (state, `queued_at`, `mapping`), `failure` and `action_error`.
4. **Missing information:** whether retry would currently be accepted. `services.retry_available(version)` decides this, and the dashboard already uses it (`apps/workspaces/dashboard.py`).
5. **Proposed additive context:** `retry_available: bool = services.retry_available(version)`.
6. **Justification:** WP7 says "retry only when available". Without the flag, the pending page cannot tell a stale job from a running one.
7. **Security:** none new. The POST route still enforces the same rule and returns 409.
8. **Query implications:** none, because the version is already loaded.
9. **Required test:** pending under 2 minutes shows no retry button; pending past the delay, and failed with a mapping, show it.
10. **Blocks acceptance:** no.
11. **Fallback in place:** failed versions with a mapping show **Retry validation**, which matches the service rule. Pending versions put retry inside a "Validation seems stuck?" disclosure, with copy saying a running job declines the request. Verified in the browser: the early retry returned the backend's real 409 ("Validation retry is unavailable until the job fails or is stale."), and after the delay the retry succeeded.

## P7C-H04 · Choice labels

1. **Route:** `ingestion:version` (mapping form).
2. **Template:** `components/ingestion/option_select.html`, used by `mapping_form.html`.
3. **Existing context:** the `MappingForm` choice fields, whose labels are derived from the codes ("Usd", "Ltl", "Mi" and similar).
4. **Missing information:** customer-ready labels: "USD", "LTL (less than truckload)", "mi".
5. **Proposed additive context:** explicit labels on the form's choices. Values stay unchanged.
6. **Justification:** labels that read as typos undermine trust in a financial confirmation step.
7. **Security:** none. Values, validation and stored data are unchanged.
8. **Query implications:** none.
9. **Required test:** the rendered option text for currency, mode and unit choices.
10. **Blocks acceptance:** no.
11. **Fallback in place:**
    - Codes (currencies, units) show the raw value.
    - `ltl` shows "LTL (less than truckload)" and `road_other` shows "Other road".
    - All other labels come from the backend.
    - Option values are never rewritten. This is pinned by `test_mapping_labels_suggestions_and_required_markers`.

## P7C-H05 · `analysis_available`

1. **Route:** `ingestion:version` (ready state).
2. **Template:** `p5a_ingestion/version.html`, "What next".
3. **Existing context:** `app_features.analytics` from the context processor.
4. **Missing information:** whether this version can start an analysis now (`apps.analytics.services.analysis_available(version)`).
5. **Proposed additive context:** `analysis_available: bool`. Optionally add `analysis_start_url`, only when true.
6. **Justification:** WP9 says no auto-launch. Without the flag the page can only link to the analyses list, not to a start action for this version.
7. **Security:** must respect the same entitlement and feature gates as the analytics views. The flag is informational only; the POST still enforces it.
8. **Query implications:** whatever `analysis_available` costs. Keep it O(1).
9. **Required test:** the ready page shows a start link only when the flag is true, and never auto-submits.
10. **Blocks acceptance:** no.
11. **Fallback in place:** "Go to analyses" links to `analytics:history` when `app_features.analytics` is on. Otherwise it reads "Analysis isn't available…". There is no link to `analytics:start` and no form.

## P7C-H06 · Mapping 409 loses the customer's answers

1. **Route:** `ingestion:mapping` (POST), on `TransitionError` with a stale revision.
2. **Template:** `p5a_ingestion/version.html`.
3. **Existing context:** on 409, `_render_version(..., error=...)` with an **unbound** `MappingForm(version=version)`.
4. **Missing information:** the submitted answers.
5. **Proposed additive context:** none required. One option is to re-render the bound form **only for the confirmation fields** (source label, currency, period, charge basis, defaults), while column selections reset to the new suggestions.
6. **Justification:** a customer who filled in the financial confirmations loses them when another tab switches the worksheet.
7. **Security:** re-rendering posted values is already done for 400s. The CSRF token and revision come from the new render.
8. **Query implications:** none.
9. **Required test:** a stale revision returns 409, the confirmation answers are preserved, and the column selections show the new suggestions.
10. **Blocks acceptance:** no. Resetting is arguably correct, because the preview changed.
11. **Fallback in place:** the 409 banner reads "That didn't go through. The source preview changed. Confirm the current worksheet and mapping." and the page shows the version as it is now. Browser evidence: a stale tab submitted after a worksheet switch in another tab, and the response was 409 with the source label blank (`15-stale-revision-409-desktop.jpg`).

## P7C-H07 · Capability display names

1. **Route:** `ingestion:version` (review and ready), `workspaces:home`.
2. **Template:** `components/ingestion/capabilities.html` and `capability_name.html`.
3. **Existing context:** `capabilities` keyed by ID (16 IDs). The dashboard derives names as `key.replace("_", " ").capitalize()`.
4. **Missing information:** one authoritative name per capability ID.
5. **Proposed additive context:** a `name` per capability in the stored payload, or a shared mapping exported to templates.
6. **Justification:** two surfaces must never name the same capability differently.
7. **Security:** none.
8. **Query implications:** none.
9. **Required test:** every capability ID renders the same name on the dashboard and on the version page.
10. **Blocks acceptance:** no.
11. **Fallback in place:** `capability_name.html` reproduces the dashboard derivation exactly. This is pinned by `test_capability_names_match_the_dashboard_vocabulary`.

## P7C-H08 · Latest ready and needs attention beyond page 1

1. **Route:** `ingestion:dataset` (paginated version list).
2. **Template:** `components/app/version_history.html`.
3. **Existing context:** the page of versions. Each has `state` and `is_ready` through `state`.
4. **Missing information:** the dataset's latest ready version number, and whether any version needs action, when those fall outside the current page.
5. **Proposed additive context:** `dataset.latest_ready_number: int | None` and `dataset.needs_attention: bool`, computed in the view, with no template queries.
6. **Justification:** WP11 distinguishes latest uploaded, latest ready and needs attention.
7. **Security:** workspace-scoped, like the existing list.
8. **Query implications:** one aggregate query (`Max` filtered on ready, `Exists` on action states).
9. **Required test:** with more than one page of versions, the tags are correct on every page.
10. **Blocks acceptance:** no.
11. **Fallback in place:**
    - "Newest version" marks `forloop.first` on page 1.
    - "Latest ready" goes on ready rows, with a CSS sibling rule showing only the first.
    - "Action needed" marks select_sheet, mapping, review and failed.
    - All of these appear on page 1 only, with no template queries.
    - Verified in the browser (`10-version-history-desktop.jpg`, `10b-version-lifecycle-desktop.jpg`).

## P7C-H09 · Concurrent mapping submissions are last-write-wins

1. **Route:** `ingestion:mapping` (POST).
2. **Template:** `p5a_ingestion/version.html`.
3. **Existing context:** `revision` = `version.inspection["revision"]`. It is regenerated only when the file is re-inspected (upload, worksheet switch).
4. **Observation (browser, 2026-12-16):** two tabs opened version 4 of a synthetic dataset. Tab B submitted a mapping and the version moved to review. Tab A then submitted its own older form, which was **accepted (302)**, re-queued validation and replaced tab B's answers. No 409 was returned.
5. **Proposed additive context or decision:** either accept last-write-wins as intended (owner decision), or rotate a mapping revision on each accepted mapping submit so a stale form gets 409.
6. **Justification:** customers can unknowingly overwrite a colleague's mapping.
7. **Security:** no bypass. Finalizing **is** protected: `review_token` is the validation `job_id`, so a finalize from a page showing older results returns 409 "Validation changed. Review the latest results before finalizing." That was verified in the browser.
8. **Query implications:** none.
9. **Required test (if changed):** a second mapping POST carrying the previous revision gets 409.
10. **Blocks acceptance:** no. The results a customer finalizes are always the ones they saw.
11. **Fallback in place:** none needed for safety. The UX spec records the behaviour.

## P7C-H10 · Shared browser regression `tests/browser_p7b.py`

1. **Route:** `ingestion:version` (mapping, ready).
2. **Template:** `components/ingestion/mapping_form.html` (charge basis radio cards) and `p5a_ingestion/version.html` (reprocess form inside a disclosure).
3. **Existing test:** Codex's Playwright test `test_customer_forms_in_chromium` used `select_option("inclusive")` on `[name="charge_basis"]`. It also clicked `form[action$="/reprocess/"] button` directly, but that button is now inside a closed `<details>`.
4. **Problem:** against P7C markup, both steps would fail. The radios are not a `<select>`, and Playwright waits for a hidden button to become visible.
5. **Change made (selectors only, no assertion changed):**

   ```diff
   -            page.locator('[name="charge_basis"]').select_option("inclusive")
   +            # P7C renders the charge basis as radio cards (P7C-H10).
   +            page.locator('[name="charge_basis"][value="inclusive"]').check()
   ...
   +            # P7C keeps reprocess inside a disclosure on the ready page (P7C-H10).
   +            page.locator('details:has(form[action$="/reprocess/"]) > summary').click()
                submit('form[action$="/reprocess/"] button')
   ```

6. **Justification:** radio cards carry each option's consequence and are never preselected (WP6). Reprocess is secondary and needs explaining (WP11).
7. **Security:** no change. The test still posts natively through the real CSRF middleware.
8. **Query implications:** none.
9. **Required test:** run `tests/browser_p7b.py` with Codex's isolated command on the combined tree. **It was not run here.** Playwright and its browsers are not installed in this environment, and nothing was downloaded. The selectors were checked on the real pages in the browser pane, and each matches exactly one visible element.
10. **Blocks acceptance:** it does not block owner review. It **does block integration** until Codex confirms or replaces this edit and runs the file. The unchanged `form[action$="/mapping/"] button` selector still resolves to the mapping form's single button.
11. **Fallback:** if the owner prefers not to touch Codex's file, revert these two hunks. The UX alternative is a `<select>` for charge basis and a visible reprocess button.
