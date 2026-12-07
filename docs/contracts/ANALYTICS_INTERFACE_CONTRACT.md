# Analytics interface · owner-approved v1 under P5B-C-FINAL (D-037)

Temporary app-local Django templates under `apps/analytics/templates/p5b/` support backend verification. All routes below use the `analytics:` namespace under `/workspace/<workspace_id>/analytics/`. These views allow local and test settings only. Deployed customer access awaits P7D integration and P8 entitlement checks.

| Name | Relative URL | Methods and context |
|---|---|---|
| history | empty | GET/HEAD. Authorized workspace, runs and versions (25 per page, page and versions query parameters). Only ready versions are offered. |
| start | datasets/<dataset_id>/<number>/ | GET/HEAD confirmation or POST with CSRF and required confirm checkbox. Workspace, version, form. Redirect to detail on success. |
| detail | runs/<run_id>/ | GET/HEAD. Workspace, run, metrics keyed by scalar ID and limitations. Refresh for status. Empty metrics until completed. |

Anonymous requests redirect to login. Only verified active nonstaff owners with an active workspace can proceed. Missing, out-of-scope, nonready and disabled-environment requests receive generic 404 after authentication. Invalid form returns 400, CSRF failure 403 and unsupported method 405. Responses use no-store. Never use request-supplied ownership, actor, thresholds, evidence or status.

## Processing

Starting the same immutable request reopens complete evidence, or returns the current queued/running attempt. Failed requests and attempts stalled for at least five minutes can be resubmitted through start. Each retry replaces the attempt UUID. Check whether a job failed to publish (queue_unavailable), authority or input changed (authorization_changed) or computation failed (processing_failed). Do not expose exception text. New versions or method changes create a distinct request.

A worker receives workspace, run, actor and attempt identifiers after commit. It locks the queued row, checks identity, READY version and signature, marks running, then reads scoped shipments. It locks again, verifies the same running attempt and rechecks authority before publishing. A stale delivery cannot finalize. Transactional completion stores evidence and finish time together. PostgreSQL rejects edits to completed rows and pinned request fields. No customer delete route exists.

## P7D handoff

Explicitly label shipment-based HHI. Never interpret completion rate as carrier failure rate. Address commercially prioritized top-N projections before final report release. Use the [evidence contract](ANALYTICAL_EVIDENCE_CONTRACT.md). Surface partial coverage, exclusions, unavailable reasons, negative adjustments and time scope before quoting costs. Escape labels. Use the same definitions across future report tiers. The temporary page projects network results only. Grouped detail, findings and comparisons remain internal. P7D must coordinate layout, polling and accessibility with Claude Code. Keep production access disabled until the approved report and entitlement path is in place.
