# Ingestion interface · owner-approved P5A baseline

The owner approved this contract under P5A-C-FINAL (D-033). Current file and processing limits are provisionally accepted until P9/P10 capacity testing.

This is additive to [frontend/backend contract v1](FRONTEND_BACKEND_CONTRACT.md) and the [accounts/workspace contract](ACCOUNTS_WORKSPACE_CONTRACT.md). Temporary templates live in `apps/ingestion/templates/p5a_ingestion/`. P7C owns final design and interaction.

All names have the `ingestion:` namespace. Paths below follow `/workspace/<workspace_id>/datasets/`. `<d>` is the dataset ID and `<n>` the version number within that dataset.

| Route | Relative path | Method and inputs |
|---|---|---|
| `history` | empty | GET/HEAD, optional `?page=` |
| `upload` | `upload/` | GET form, POST multipart `name`, `source` |
| `dataset` | `<d>/` | GET/HEAD, optional `?page=` |
| `replace` | `<d>/upload/` | GET form, POST multipart `source`. Appends a version. |
| `version` | `<d>/versions/<n>/` | GET/HEAD. Status, preview, validation, coverage and actions. Refresh or poll this view while pending. |
| `worksheet` | version path + `worksheet/` | POST `worksheet`, validated against visible sheets |
| `mapping` | version path + `mapping/` | POST confirmed columns and semantic options below |
| `source` | version path + `source/` | GET/HEAD, private original attachment. No client path input. |
| `finalize` | version path + `finalize/` | POST `review_token` and, if rows were excluded, `accept_exclusions` |
| `retry` | version path + `retry/` | POST, failed or at least two-minute-old pending version with a confirmed mapping |
| `reprocess` | version path + `reprocess/` | POST from ready. Creates a new draft from its original file and copies mapping choices for reconfirmation. |

Mutations use CSRF and redirect to the relevant version on success. Guests redirect to login. Wrong workspace, invalid ownership, unverified account, suspension and missing objects receive a generic 404. Invalid forms or source structure return 400, stale or invalid transitions return 409, oversized uploads return 413, and unsafe methods return 405. Display bound errors and no sensitive diagnostic details.

## Mapping inputs and view context

Use `column_<canonical input field>` with a zero-based column index or blank for optional fields. Each source column can map to one destination. Confirm `source_label`, `period_start`, `period_end`, `shipper_confirmed`, `currency`, `charge_basis`, `excluded_components`, `components_disjoint`, `date_order`, `decimal_style`, `mode_default`, `distance_default`, `weight_default`, `volume_default`, `distance_basis`, `delivery_clock`, `contract_basis_default` and `contract_charge_basis` as applicable. Select choices supplied by the Django form. Submit its hidden `revision` to protect against stale worksheet or mapping revisions. Each accepted mapping advances the revision under the version row lock. A conflicting submission returns the current version with HTTP 409 and requires reconfirmation. The review token ties exclusion acceptance to the current validation result.

Page context includes authorized `workspace`, `dataset`, `version`, paginated `datasets` or `versions`, and bound forms named `form`, `mapping_form`, `worksheet_form` and `finalize_form` where relevant. Use `action_error` for a rejected transition and `failure` for a safe processing message. `inspection` includes headers, visible and selected worksheet names, format, delimiter, encoding, candidate suggestions, bounded samples and source row numbers, formula count, exact nonblank row count when selected, and workspace-local matching fingerprint indicator.

`validation` contains `blocked`, `issues`, `exclusions`, `field_presence` and, after finalization, `exclusions_confirmed`. An issue groups `rule_id`, severity, field, count, up to five sample rows, message, correction, blocking flag and affected or disabled capability identifiers. Every member of a duplicate shipment ID group is excluded from the draft. Finalization with exclusions requires explicit customer acceptance. Excluded counts count rows once. Issue counts can overlap. Display raw, accepted and excluded counts and use the per-capability coverage from `capabilities`.

## States

`select_sheet` awaits selection when multiple visible sheets exist. `mapping` accepts confirmation. `pending` covers queued and in-progress work. `review` shows results and permits remapping or finalization when clear. `failed` allows safe retry or remapping. `ready` is immutable through these routes. Ready versions stay available while new drafts are validated. Use the [canonical schema](CANONICAL_SHIPMENT_SCHEMA.md) to explain limitations and corrections.

## P7B presentation adapter

Dataset history supplies latest_version and has_ready_version for each displayed authorized dataset. The latest status belongs to that version; an older ready version may still be available. Shared private forms use same-origin referrer policy and retain Django CSRF enforcement. The workspace dashboard consumes the same retry and analysis eligibility checks as the transition and start views. [Workspace dashboard contract](WORKSPACE_DASHBOARD_CONTRACT.md)

## P7C presentation and transition contract

New and replacement upload forms expose configured byte, row, column and worksheet limits. An oversized upload receives a standalone HTML 413 with a server-generated recovery URL. Version responses expose retry eligibility and an optional authorized, version-specific analysis preparation link. Dataset detail provides cross-page latest and ready version numbers and actionable state. The field types, scope, fail-closed fallbacks and test obligations are in the [P7C frontend handoff](P7C_FINAL_FRONTEND_HANDOFF.md).

The P7C frontend consumes these fields on the integrated customer routes. Pending pages poll the version GET up to 12 times at five-second intervals. Manual refresh remains available after that window and can reveal retry eligibility when the 120-second stale threshold is reached. H04 choice labels and H07 capability names are P9 work. [Frontend acceptance](../design/P7C_CL_FINAL_COMPLETION_REPORT.md) · [Integration evidence](../architecture/P7C_CLOSEOUT_REPORT.md)
