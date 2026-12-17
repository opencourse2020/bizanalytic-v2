# P7C ingestion UX specification

This document describes the production customer journey for P5A ingestion: upload, inspect, choose a worksheet, map, confirm financial meaning, validate, review, accept exclusions, finalize, then enter analysis. It applies the P5A contract (`docs/contracts/INGESTION_CONTRACT.md`) without changing it.

**Rules everywhere**

- Every screen is a server-rendered Django template on an existing `ingestion:` route.
- Every action is a native form POST with CSRF.
- JavaScript only enhances a page; no function depends on it.
- No percentage, ETA, readiness score, savings or fabricated figure appears anywhere.

## 1. Route inventory (WP1)

| Route name | Path under `/workspace/<id>/datasets/` | Method | View → template | Context consumed | P7C template |
|---|---|---|---|---|---|
| `ingestion:history` | `` | GET | `history` → `p5a_ingestion/history.html` | `workspace`, datasets page | P7B override (comment updated) |
| `ingestion:upload` | `upload/` | GET, POST | `upload` → `upload.html` | `workspace`, `form` (`name`, `source`) | **new override** |
| `ingestion:dataset` | `<dataset>/` | GET | `dataset_detail` → `dataset.html` | `workspace`, `dataset`, versions page | P7B override, plus a version note and tags |
| `ingestion:replace` | `<dataset>/upload/` | GET, POST | `upload` → `upload.html` | `workspace`, `dataset`, `form` (`source`) | **new override** |
| `ingestion:version` | `<dataset>/versions/<n>/` | GET | `version_detail` → `version.html` | `workspace`, `dataset`, `version`, `inspection`, `validation`, `capabilities`, `failure`, `action_error`; `worksheet_form`, `mapping_form`, `finalize_form` by state | **new override** |
| `ingestion:worksheet` | `…/worksheet/` | POST | 302 on success, 400 bound `worksheet_form`, 409 `action_error` | as version | `version.html` |
| `ingestion:mapping` | `…/mapping/` | POST | 302 on success, 400 bound `mapping_form`, 409 unbound plus `action_error` | as version | `version.html` |
| `ingestion:finalize` | `…/finalize/` | POST | 302 on success, 400 bound, 409 `action_error` | as version | `version.html` |
| `ingestion:retry` | `…/retry/` | POST | 302 on success, 409 `action_error` | as version | `version.html` |
| `ingestion:reprocess` | `…/reprocess/` | POST | 302 to the new version, 409 `action_error` | as version | `version.html` |
| `ingestion:source` | `…/source/` | GET | download of the original file | n/a | linked as "Download original file" |

Status codes are unchanged. An oversized upload returns the backend's plain-text 413 (P7C-H02).

## 2. Journey and stepper (WP2)

`components/ingestion/stepper.html` derives the step **only** from `version.state`:

| Step | Shown for | Label |
|---|---|---|
| 1 | no version yet (`"upload"`), `select_sheet` | Upload and inspect |
| 2 | `mapping` | Confirm mapping |
| 3 | `pending`, `failed` | Validate |
| 4 | `review` | Review |
| 5 | `ready` | Ready |

How the stepper reads and lays out:

- **Screen readers:** the current step carries `aria-current="step"` and the hidden text "Step N of 5". Completed steps show a ✓ and the hidden text "(done)".
- **Below 576 px:** only the current label is visible, all five steps stay on one row, and the current label wraps inside its own step.
- **992–1199 px** (sidebar visible): connectors shorten so all five labels fit.
- The stepper shows only position, never progress or time.

## 3. Screens and states

| State or screen | What the customer sees | Primary action | Secondary |
|---|---|---|---|
| Upload (new) | Dataset name, file input (drop zone when JS is on), privacy note, "Before you upload" checklist, generic limits copy | Upload and inspect | Cancel |
| Upload (replace) | File input only; "creates a new version… existing versions stay as they are" | Upload and inspect | Cancel to the dataset |
| Upload 400 | Error summary (focused, linked), bound name, "Choose the file again: browsers don't keep a selected file after an error." | same | |
| `select_sheet` | Worksheet card | Use this worksheet | |
| `mapping` | "What we found in the file" (format, worksheet, encoding, separator, record count, approximate flag, columns), duplicate-file note, formula-cell note, preview table; mapping form | Validate data | Inline worksheet switcher (XLSX) |
| Mapping 400 | Error summary first; every group with an error opens and shows "Needs correction"; answers kept | Validate data | |
| `pending` | "Validating N source records", live status line, Check for results | (none) | "Validation seems stuck?" retry |
| `failed` | Backend failure message; "Your mapping is saved" | Retry validation (when a mapping exists) | Change the mapping (disclosure) |
| `review`, blocked | Alert "This version can't be finalized yet"; issues with blocking ones first; no finalize form | Change the mapping and validate again | Upload a corrected file |
| `review` | Record counts, exclusions by reason, issues, capability coverage, finalize card | Finalize version N | Change the mapping and validate again |
| `ready` | Success alert, facts list (records, period, currency, reported charge, source, read-only note), capability coverage, What next | Go to analyses (when the feature is on) | Reprocess as a new version (disclosure) |
| 409 (any action) | "That didn't go through." plus the backend reason; the page shows the version as it is now | as the current state | |
| Dataset page | Versions with "Newest version", "Latest ready" and "Action needed" tags | Upload a new version | |

