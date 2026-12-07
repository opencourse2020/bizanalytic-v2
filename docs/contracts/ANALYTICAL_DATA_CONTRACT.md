# Analytical data contract · approved shipment-v1

The owner approved this contract under P5A-C-FINAL (D-033).

Pin every run to an exact dataset version and authorized workspace. Use `services.ready_shipments(user, workspace_id, dataset_id, number)` for authorized ready-only reads. Resolve related objects with workspace scope before use. Workers must reload authority and verify the workspace and record relationship. A READY version has validation and confirmation metadata, a positive accepted count, and a fixed source plus mapping. No draft data is served through that query.

Typed relational `Shipment` rows retain currency, shipment date, normalized directional locations, versions of source labels, and typed charge, distance, weight and service observations. The version keeps inspection evidence, confirmed headers and mapping options, source SHA-256 and timestamps via its source record, and raw/accepted/excluded counts. The original source is private. `source_row` points to the record used for provenance. The [shipment schema](CANONICAL_SHIPMENT_SCHEMA.md) defines units and null treatment.

## Capability registry

Each capability stores its identifier, status, supported flag, field prerequisites, eligible rows, accepted rows, semantic requirements, reason, and limitations. The raw denominator is available from the version. `eligible_observation` in `apps.ingestion.capabilities` applies the same coverage predicate to normalized row dictionaries and confirmed options. No thresholds or business figures are computed.

| Capabilities | Required supporting observations |
|---|---|
| `shipment_count` | All accepted shipments |
| `total_freight_expenditure`, `cost_per_shipment`, `period_expenditure` | Confirmed inclusive, nonnegative total on dated accepted observations |
| `base_freight_expenditure` | Explicitly mapped nonnegative base amount |
| `cost_per_distance`, `cost_per_weight` | Same-row eligible total and positive normalized exposure, plus actual or planned distance basis for distance |
| `carrier_expenditure`, `lane_expenditure` | Eligible total with a carrier label or a directed lane with country and either region or postal code at both endpoints |
| `delivery_performance`, `delivery_timeliness` | Recognized status for completion and a distinct comparable planned/actual clock for timeliness |
| `fuel_surcharge_exposure`, `accessorial_exposure` | Confirmed distinct nonnegative components |
| `contract_rate_comparison` | Structural coverage only. Comparable charge basis, positive rate, confirmed rate basis and applicable exposure |
| `anomaly_screening`, `carrier_optimization` | Structural coverage only. Identified lane, carrier, mode and eligible total before downstream operational and methodological checks |

`supported` means at least one compatible observation exists and no validation blocker remains. Partial coverage is expected and must be disclosed. `structural_only` means the available data can be screened to assess sufficiency in a later phase. An all-missing column is no evidence. For P5B choose compatible cohorts and independent metric denominators, disclose exclusions, avoid pooling incompatible bases, and confirm anomaly thresholds with evidence. For P5C require viable alternatives, commitments and capacity evidence. Neither figures nor solutions are generated here.

The [synthetic fixture package](../../tests/fixtures/p5a/README.md) includes a representative data source for downstream tests. Only confirmed inclusive amounts establish all-in eligibility. Unknown, exclusive and component-only amounts do not establish all-in expenditure. Preserve negative adjustments and exclude them from gross charge metrics. P5B must disclose adjustments separately and distinguish gross observed charges from net expenditure.
