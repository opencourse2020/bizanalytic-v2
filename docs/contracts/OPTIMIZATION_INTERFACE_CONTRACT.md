# Optimization interface · v1 for P7D coordination

Owner-approved under P5C-C-FINAL (D-042 and D-043). P7D must provide a guided scenario configuration wizard. JSON entry is temporary. Temporary Django templates live under apps/optimization/templates/p5c. The existing private analytics decorator restricts local and test access to an authenticated, active, verified nonstaff owner of an active workspace. Production remains disabled pending approved reporting and entitlements.

All routes use the optimization namespace under `/workspace/<workspace_id>/optimization/`. Each view supplies workspace.

| Name | Relative path | Method and context |
|---|---|---|
| history | empty | GET/HEAD. Paginated jobs and analyses. Query page and analyses, 20 per page. |
| readiness | analysis/<analysis>/readiness/ | CSRF POST. Start or reopen a full historical screen and redirect to detail. |
| create | analysis/<analysis>/scenario/ | GET or POST. Context analysis, form, review. Submit configuration JSON with action=review. Review the bound values and post action=submit, signed revision and confirm. Changed input requires review again. |
| detail | runs/<pk>/ | GET/HEAD. Context job, evidence, input_json and groups paginated by page. Shows screening keys, status, safe explanations and completed allocations. |

See [scenario-1](OPTIMIZATION_SCENARIO_CONTRACT.md) for a valid payload and [optimization-1](OPTIMIZATION_EVIDENCE_CONTRACT.md) for rendering rules. Render untrusted values escaped. Show readiness, historical coverage, binding assumptions, baseline violations, proof status and modeled differences together. Keep a feasible incumbent distinct from an optimum.

Anonymous visitors redirect to login. Scope violations, incompatible sources and disabled environments return 404 after authentication. Invalid forms return 400, failed CSRF 403 and unsupported methods 405. Pages use no-store. Refresh detail while queued or running. Resubmit identical requests to reopen completed evidence or retry a failed or five-minute-stale attempt. Changed configurations produce new versions.

The worker receives only workspace, execution, actor and attempt IDs after commit. PostgreSQL locks protect claim and publication. Both steps reload authorization, analytical context and request identity. Late deliveries cannot publish over a newer attempt. A hard interruption may require stale resubmission. Verify recovery in P9/P10. Production polling, final layouts and paid access require later coordination.

## P7D guided scenario adapter

GET/HEAD/CSRF-protected POST `optimization:guided(workspace_id, pk)` resolves the exact completed screening execution with an empty input scenario. It checks the current workspace owner, analytical source and screening pins. Commercial sandbox middleware blocks this route.

The mutable ScenarioDraft is one-to-one with that screening. It stores cohorts, reviewed scenario-1 and a monotonically increasing revision. POST locks the screening row, rejects a stale `version` with 409 and validates a page-local canonical `group_id` before save/remove. It preserves all off-page groups. Review validates the full draft through the existing `inputs.cases` validator. The final submit requires the current signed `revision` and `confirm=on`, then calls the existing authoritative submission service.

Actions are `save_group`, `remove_group`, `review` and `submit`. Cohort fields are demand, target, qualification, service and terms. The offers formset supplies carrier, eligible (yes/no), cost, source, reference, effective, expiry, capacity, minimum, share, quality and baseline. Plan fields are start, end, assumptions and provenance. Totals supply carrier and capacity. Variations supply cohort, carrier, field, value and assumption. Each formset uses Django's TOTAL_FORMS and INITIAL_FORMS fields with its offers/totals/variations prefix.

Percentages accept 0–100 with at most two decimal places and convert exactly to integer basis points using Decimal. Explicit na is checked by the scenario validator. Missing values, non-finite values and excess precision are rejected. The JSON interface continues to accept integer basis points under the same authoritative scenario validation. Source choices remain quote, contract and hypothesis.

GET pagination accepts page and page_size (10/20/30, default 10). Groups sort by decreasing observed gross, then rows, then canonical key. Labels preserve direction and dimensions. The response includes page, groups, selected, selected_rows, version, revision, reviewed, source_choices and bound-row input definitions. Each group includes group_id, lane_label, attributes, eligible_count, carrier_count and nested carriers with formatted gross/mean values. Counts describe the whole screen. No pagination limit changes the selected population or global constraints.

The local fallback form supports ordinary HTML submissions. Claude owns the reconciled guided presentation. Detail also provides group_rows, case_rows, historical_gross_display and an authorized guided_url. The [frontend handoff](P7D_FRONTEND_INTEGRATION_HANDOFF.md) describes Stage B tests.
