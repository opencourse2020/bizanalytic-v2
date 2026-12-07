# Proposed V2 shipment data contract

**DRAFT — NOT APPROVED**

Propose versioned import manifests that describe the source system, reporting period, record grain, units, currency and source-specific field mapping. Preserve the source file and row identity. Make unknown units and missing values explicit and preserve the original alongside any correction. If the source represents invoices, invoice lines or multi-leg movements, require an explicit supported mapping or decline shipment-level analysis.

- Use an organization-scoped source key and stable shipment reference at the declared grain. Surface collisions and distinguish exact duplicates from conflicting records.
- Store postal codes and external identifiers as text. Match carriers using scoped provider IDs where available, preserving source labels. Record location matches and unresolved geography.
- Capture shipment status and service timeliness independently. Retain source status and specify actual and planned event timestamps, timezone and duration basis where available.
- Use explicit distance basis, declared units, currency codes and decimal amounts. Preserve the breakdown of total, fuel, accessorials and other charges. Capture revenue and fuel volume as separate optional inputs. Record any approved conversion rate and effective date.
- Store the schema version and accepted aliases. Reject ambiguous automatic mappings or require review. Return source-row errors, accepted/rejected counts, missingness, transformations and analysis eligibility.
- Enable cost ratios only for compatible amounts and positive denominators; enable MPG only with fuel volume or an approved equivalent; require comparable service timing for on-time delivery and revenue and relevant costs for profitability.

Open decisions include supported file formats, row grain, tenant identity policy, allowed mappings and conversions, retention, partial acceptance, cost inclusions and eligibility thresholds. [V1 evidence](../04_V1_DATA_CONTRACT_ASSESSMENT.md)