## 4. Mapping and confirmations (WP5, WP6)

- **Columns.** Every `column_<field>` select renders exactly once:
  - The four required fields come first.
  - Five `<details>` groups follow: Route, carrier and mode (Recommended); Charges (Financial); Distance, weight and load (Units); Delivery (Delivery); Contract rates, references and accounting (Optional).
  - Labels are business names (`field_name.html`, 41 aliases), and the exact backend field name is the select's `name`.
- **Suggestions are not confirmations.**
  - A **Suggested** chip appears only on a first, unbound render, for a pre-selected column with no prior mapping.
  - The intro says suggestions were "matched by name only".
  - Nothing is preselected for charge basis, excluded components or the attestation.
- **Groups open themselves** when they contain a field error, a non-field error (all open), or the backend's ambiguity help (flagged "!"). A field error is never hidden in a closed group.
- **Confirmations** (section "Confirm what the file means", always visible):
  - **Source and scope:** source label, currency (the code itself), reporting period.
  - **Charge basis:** a radio card for each option, with its consequence spelled out.
  - **Excluded components** and the disjoint checkbox.
  - **"How values are written"** (date order, number format), with an explanatory disclosure.
  - **"Defaults for the whole file"** (mode, distance, distance basis, weight, volume, delivery clock, contract basis and charge), with an explanatory disclosure.
  - **The shipper attestation**, which must be ticked on every submit.
- **Hidden fields:** `revision` and CSRF.

## 5. Validation review (WP8)

Counts are kept apart:

- **Records:** source, accepted and excluded, as KPIs.
- **Why records were excluded:** one row per first reason, with nonzero reasons only. The footer total equals `excluded_count`, and the copy says each record is counted once.
- **Validation issues:** occurrence counts. Copy says they "don't add up to the excluded total". Blocking issues are listed first. Each issue shows its severity chip, message, correction, field, occurrences and first source rows, or "applies to the whole file".
- **Empty and unreadable values by mapped column:** from `field_presence`, in a disclosure.

Issue counts are never summed as excluded shipments.

## 6. Finalize (WP9)

- The finalize card appears only when `finalize_form` is present (review, not blocked). It keeps `review_token` hidden.
- The card lists what finalizing does, including "Finalizing doesn't start an analysis or a report."
- With exclusions, an **unchecked** "I accept excluding N records and the reduced coverage that follows." checkbox is required. The backend returns 409 without it.
- A stale `review_token` (validation re-ran) returns 409 "Validation changed…", and the page re-renders the current results.
- Nothing launches analyses or reports automatically. Ready shows a link only.

## 7. Capabilities (WP10)

- **Available** is listed first, with "n of N accepted records eligible".
- **Structure only** comes next, with "…have the columns it needs. That alone doesn't mean it can run."
- **Not available with this data** sits in a `<details>`, which is open when the version is blocked.
- Names match the dashboard (P7C-H07). There is no readiness score or percentage.

## 8. Processing (WP7)

- **Pending** is honest about what is known: a spinner, "Validation runs in the background. You can leave this page…", and a manual **Check for results** link, which is a GET to the version route.
- **With JavaScript:**
  - Bounded polling GETs the **version URL** from `data-bz-poll` (never the address bar, which may show a POST-only route after a 409) every 5 seconds, at most 12 times.
  - When `data-bz-version-state` or `data-bz-retry-available` changes, the page reloads; otherwise it stops with "Still validating. Refresh the page later to check again."
  - Status text lives in `role="status"`. There are no percentages or ETAs.
- **Retry (Stage B, H03):** shown only when the server's `retry_available` is true.
  - Pending, not yet stale: "If validation stalls, an option to run it again appears here."
  - Pending and stale: a `.bz-retry-note` headed "Validation is taking longer than expected", with a primary **Retry validation** button.
  - Failed: the retry form appears only when `retry_available` is true.
  - The poll window (about 60 s) is shorter than the backend's 2-minute stale threshold, so retry usually appears on refresh or **Check for results**.

## 9. History and versions (WP11)

- **Stage B (H08):** tags come from server metadata on every page, not from position or CSS.
  - **Newest version:** the row whose number equals `latest_version_number`.
  - **Latest ready:** the row whose number equals `latest_ready_number`, on whichever page it falls.
  - **Action needed:** the version's `needs_attention`: select_sheet, mapping, review, failed, or pending that is stale with a saved mapping. A stale pending row reads "Validation seems stalled. Open the version to run it again".
