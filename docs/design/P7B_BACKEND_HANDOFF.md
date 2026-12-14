# P7B backend handoff · Claude Code to Codex and owner

Date: 2026-12-13. Branch `frontend/p7b-accounts-dashboard`. Status: **owner-approved under P7B-CL-CHECKPOINT (P7B-D3 to P7B-D7); Codex implements.** None of these items is implemented in the frontend branch. P7B changed no Python view, form, model, setting, URL, migration or dependency.

The P7B templates already handle every item below in both cases. With the context absent, they render an honest neutral or "Not available" state. With it present, they render the full state. Each item can therefore land independently, with no frontend change.

## H0 · Blocking defect: browser form POSTs fail CSRF on account, workspace and ingestion pages (pre-existing, P4/P5A)

| | |
|---|---|
| Source | `apps/accounts/views.py` `private_page` sets `Referrer-Policy: no-referrer`. It wraps the `/account/` routes, `apps/workspaces/views.py` `home`, and every view in `apps/ingestion/views.py`. Public pages keep Django's default `same-origin`. |
| Effect | Chromium sends `Origin: null` on a same-origin form POST from a no-referrer document. Django's `CsrfViewMiddleware` then rejects it with 403 ("CSRF verification failed"). A browser user cannot sign in, register, verify, reset a password, save settings, change a password, close the account, or sign out (the session stays active). The same applies to every P5A form posted from an ingestion page: upload, worksheet, mapping, finalize, retry and reprocess. This blocks the authenticated product in browsers. It is not a P7B template issue. |
| Evidence | Reproduced in the in-app Chromium on the actual routes with `config.settings.local`. The logging probe recorded `POST /account/password/reset/ Origin= null` followed by `django.security.csrf 403`. Sign-in from `/account/login/` and sign-out from `/workspace/` (header read as `no-referrer` on `/workspace/`, `/workspace/<id>/datasets/` and `/datasets/upload/`) both returned 403. A scripted client returns 200 with no `Origin`, 403 with `Origin: null`, and 200 with the real origin. Ingestion POSTs are inferred from the same decorator and were not submitted in the browser. The automated suites pass because the Django test client sends no `Origin` header. It was first reproduced with P7B's own `<meta name="referrer">`. That meta tag was then removed, and the 403 persists with the header alone. |
| Templates | P7B does not set a referrer policy. A meta tag would override the backend header and silently weaken a P4 control. |
| Proposal | Owner and Codex decision: change `private_page` to `Referrer-Policy: same-origin`. That still sends no referrer, and no token-bearing URL, to any other origin, and it gives same-origin POSTs a real `Origin`. Alternatively, `strict-origin` would also work. Add a regression test that posts with `HTTP_ORIGIN="null"` (fails today) and with the real origin. |
| Review workaround | `docs/design/tools/p7b_preview/serve.py` can rewrite the header to `same-origin` when `P7B_HARNESS_REFERRER=same-origin` is set. It is off by default. Browser POST results in the completion report are labelled where it was used. |

## H1 · `app_features` (navigation capability context)

| Field | Type | Source | Authorization | Empty / error |
|---|---|---|---|---|
| `app_features.reports` | bool | true where `reports:*` routes serve (today `ENVIRONMENT in {"local","test"}`), and later the access policy | Same gate the reports views use | Absent or false: the Reports link and Recent reports block are hidden |
| `app_features.opportunities` | bool | Same, for `opportunities:*` | Same gate the opportunities views use | Absent or false: the link and side card are hidden |
| `app_features.analytics` | bool | Same, for `analytics:start` | Same | Used only to derive `dashboard.current.analysis_available` |

Template: `templates/components/app/nav_links.html`, `p4_workspaces/home.html`, `components/app/dashboard/side.html`. Suggested source: a context processor in `apps/core`. Synthetic example: `{"reports": true, "opportunities": true, "analytics": true}`. No commercial or purchase link waits on this item. Those wait for P8A.

## H2 · `dashboard` and `dashboard.current` (workspace home)

Supplied by `workspaces:home` and `workspaces:detail` after the existing workspace authorization, for that workspace only.

