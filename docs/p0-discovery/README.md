# P0 discovery

WP1 is at the owner-review checkpoint. WP2 awaits approval. The inspection was pinned to V1 `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`.

- [Assessment baseline](00_ASSESSMENT_BASELINE.md)
- [Feature inventory](01_V1_FEATURE_INVENTORY.md) and [catalog](catalogs/feature_inventory.csv)
- [Business rules](02_V1_BUSINESS_RULES.md) and [catalog](catalogs/business_rules.csv)
- [Workflows](03_V1_WORKFLOWS.md)
- [Data contract assessment](04_V1_DATA_CONTRACT_ASSESSMENT.md), [dictionary](catalogs/data_dictionary.csv) and [draft V2 contract](proposals/PROPOSED_V2_DATA_CONTRACT.md)

Review priorities are report-detail authorization, quota resets and debits before validation, variant input schemas and the distinction between shipment completion and timeliness. Production exposure, current offers, report retention, provider behavior and deployment settings remain evidence gaps. Work packages 2–5 remain pending. After owner approval, begin WP2 at the pinned revision and use these catalogs to trace analytical, optimization, AI and report entry points.

## Verification

Static inspection used `git ls-tree -r --name-only HEAD`, `git show HEAD:<path>`, `git grep -n -E <pattern> HEAD -- <paths>`, `git remote get-url origin`, `git rev-parse HEAD` and `git --no-optional-locks status --short --branch`. These commands completed locally for the inspected evidence. WP1 does not require starting the application. No application or integration tests ran.

Checkpoint checks passed for CSV record counts and key uniqueness using PowerShell Import-Csv and Group-Object (26 features, 11 rules and 29 fields), and for relative Markdown links using Test-Path across seven discovery documents. A second V1 revision and status check matched the clean starting checkout.
