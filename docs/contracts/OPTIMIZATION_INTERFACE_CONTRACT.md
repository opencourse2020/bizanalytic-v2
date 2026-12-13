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