| Field | Type | Source | Empty / error behaviour |
|---|---|---|---|
| `dashboard` | dict | New, built in the workspace view or a service | Absent: neutral page (upload and "View your datasets"), which is what renders today |
| `dashboard.datasets_total` | int | `Dataset.objects.filter(workspace=…)` count | `0` gives State A "Upload your first freight dataset" |
| `dashboard.recent_datasets` | list[Dataset], ≤5, newest first | Same queryset | Empty: the block is omitted |
| `dashboard.current.version` | `DatasetVersion` with `select_related("dataset")` | The most recently updated version in this workspace, or a product rule Codex chooses | Absent with datasets present: neutral page |
| `.current.blocked` | bool | P5A validation result (blocking issues) | False |
| `.current.has_exclusions` | bool | P5A validation result | False |
| `.current.retry_available` | bool | Whether the P5A `retry` transition is allowed now | False: no retry wording |
| `.current.failure` | str, safe | P5A failure message, non-sensitive | Empty: generic failure copy |
| `.current.counts` | `{raw, accepted, excluded}` str labels | `apps.reports.numbers.amount(n, "count")` | Missing key: "Not available". An int `0` is shown as 0. |
| `.current.period_label` | str | Confirmed period, backend-formatted ("2026-07-01 to 2026-09-30") | "Not available" |
| `.current.capabilities` | list[{label, status, note}] | P5A capability assessment; status is `supported`, `structural_only` or `unsupported` | List omitted |
| `.current.analysis_available` | bool | `app_features.analytics` and the version may be analysed | False: "Analysis isn't available in this workspace yet." |

Template: `p4_workspaces/home.html` and `components/app/dashboard/{next_action,readiness,getting_started}.html`. Synthetic example: `tests/p7b_states.py` (`STATES["review-exclusions"]`, `STATES["ready"]`). No template recalculates, parses a label, sums values or treats unavailable as zero.

## H3 · Reports and notices on the dashboard

| Field | Type | Source | Authorization | Empty / error |
|---|---|---|---|---|
| `dashboard.reports` | list[Report], ≤5 | `reports.services.history` for this workspace | `app_features.reports` | Empty: "No saved reports yet" |
| `dashboard.reports_unavailable` | bool | Set when the history lookup fails | — | Message: "Report history is temporarily unavailable…" |
| `dashboard.notice` | {level: info, warning or danger; title; detail} | Operational, non-sensitive | — | Absent: nothing rendered |

The report list shows `document.title`, `document.subtitle`, kind, dataset version and created date. It infers no entitlement, price or PDF availability. Commercial state waits for P8A.

## H4 · Settings success message

`SettingsView` and `PasswordChangeView` redirect with no `messages` entry. Proposal: `messages.success(request, "Profile saved.")` on profile save. The shell already renders messages with `role="status"`. Browser verification found the save works, but it gives no confirmation beyond the updated name in the account menu.

## H5 · Smaller proposals

- Pass `workspace` to account views when the user has an accessible workspace. The Datasets link then appears in the shell on settings pages. Today it is omitted there, never broken.
- Show each dataset's latest version state in the dataset history list. Today the list has names and dates only, as the P5A context supplies.
- Add a styled HTML 429 page. Throttled identity routes return plain text.

## P7B-CL-CHECKPOINT · consumed context and approved extensions

The owner approved H0 to H5 (P7B-D3 to P7B-D7). This section states the exact context that the published P7B templates read today, then the additive extensions. Templates never query, recalculate, parse labels or infer entitlements, so every value below comes from an authorized backend view for the current workspace only.

### Context the templates read today