- The dataset summary above the list links "Newest: version N" and "Latest ready: version N", or says "none yet". An `alert-warning` notice appears when the dataset needs attention and adds "it may be on another page" when the list is paginated.
- The dataset page and the replace page state that a new version never changes earlier versions "or anything already produced from them".
- Reprocess copy: "Creates a new version from the same original file, starting at the mapping step. This version, and anything already produced from it, stays unchanged."
- Nothing implies a replacement updates reports. There are no template queries.

## 10. Concurrency (observed behaviour)

| Situation | Backend result | UI |
|---|---|---|
| Worksheet switched in another tab, then a mapping submit from the old page | 409 (revision changed) | "The source preview changed…"; answers reset (P7C-H06) |
| Mapping resubmitted from an older page (another tab already submitted) | **409** (opaque revision, H09) | "Nothing from that request was saved…"; link to **Change the mapping**; latest saved mapping shown; attestation unticked; earlier answers not reused |
| Finalize from a page showing older results | 409 "Validation changed…" | Current results re-rendered |
| Retry while the job is younger than 2 minutes | 409 | Backend message shown |
| Double-click on upload | One version was created in the browser test (submit-once guard) | Button shows its busy label |

## 11. Security (WP12)

- H0 is preserved. No `P7B_HARNESS_REFERRER`, header rewriting, CSRF exemption, trusted null origin or certificate bypass was used.
- All browser evidence comes from real routes.
- Untrusted dataset names, headers and cells are auto-escaped (`test_untrusted_names_headers_and_cells_are_escaped`). `|safe` is never used on data.
- JavaScript writes only `textContent`.
- No status code is changed. The 413 is now a styled standalone page (H02) rendered without a request: no customer data, submitted values or CSRF field.

## 12. Responsive and accessibility (WP13)

- **Widths checked on real routes:** 375 px on upload, mapping, review and ready; 768, 1024 and 1440 px measured on one mapping page; 1280 px through every desktop journey. No horizontal page overflow was found in those checks. The preview table scrolls inside a focusable, labelled region.
- **Stage B widths:** 375, 768, 1024, 1280 and 1440 px on upload (limits), the paginated dataset page, stale pending and ready; 375 and 1280 px on the 413 page. No overflow was found.
- **Below 576 px:**
  - Mapping rows become stacked cards with full-width 2.75 rem controls.
  - The upload drop zone and the facts list stack.
- **Accessibility target:** WCAG 2.2 AA as a target, with no certification claimed.
  - Every control has a visible `<label>`. Required fields carry a "Required" chip.
  - Errors are linked from a focused summary (`role="alert"`) and repeated beside each field.
  - Severity is shown as text, not colour alone. `<details>` summaries show a turning chevron and keep the base focus ring. Reduced motion is respected.
  - Headings form one outline per page.
- **No JavaScript:**
  - Every action is a native form. Disclosures are native `<details>`.
  - The drop-zone hint and filename echo appear only with `.bz-js`.
  - Pending offers the manual Check for results link.

## 13. JavaScript enhancements (`static/js/app.js`)

1. A `bz-js` class on `<html>`.
2. File filename and size echo (`textContent`), and a single-file drop target that uses `DataTransfer`.
3. `data-bz-submit-once`: the first submit sets `aria-busy` and the busy label. Repeat submits are blocked. The guard resets on bfcache `pageshow`.
4. In-page links to a section inside a closed `<details>` open it. On arrival with a matching hash (`#change-mapping`), the disclosure opens and scrolls into view.
5. Bounded polling for `[data-bz-poll]` (section 8).

## 14. Stage B reconciliation (P7C-CL-FINAL)

- **Upload limits (H01):** both upload forms state "Up to {size}, {rows} rows, {columns} columns and {sheets} worksheets per file." The aside lists File size (readable and in bytes), Rows, Columns and Worksheets. Without `upload_limits`, the general guidance is kept.
- **Upload too large (H02):** a standalone page shows a 413 code, the heading "Upload too large", a two-item checklist and one recovery link. The link reads "Choose a smaller file" when it returns to an upload form, and "Return to your workspace" after an early request-length rejection.
- **Preparing an analysis (H05):** "What next" offers **Prepare analysis** only when `analysis_available` and `analysis_start_url` permit it. The next page lists the records and asks for confirmation; nothing runs until then. Otherwise it reads "An analysis can't be prepared for this version here." "Earlier analyses" follows `app_features.analytics`, so it is hidden in commercial mode.
- **Concurrency (H09):** see section 10. The frontend only renders the backend's 409; there is no JavaScript conflict handling.
- [Completion report](P7C_CL_FINAL_COMPLETION_REPORT.md)
