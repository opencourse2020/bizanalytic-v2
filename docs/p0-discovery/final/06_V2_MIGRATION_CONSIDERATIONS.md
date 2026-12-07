# V2 migration considerations

P11 will decide what moves when V2 replaces V1. The following are candidate business records and continuity concerns. Production inventories, counts, completeness, permissions, retention terms and provider configuration are unknown.

| Candidate | Continuity to assess in P11 |
|---|---|
| Customer accounts | Match verified identities and consent, resolve duplicates and preserve isolation. Compare secure invitation/reset with compatible account migration. |
| Active subscriptions | Reconcile provider references, status, renewal, prepaid usage and open credits. Decide continuity by offer and prevent duplicate billing. |
| Payments and receipts | Preserve required transaction and refund evidence, currency, reconciliation and lawful retention. Compare selective import with restricted archive. |
| Historical reports | Retain authorized access or offer export. Preserve provenance, permissions, period and methodology limitations for any preserved artifact. |
| Customer datasets | Prefer customer-approved reimport under the V2 contract where practical. Evaluate retention and lawful transfer of source files and private backups. |
| Consulting leads | Preserve authorized consent, service, staff owner, follow-up commitments and status. Screen stale or expired records. |
| Newsletter and consent | Migrate only demonstrable permission by purpose. Preserve opt-out and suppression without re-enrolling people. |
| Blog content | Select current, licensed copy and media. Review attribution, claims and links. |
| Existing public URLs | Inventory live public paths and canonical destinations in P11. Map redirects and test access, SEO continuity and error responses. Keep private routes outside redirects and indexing. |

Before cutover, obtain authorization and owner decisions on import, archive, export or retirement by record class. Rehearse representative cases, reconcile counts and balances, check object ownership, verify backup restore and plan rollback for new payments, events and records after cutover. Production validation belongs to the authorized deployment and migration phases. [WP1 features](../01_V1_FEATURE_INVENTORY.md) · [WP1 workflows](../03_V1_WORKFLOWS.md) · [WP2 report evidence](../12_V1_REPORT_METHODOLOGY.md)
