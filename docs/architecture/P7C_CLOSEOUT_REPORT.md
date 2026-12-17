# P7C closeout report

P7C is closed under owner decisions D1–D5 and safeguards G01–G05. GitHub merged the verified ingestion implementation into develop using a merge commit. Foundation then passed on the integrated technical revision.

| Evidence | Revision or result |
|---|---|
| P8A-inclusive develop parent | `ad4b4ebd134655e64ecc4aa9999956b1cb9c75fe` |
| Backend implementation | `62e9b4c0efab38ac3488f6fbfc8b9bc03322d634` |
| Frontend reconciliation | `65535b35cf8c5fc381e16d843dfeec5790023632` |
| Verified pre-merge integration head | `64f340b091758240c5ee7ab3b84a57c14d769907`, 486 PostgreSQL tests and worker smoke passed. [Integration CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49974500413) |
| Controlled integration | [PR #11](https://github.com/opencourse2020/bizanalytic-v2/pull/11), from `integration/p7c-ingestion` into `develop` |
| Tested PR merge candidate | `ea6372ba20cdb8a7049626530a9192681bfb5980`, 486 PostgreSQL tests and worker smoke passed. [PR CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49975358901) |
| Merged technical develop | `bdf4927e25bb7701999efee86a23f4da61e7628f`, verified on origin with the develop and integration parents above |
| Merged develop Foundation | 486 PostgreSQL tests plus dependency, Ruff, Django, migration and Redis/Celery checks passed. [Technical develop CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49975837702) |

## Local acceptance

The exact integration head passed all 486 PostgreSQL tests, all 44 focused P7C cases, compilation of 135 templates and actual Redis/Celery processing. H10 passed both shared tests, including the commercial-sandbox steps. Browser verification also covered an actual JavaScript-disabled upload-to-ready journey, both 413 paths, keyboard selection and submission, manual refresh, retry, duplicate-submit handling, bounded polling, the two-tab stale mapping and finalization conflicts, and version-specific preparation. The server rejected a native upload with an expired CSRF cookie. [Verification commands, results and artifacts](P7C_FINAL_INTEGRATION_REPORT.md) · [Claude's frontend evidence](../design/P7C_CL_FINAL_COMPLETION_REPORT.md)

## Dispositions and handoff

- H01/H02 expose configured limits and safe HTML recovery on both 413 paths. H03 uses authoritative retry eligibility. H08 uses dataset-wide version history across pagination.
- H05 requires server authorization and a separate customer confirmation for the exact version. P7D owns presentation of the preparation form. P8C owns customer-facing presentation of the commercial offer. Checkout, delivery and diagnostic allowance remain governed by P8A.
- H09 is the single authorized ingestion integrity exception. The winning transaction rotates the mapping revision and enqueues one job. Stale form submissions and superseded workers preserve the winner. H06 retains explicit reconfirmation.
- H04 choice labels and H07 capability names remain deferred to P9. The 60-second polling window is shorter than the 120-second retry threshold. Manual refresh remains available throughout. P9/P10 retain production proxy and capacity checks, accessibility audits and screen-reader testing.
- The Core Intelligence and Commercial Report feature freezes remain in effect. The canonical public sample passed both hash checks. Pricing, entitlements and the free allowance retain the accepted P8A rules. Production commerce and external AI remain disabled. PR #7 and main retain their historical revisions.
- P7D and P8B may use the integrated technical SHA as the handoff baseline when separately authorized. P7D should consume the [ingestion handoff](../contracts/P7C_FINAL_FRONTEND_HANDOFF.md) and [P8A frontend contract](../contracts/P8A_FRONTEND_HANDOFF.md). P8B should retain the workspace authorization and commercial boundaries in those contracts and the [workspace contract](../contracts/ACCOUNTS_WORKSPACE_CONTRACT.md).

The subsequent closeout PR carries governance and verification documentation. Its resulting develop SHA and exact Foundation run are recorded in the delivery to the owner.
