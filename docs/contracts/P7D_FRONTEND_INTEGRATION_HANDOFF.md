# P7D frontend integration handoff

Both branches share develop `27d49d43c19a486a61c7199292759c77a6046c85`. Claude's Stage A records 513 tests on code revision `c69a6909ab69e93f8155a2f80d68652e89751573`. The frontend decision register at `a3c16fbc154ed354797995ff3d3887d9652dcd75` supplies the canonical P7D-D1–D12/G01–G06 block on both branches. Keep that block once. The backend implementation and CI evidence are recorded in the [completion report](../architecture/P7D_BACKEND_COMPLETION_REPORT.md).

| Item | Backend interface and frontend obligation |
|---|---|
| B-01 | GET/HEAD `analytics:detail(workspace_id, run_id)`. For a commercial status page or poll, send `Accept: text/html`. The HTML response always remains on the status route. Queued/running may poll; stop on failed/complete and offer manual navigation. On complete, `next_url` points to the P8A offer. Existing default/wildcard/JSON clients receive state JSON or the terminal redirect. Responses vary on Accept and prohibit storage. |
| B-02 | GET/HEAD `analytics:start(workspace_id, dataset_id, number)` provides `commercial_mode` and `commercial_access` for this exact version. Read `remaining_diagnostics` as null (unconfigured), 0 or a positive count. Each delivered report has an authorized kind and URL. Only confirmed CSRF-protected POST starts a run. P8C owns checkout presentation. |
| B-03 | Read `retry_available` on status, including a stale queued/running run. The confirmed preparation POST rechecks under a lock. Polls cannot start or retry a job. |
| B-04 | Private optimization detail supplies formatted screening and case rows. Opportunity detail supplies formatted amount, net and coverage. Use these labels beside qualifications. |
| B-05 | GET/HEAD `reports:detail(workspace_id, pk)` exposes the sealed document and optional `presentation`. Use its six KPIs, comparison rows, monthly series and opportunity register. Preserve display values, counts, unavailable states and limitations. |
| B-06 | Revision 4 sections have stable `id` and `type`. Render older documents in stored order. Use the stored evidence references as link destinations. |
| B-07 | GET/HEAD/POST `optimization:guided(workspace_id, pk)` starts from the exact authorized completed screen. Save group selections server-side. Review the whole plan, then submit the current signed revision with explicit confirmation. The existing JSON route is supported. |
| B-08 | Percentage fields accept ordinary decimal percentages through two places; use explicit `na` only where the scenario permits it. Omission is invalid for a required field. Submit 90 for 90%, never 9000 in a percentage field. |
| B-09 | Post the canonical `group_id`. Render the directional lane, attributes and nested carrier alternatives. Repeated display labels are not identities. |
| B-10 | Use backend `source_choices` for quote, contract or hypothesis. Each offer requires its provenance. |
| B-11 | Send `page` and `page_size` (10/20/30). Preserve draft version across edits. Reload after a 409. A 400 reports validation failure. Changes on one page preserve selections elsewhere. |
| B-12 | Use `case_navigation.url` from `opportunities:finding` and the server-provided return route. The execution and case are pinned to the finding. The commercial sandbox blocks standalone tools. |
| B-13 | GET/HEAD `reports:download` uses the stored renderer. Explicit HTML on a rendering failure gives a 503 page linking back to the authorized report. JSON receives a safe error code and report URL. |
| B-14 | Revision 4 citations contain label, title and report-local target. Preserve the original F-number and target. Historical citations may lack a title. |
| B-15 | Use the opportunity presentation object for amount basis, financial classification, overlap titles and coverage. Financial categories cannot be summed into a portfolio benefit. |
| B-16 | Interpretation detail receives a restricted view of the job, public fact fields and validated sections. The private alias map, pins, signatures and provider material are absent. |

The [projection contract](P7D_PRESENTATION_PROJECTION_CONTRACT.md), [PDF contract](P7D_PDF_RENDERING_CONTRACT.md), [optimization interface](OPTIMIZATION_INTERFACE_CONTRACT.md) and [opportunity interface](OPPORTUNITY_INTERFACE_CONTRACT.md) define the field-level interfaces. A report referral uses `advisory_url` only when available. It prefills the exact report ID. Explicit consent at intake governs sharing of ID, type and creation date.

Example preparation context for a sandbox customer with an exhausted allowance and one existing delivery:

```json
{"commercial_mode": true, "commercial_access": {"remaining_diagnostics": 0, "reports": [{"kind": "diagnostic", "url": "/workspace/1/reports/runs/2/"}]}}
```

## Stage B acceptance

Verify real-route pending, stale, failed and terminal states with and without JavaScript; private and foreign report access; genuine sandbox entitlement and denial; signed scenario review across page changes; exact finding/case return; no leaking provider metadata. Exercise narrow and wide viewports, long labels, empty evidence, coverage, signed chart axes and citations. Follow the advisory link without granting consent, then exercise explicit opt-in. Compare HTML and downloaded PDF with the same sealed JSON. Check an older paid delivery and a controlled PDF failure. Keep the approved public sample hashes unchanged. Return the exact frontend revision, browser and visual evidence to Codex before combined integration.

## Published source identity

Backend implementation source is `7257a079e5c8fd346b504c64e63cb4c268fdf6fe` on backend/p7d-report-integration. The following documentation successor records this identity and candidate provenance. Its source files are identical to the tested implementation. Use the final published branch HEAD supplied in the Stage A handoff for reconciliation. Hosted Foundation CI for that exact HEAD is linked in the delivery message; it must pass before the handoff is declared complete. The [branch CI history](https://github.com/opencourse2020/bizanalytic-v2/actions?query=branch%3Abackend%2Fp7d-report-integration) retains the results.