| Template | Variables and attributes |
|---|---|
| `layouts/app.html`, `components/app/nav_links.html` | `request.resolver_match.namespace` / `.url_name`, `user` (`email`, `first_name`, `last_name`), `workspace` (`pk`, `name`, optional), `app_features.reports`, `app_features.opportunities`, `messages` |
| `p4_workspaces/home.html` | `workspace`, `user.first_name`, `dashboard` (optional): `datasets_total`, `recent_datasets`, `current`, `reports`, `reports_unavailable`, `notice.{level,title,detail}` |
| `components/app/dashboard/next_action.html` | `current.version` (`state`, `get_state_display`, `number`, `dataset_id`, `dataset.name`), `current.blocked`, `current.has_exclusions`, `current.retry_available`, `current.failure`, `current.counts.{raw,accepted,excluded}`, `current.analysis_available` |
| `components/app/dashboard/readiness.html` | `current.version` (`number`, `ready_at`, `dataset.name`, `dataset_id`), `current.period_label`, `current.counts.{accepted,excluded}`, `current.capabilities[].{label,status,note}` |
| `p5a_ingestion/history.html`, `components/app/dataset_history.html` | `workspace`, `datasets` (Page of Dataset: `pk`, `name`, `created_at`); current P5A view, unchanged |
| `p5a_ingestion/dataset.html`, `components/app/version_history.html` | `workspace`, `dataset`, `versions` (`number`, `state`, `get_state_display`, `created_at`, `ready_at`); current P5A view, unchanged |
| `p6b/history.html`, `components/app/report_history.html` | `workspace`, `reports` (Page of Report: `pk`, `kind`, `get_kind_display`, `created_at`, `document.{title,subtitle,scope,dataset_version}`), `analyses`; current P6B view, unchanged |
| `p4_accounts/*`, `accounts/*` | P4 contract only: `form`, `heading`, `next`, `validlink`, `invalid`, `detail`, `user` |

### Approved extensions (additive; nothing above is removed or renamed)

| Need | Field Codex supplies | Type and source | Empty / error | Consumed by the published templates? |
|---|---|---|---|---|
| A version requiring attention (P7B-D5) | `dashboard.attention` | Same shape as `current` (H2), for the most relevant non-ready version in this workspace | Absent: no attention card | **No.** P7B-CL-FINAL adjustment: `home.html` renders `next_action` with `dashboard.attention`, and `readiness` with `dashboard.ready`. Neither component changes; only the include arguments do. |
| A separate ready version (P7B-D5) | `dashboard.ready` | Same shape as `current`, for the most recent `ready` version | Absent: no readiness card | **No.** Same adjustment. Until then, `dashboard.current` (either one) still renders correctly. Codex may supply `current` as `attention or ready` during transition. |
| Most recent authorized report (P7B-D6) | `dashboard.reports` (≤5, newest first) | `reports.services.history`, gated by `app_features.reports` | Empty: "No saved reports yet"; failure: `reports_unavailable` | **Yes.** The first item is the most recent. No separate `latest_report` field is needed. If Codex prefers one, it is an additive field that P7B-CL-FINAL would render. |
| Dataset history status (H5, P7B-D7) | Per dataset in `datasets`: `latest_version` (DatasetVersion with `state`, `get_state_display`, `number`), annotated or prefetched by the view | P5A history view | Absent: the row shows name and date, as today | **No.** P7B-CL-FINAL adjustment: `dataset_history.html` adds `{% include "components/app/version_state.html" with version=dataset.latest_version %}` when present. The template must not follow `dataset.versions` itself. |
| Capability-based navigation (H1, P7B-D4) | `app_features.{reports,opportunities,analytics}` | Context processor; same gates as the views | Absent or false: links hidden | **Yes**, for `reports` and `opportunities`. `analytics` feeds `current.analysis_available` on the backend side. |
| Settings success messages (H4, P7B-D7) | `django.contrib.messages` entries, level `success` | `SettingsView` and `PasswordChangeView` | None: no banner | **Yes.** `components/app/messages.html` renders `role="status"`. |
| Workspace in account views (H5) | `workspace` | Accessible workspace for the user | Absent: Datasets link omitted | **Yes.** |

### Browser regression required (P7B-D11)

The H0 fix must ship with tests that send a real `Origin` and an `Origin: null`, for example `client.post(url, data, HTTP_ORIGIN="http://testserver")`, on sign-in, sign-out, a settings POST and a P5A upload. After the fix lands, Claude re-runs the browser POST flows on the actual routes with `P7B_HARNESS_REFERRER` unset. Until that pass, no P7B result is evidence that browser form submissions work without the override.
