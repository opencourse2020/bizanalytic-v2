# Workspace dashboard and navigation contract

Applies to `workspaces:home` and `workspaces:detail`. The P4 view selects the active workspace through `require_workspace`. Both routes retain the existing `workspace` object. All datasets, versions and reports in the projection belong to that workspace. The GET reads existing evidence and never starts a job.

## Navigation and authority

`app_features` contains Boolean `analytics`, `reports` and `opportunities`. The implementations exist on this revision. The private-tool views and the context use the same local/test environment policy. The reports flag also uses P6B's diagnostic access policy. Customer eligibility comes from `owned_workspaces`, which requires an authenticated, verified, active, non-staff, non-superuser owner without a closure request and an active workspace. Account settings remain accessible to an otherwise eligible customer whose workspace is suspended or absent.

The flags describe navigation to a feature. Each destination checks workspace and object authority again. The analytics flag carries no individual version eligibility. The reports flag carries no advanced-report, PDF, purchase or regeneration grant. On this develop baseline, staging and production have all three features disabled. When P8A integrates, reconcile its closed evidence/history endpoints with this navigation policy before enabling commercial mode.

## Dashboard context

| Field | Type and source |
|---|---|
| datasets_total | Integer count of datasets owned by the workspace, including an empty dataset shell. |
| recent_datasets | Up to five Dataset objects ordered by created_at then primary key descending. latest_version is the highest valid version number for that dataset, or null. has_ready_version independently indicates whether a ready version exists. |
| attention | Version card or null. Most recently created actionable unfinished version; primary key breaks ties. Worksheet, mapping, review and failed states qualify. A pending job qualifies only after the existing retry delay and with a saved mapping. |
| ready | Version card or null. Most recent ready_at, then highest primary key. Selected independently of attention and reports. |
| pending | Version card or null. Most recent waiting validation if there is no actionable unfinished version. Render a waiting status. |
| current | Compatibility card. First available of attention, ready, pending. Empty or versionless workspaces have null current. |
| reports | Up to five authorized summary objects ordered by creation time then primary key descending. Gated by app_features.reports and reports.services.history. |
| latest_report | First summary in reports, or null. It carries its own dataset and version identity. |
| reports_unavailable | True only on a report-history database operational failure. Disabled features and a successful empty history produce false. |
| notice | Null, or an object with level, title and detail. The backend supplies a fixed warning on a report-history outage. |

### Version card

| Field | Value |
|---|---|
| version | DatasetVersion with its Dataset, number, state and readiness timestamp. Dataset and source identity are checked in the scoped query. |
| blocked, has_exclusions | Stored blocking result for review, and presence of excluded rows in validated review/ready evidence. A blocked review requires correction. A nonblocking review with exclusions requires explicit acceptance. Clean review permits finalization. |
| retry_available, failure | Existing P5A retry predicate and safe fixed error text from its error catalog. A version with no legal retry can still be inspected. |
| counts | Dictionary of raw, accepted and excluded display strings using numerical standard revision 3. Empty before validated review/ready evidence. Actual zero renders as `0`. |
| period_label | Confirmed ISO date range separated by “to”, or null. |
| capabilities | Array of label, status and note. Stored P5A statuses are supported, structural_only and unsupported. Fixed assessment reasons and coverage limitations are retained. Empty before assessment. |
| analysis_available | Boolean combining feature access with the exact eligibility predicate used by P5B snapshot creation. A ready version can still be ineligible. |

### Reports and failure handling

Each summary exposes pk, kind, get_kind_display (label), created_at, dataset_id and version_id. The template-compatible document object contains title, subtitle, scope and dataset_version (the version number). Text comes from the sealed report. Version identity comes from the linked analytical run. No report body, pins or analytical evidence payload is hydrated. Detail and download routes remain authoritative.

Use reports_unavailable to distinguish an operational failure from a successful empty list. The service catches OperationalError only within the report lookup. It logs via the existing safe formatter. Authorization and unexpected programming errors propagate normally.

### Frontend integration

Render next_action from attention when present, and independently render readiness from ready. If only pending exists, show processing without asking the customer to submit again. If current is null and datasets_total is zero, offer the initial upload. If datasets exist without a version, use the neutral dataset list. A ready card links to analysis only when analysis_available is true. Show a report using its own pk, created_at, dataset_id and version_id even when another upload needs attention. The separate ingestion history retains its existing pagination of 25 and hides versionless shells. Read dataset.latest_version and dataset.has_ready_version without issuing per-row queries.

The baseline authenticated GET measured 11 SQL statements empty, 12 with one dataset and report, 12 with seven datasets and reports, and 12 after adding an eighth unfinished dataset. This includes middleware and template rendering. Each version selector reads at most one row, both lists are capped at five, and latest versions are prefetched per displayed dataset. Counts use database aggregates. No source bytes, shipment collection or complete report document is loaded. Integrated frontend rendering should preserve these bounds.
