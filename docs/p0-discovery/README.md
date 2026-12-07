# P0 discovery

**P0 is complete and owner-approved.** The owner replaced the planned WP3–WP5 sequence with a greenfield product handoff. P1 awaits separate authorization. The completed WP1 and WP2 evidence is pinned to read-only V1 `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`.

## Final package

- [Completion report](final/P0_COMPLETION_REPORT.md)
- [Functional knowledge](final/01_V2_FUNCTIONAL_KNOWLEDGE_BASE.md), [analytical capabilities](final/02_V2_ANALYTICAL_CAPABILITIES.md), [commercial workflows](final/03_V2_COMMERCIAL_AND_CUSTOMER_WORKFLOWS.md) and [conceptual data](final/04_V2_CONCEPTUAL_DATA_REQUIREMENTS.md)
- [Claude Code handoff](final/05_CLAUDE_CODE_FRONTEND_HANDOFF.md) and [migration considerations](final/06_V2_MIGRATION_CONSIDERATIONS.md)
- [P1 requirements seed](final/07_V2_REQUIREMENTS_SEED.md) and [owner decisions](final/08_OWNER_DECISIONS.md)

## WP1 · Discovery and business knowledge

- [Assessment baseline](00_ASSESSMENT_BASELINE.md)
- [Feature inventory](01_V1_FEATURE_INVENTORY.md) and [catalog](catalogs/feature_inventory.csv)
- [Business rules](02_V1_BUSINESS_RULES.md) and [catalog](catalogs/business_rules.csv)
- [Workflows](03_V1_WORKFLOWS.md)
- [Data contract assessment](04_V1_DATA_CONTRACT_ASSESSMENT.md), [dictionary](catalogs/data_dictionary.csv) and [draft V2 contract](proposals/PROPOSED_V2_DATA_CONTRACT.md)
- [Independent WP1 quality review](WP1_QUALITY_REVIEW.md)

The review records issues in the original WP1 evidence, including data semantics, report ownership and quota handling. Owner approval authorized the next assessment. It did not finalize the shipment contract. Use the WP2 source traces below for the corrected analytical interpretations.

## WP2 · Analytical intellectual assets

| Review question | Assessment | Associated evidence |
|---|---|---|
| What is calculated and which decisions are supported? | [05 · Analytics catalog and source key](05_V1_ANALYTICS_CATALOG.md), [06 · Mathematical and operational checks](06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md) | [Metric CSV](catalogs/metric_catalog.csv), [equivalent JSON](catalogs/metric_catalog.json) |
| Is allocation feasible and economically credible? | [07 · Model catalog](07_V1_OPTIMIZATION_MODEL_CATALOG.md), [08 · Independent validation](08_OPTIMIZATION_VALIDATION.md) | [Optimization and heuristic CSV](catalogs/optimization_models.csv) |
| What does AI receive and what can reports trust? | [09 · AI pipeline](09_V1_AI_PIPELINE_ASSESSMENT.md), [10 · Prompt catalog](10_V1_PROMPT_CATALOG.md), [11 · Output schemas](11_V1_REPORT_SCHEMA_ASSESSMENT.md) | [Sanitized prompt CSV](catalogs/ai_prompts.csv) |
| What should the customer be told? | [12 · Report methodology](12_V1_REPORT_METHODOLOGY.md), [13 · Financial claims](13_FINANCIAL_CLAIMS_ASSESSMENT.md) | [Opportunity Intelligence proposal](proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md) |

The [reference package](reference-datasets/README.md) contains five synthetic inputs, independent [metric](reference-datasets/expected-results/metrics.json) and [allocation](reference-datasets/expected-results/allocations.json) answers, [isolated V1 observations](reference-datasets/expected-results/isolated_v1_observations.json) and replay instructions. The [WP2 checkpoint](WP2_COMPLETION_REPORT.md) distinguishes confirmed defects from untested risks. These documents are assessment evidence and proposals. Owner review is the next step.

## WP1 verification history

Static inspection used `git ls-tree -r --name-only HEAD`, `git show HEAD:<path>`, `git grep -n -E <pattern> HEAD -- <paths>`, `git remote get-url origin`, `git rev-parse HEAD` and `git --no-optional-locks status --short --branch`. These commands completed locally for the inspected evidence. WP1 does not require starting the application. No application or integration tests ran.

Checkpoint checks passed for CSV record counts and key uniqueness using PowerShell Import-Csv and Group-Object (26 features, 11 rules and 29 fields), and for relative Markdown links using Test-Path across seven discovery documents. A second V1 revision and status check matched the clean starting checkout.
