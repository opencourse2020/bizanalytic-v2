# Analytical metric registry · metrics-1

Owner-approved under P5B-C-FINAL (D-037). The owner accepts the financial semantics and weighted aggregation below. The [executable definitions](../../apps/analytics/registry.py) drive the [evidence contract](ANALYTICAL_EVIDENCE_CONTRACT.md). One accepted shipment is one unit of shipment weight. All entries use a single READY shipment-v1 version, shipper perspective, confirmed currency, options and shipment-date period. Source counts reconcile raw = accepted + excluded. Excluded records never enter shipment cohorts.

## Reading a result

- Coverage is eligible / accepted within the displayed cohort. Each metric reports both counts, the ineligible complement and version raw count. Counts of events use the universe checked for that event. Eligibility counters and coverage may report a measured zero. A missing field is never a monetary zero. Absent statistical support or a nonpositive ratio denominator yields null.
- A, B and C in the table below are defined by the grouping key. A means all five splits (carrier, lane, mode, carrier × lane, carrier × mode). B means shipment date. C means shipment month. A dash means no split. Network values exist except for shares of the network and the peer gap. Calendar grouping always uses shipment date.
- Gross means observed nonnegative **inclusive** charges. Zero charges count. Reported negative amounts and each component adjustment remain separate signed observations. Never sum those categories together, add components to gross or label gross as net. Unknown, exclusive or component-only sources lack all-in eligibility. Component ratios require both values on each included row. A fuel expense incurred by the carrier cannot supply shipper surcharge evidence.
- Exposure rates divide paired sums. Per-shipment distributions instead give one vote to each valid shipment ratio. Miles use one declared actual or planned basis. Canonical units are miles, pounds, pallets and cubic feet. Population SD uses the square root of the mean squared deviation from the cohort mean, requiring two observations to describe variation. Quantiles interpolate linearly at zero-based position (n − 1)p. A single observed value supports a descriptive quantile only.
- Carrier groups use exact normalized labels. Each end of a directed lane needs city, country and either region or postal code. Keep all available geography in the key. Count frequency and service independently of charges. Group shares use all accepted shipments or full eligible gross, including unattributed observations. Concentration uses identified shipment counts only, including when calculated inside a lane. Label this explicitly as shipment-based HHI = sum(count²) / sum(count)². Expenditure-based HHI remains a possible enhancement. Labels do not prove common legal identity.
- Completion rate does not measure carrier failure. Completion uses delivered among recognized statuses, including pending and cancelled in the denominator. Timeliness uses the P5A pair on one clock with blank or delivered status. A noncompletion status with any actual event is counted as a conflict. Preserve reported status and withhold conflicting timeliness. Actual at or before promise is on time. Positive delay uses calendar days or elapsed hours for offset instants and same-start durations. Only explicit duration observations support duration SD.
- Contract candidates require a positive rate, confirmed base or inclusive actual and any applicable positive exposure with a known mileage basis. No tariff equivalence follows. No discrepancy amount is available.

## Definitions

| Identifier | Aggregation | Unit | Fields | Eligibility | Minimum | Splits | Limitation |
|---|---|---|---|---|---:|---|---|
| `raw_count` | Version raw rows | rows | `source_row` | P5A reconciliation | 1 | — | Source scope only |
| `excluded_count` | Version excluded rows | rows | `source_row` | P5A reconciliation | 1 | — | Source scope only |
| `shipment_count` | Count accepted | shipments | `shipment_id` | All accepted | 1 | A, B, C | Excludes rejected rows |
| `shipment_share` | Group count / all accepted | fraction | `shipment_id` | Accepted in group | 1 | A, B, C | Source labels only. Mix and terms may differ. |
| `financial_count` | Count eligible | shipments | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A, B, C | Observed gross charges only. No net or completeness claim. |
| `financial_coverage` | Financial count / accepted | fraction | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A, B, C | Observed gross charges only. No net or completeness claim. |
| `gross_charges` | Sum inclusive totals | currency | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A, B, C | Observed gross charges only. No net or completeness claim. |
| `gross_share` | Group gross / version gross | fraction | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A | Source labels only. Mix and terms may differ. |
| `cost_per_shipment` | Sum / eligible count | currency | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A, C | Observed gross charges only. No net or completeness claim. |
| `median_cost` | Median | currency | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A | Observed gross charges only. No net or completeness claim. |
| `min_cost` | Min | currency | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A | Observed gross charges only. No net or completeness claim. |
| `max_cost` | Max | currency | `total_freight_cost` | Confirmed inclusive nonnegative total | 1 | A | Observed gross charges only. No net or completeness claim. |
| `cost_sd` | Population SD | currency | `total_freight_cost` | Confirmed inclusive nonnegative total | 2 | A | Observed gross charges only. No net or completeness claim. |
| `negative_reported_count` | Count | observations | `reported_freight_cost` | Observed field, count negatives | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_reported_value` | Signed sum | currency | `reported_freight_cost` | Observed field < 0 | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_base_count` | Count | observations | `base_freight_cost` | Observed field, count negatives | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_base_value` | Signed sum | currency | `base_freight_cost` | Observed field < 0 | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_fuel_count` | Count | observations | `fuel_surcharge` | Observed field, count negatives | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_fuel_value` | Signed sum | currency | `fuel_surcharge` | Observed field < 0 | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_accessorial_count` | Count | observations | `accessorial_cost` | Observed field, count negatives | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_accessorial_value` | Signed sum | currency | `accessorial_cost` | Observed field < 0 | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_other_count` | Count | observations | `other_surcharge` | Observed field, count negatives | 1 | — | Separate adjustments. Categories may overlap. |
| `negative_other_value` | Signed sum | currency | `other_surcharge` | Observed field < 0 | 1 | — | Separate adjustments. Categories may overlap. |
| `base_charges` | Sum component | currency | `base_freight_cost` | Mapped nonnegative base | 1 | A | Never add to inclusive total |
| `fuel_charges` | Sum component | currency | `fuel_surcharge` | Mapped nonnegative fuel, confirmed distinct | 1 | A | Never add to inclusive total |
| `fuel_exposure` | Component sum / total sum | fraction | `fuel_surcharge`, `total_freight_cost` | Mapped nonnegative fuel, confirmed distinct and Confirmed inclusive nonnegative total | 1 | A | Same rows only |
| `accessorial_charges` | Sum component | currency | `accessorial_cost` | Mapped nonnegative accessorial, confirmed distinct | 1 | A | Never add to inclusive total |
| `accessorial_exposure` | Component sum / total sum | fraction | `accessorial_cost`, `total_freight_cost` | Mapped nonnegative accessorial, confirmed distinct and Confirmed inclusive nonnegative total | 1 | A | Same rows only |
| `other_charges` | Sum component | currency | `other_surcharge` | Mapped nonnegative other, confirmed distinct | 1 | A | Never add to inclusive total |
| `accessorial_incidence` | Count positive / observed | fraction | `accessorial_cost` | Distinct nonnegative accessorial | 1 | A | Includes confirmed zeros |
| `cost_per_mile` | Sum charges / sum exposure | currency/mile | `total_freight_cost`, `distance_mi` | Confirmed inclusive nonnegative total and positive distance_mi with known basis | 1 | A, C | Observed gross charges only. No net or completeness claim. |
| `shipment_mile_mean` | mean of individual ratios | currency/mile | `total_freight_cost`, `distance_mi` | Confirmed inclusive nonnegative total and positive distance_mi with known basis | 1 | — | Equal shipment weight |
| `shipment_mile_p25` | p25 of individual ratios | currency/mile | `total_freight_cost`, `distance_mi` | Confirmed inclusive nonnegative total and positive distance_mi with known basis | 1 | — | Equal shipment weight |
| `shipment_mile_median` | median of individual ratios | currency/mile | `total_freight_cost`, `distance_mi` | Confirmed inclusive nonnegative total and positive distance_mi with known basis | 1 | — | Equal shipment weight |
| `shipment_mile_p75` | p75 of individual ratios | currency/mile | `total_freight_cost`, `distance_mi` | Confirmed inclusive nonnegative total and positive distance_mi with known basis | 1 | — | Equal shipment weight |
| `cost_per_pound` | Sum charges / sum exposure | currency/pound | `total_freight_cost`, `weight_lb` | Confirmed inclusive nonnegative total and positive weight_lb | 1 | A, C | Observed gross charges only. No net or completeness claim. |
| `shipment_pound_mean` | mean of individual ratios | currency/pound | `total_freight_cost`, `weight_lb` | Confirmed inclusive nonnegative total and positive weight_lb | 1 | — | Equal shipment weight |
| `shipment_pound_p25` | p25 of individual ratios | currency/pound | `total_freight_cost`, `weight_lb` | Confirmed inclusive nonnegative total and positive weight_lb | 1 | — | Equal shipment weight |
| `shipment_pound_median` | median of individual ratios | currency/pound | `total_freight_cost`, `weight_lb` | Confirmed inclusive nonnegative total and positive weight_lb | 1 | — | Equal shipment weight |
| `shipment_pound_p75` | p75 of individual ratios | currency/pound | `total_freight_cost`, `weight_lb` | Confirmed inclusive nonnegative total and positive weight_lb | 1 | — | Equal shipment weight |
| `cost_per_pallet` | Sum charges / sum exposure | currency/pallet | `total_freight_cost`, `pallet_count` | Confirmed inclusive nonnegative total and positive pallet_count | 1 | A, C | Observed gross charges only. No net or completeness claim. |
| `shipment_pallet_mean` | mean of individual ratios | currency/pallet | `total_freight_cost`, `pallet_count` | Confirmed inclusive nonnegative total and positive pallet_count | 1 | — | Equal shipment weight |
| `shipment_pallet_p25` | p25 of individual ratios | currency/pallet | `total_freight_cost`, `pallet_count` | Confirmed inclusive nonnegative total and positive pallet_count | 1 | — | Equal shipment weight |
| `shipment_pallet_median` | median of individual ratios | currency/pallet | `total_freight_cost`, `pallet_count` | Confirmed inclusive nonnegative total and positive pallet_count | 1 | — | Equal shipment weight |
| `shipment_pallet_p75` | p75 of individual ratios | currency/pallet | `total_freight_cost`, `pallet_count` | Confirmed inclusive nonnegative total and positive pallet_count | 1 | — | Equal shipment weight |
| `cost_per_cubic_foot` | Sum charges / sum exposure | currency/cubic_foot | `total_freight_cost`, `volume_ft3` | Confirmed inclusive nonnegative total and positive volume_ft3 | 1 | A, C | Observed gross charges only. No net or completeness claim. |
| `shipment_cubic_foot_mean` | mean of individual ratios | currency/cubic_foot | `total_freight_cost`, `volume_ft3` | Confirmed inclusive nonnegative total and positive volume_ft3 | 1 | — | Equal shipment weight |
| `shipment_cubic_foot_p25` | p25 of individual ratios | currency/cubic_foot | `total_freight_cost`, `volume_ft3` | Confirmed inclusive nonnegative total and positive volume_ft3 | 1 | — | Equal shipment weight |
| `shipment_cubic_foot_median` | median of individual ratios | currency/cubic_foot | `total_freight_cost`, `volume_ft3` | Confirmed inclusive nonnegative total and positive volume_ft3 | 1 | — | Equal shipment weight |
| `shipment_cubic_foot_p75` | p75 of individual ratios | currency/cubic_foot | `total_freight_cost`, `volume_ft3` | Confirmed inclusive nonnegative total and positive volume_ft3 | 1 | — | Equal shipment weight |
| `carrier_unidentified_count` | Count without key | shipments | `carrier` | All accepted, count missing keys | 1 | lane | Source labels only. Mix and terms may differ. |
| `carrier_unidentified_gross` | Sum without key | currency | `carrier`, `total_freight_cost` | Missing key and Confirmed inclusive nonnegative total | 1 | lane | Source labels only. Mix and terms may differ. |
| `carrier_active_count` | Distinct known keys | labels | `carrier` | Known directed lane or exact carrier label | 1 | lane | Source labels only. Mix and terms may differ. |
| `carrier_top_share` | Max known count / known count | fraction | `carrier` | Known directed lane or exact carrier label | 1 | lane | Source labels only. Mix and terms may differ. |
| `carrier_hhi` | Sum squared known shipment shares | index 0–1 | `carrier` | Known directed lane or exact carrier label | 1 | lane | Source labels only. Mix and terms may differ. |
| `lane_unidentified_count` | Count without key | shipments | `origin_*`, `destination_*` | All accepted, count missing keys | 1 | — | Source labels only. Mix and terms may differ. |
| `lane_unidentified_gross` | Sum without key | currency | `origin_*`, `destination_*`, `total_freight_cost` | Missing key and Confirmed inclusive nonnegative total | 1 | — | Source labels only. Mix and terms may differ. |
| `lane_active_count` | Distinct known keys | labels | `origin_*`, `destination_*` | Known directed lane or exact carrier label | 1 | — | Source labels only. Mix and terms may differ. |
| `lane_top_share` | Max known count / known count | fraction | `origin_*`, `destination_*` | Known directed lane or exact carrier label | 1 | — | Source labels only. Mix and terms may differ. |
| `lane_hhi` | Sum squared known shipment shares | index 0–1 | `origin_*`, `destination_*` | Known directed lane or exact carrier label | 1 | — | Source labels only. Mix and terms may differ. |
| `completed_count` | Count delivered | shipments | `delivery_status` | Recognized status | 1 | A, C | No timeliness inference |
| `completion_rate` | Delivered / recognized | fraction | `delivery_status` | Recognized status | 1 | A, C | No timeliness inference |
| `completion_coverage` | Recognized / accepted | fraction | `delivery_status` | Recognized status | 1 | A, C | No timeliness inference |
| `timeliness_count` | Count pairs | shipments | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock | 1 | A, C | No grace or causal inference |
| `timeliness_coverage` | Pairs / accepted | fraction | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock | 1 | A, C | No grace or causal inference |
| `on_time_count` | Count actual <= planned | shipments | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock | 1 | A, C | No grace or causal inference |
| `on_time_rate` | On time / pairs | fraction | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock | 1 | A, C | No grace or causal inference |
| `late_count` | Count actual > planned | shipments | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock | 1 | A, C | No grace or causal inference |
| `late_rate` | Late / pairs | fraction | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock | 1 | A, C | No grace or causal inference |
| `mean_delay` | Mean positive delay | clock | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock and late | 1 | A, C | No grace or causal inference |
| `median_delay` | Median positive delay | clock | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | P5A pair on confirmed clock and late | 1 | A, C | No grace or causal inference |
| `duration_sd` | Population SD of actual hours | hours | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | Confirmed duration and actual hours with blank or delivered status | 2 | A, C | No grace or causal inference |
| `status_conflict_count` | Count noncompletion statuses with actual evidence | shipments | `planned_delivery_*`, `actual_delivery_*`, `delivery_status`, `shipment_date` | Recognized status, count conflicts with actual event | 1 | A, C | No grace or causal inference |
| `contract_candidates` | Count structurally eligible | shipments | `contract_rate`, `contract_rate_basis`, `distance_mi`, `weight_lb`, `base_freight_cost`, `total_freight_cost` | All accepted, count P5A contract pairs | 1 | — | No term equivalence |
| `contract_difference` | Unavailable | currency | `contract_rate` | Requires commercial equivalence | 1 | — | Terms absent in shipment-v1 |
| `matched_cost_gap` | Highest carrier mean minus lowest carrier mean | currency | `total_freight_cost`, `carrier`, `mode`, `origin_*`, `destination_*`, `load_type`, `commodity`, `weight_lb`, `distance_mi`, `volume_ft3`, `pallet_count`, `rate_type`, `contract_rate_basis` | Two labels in exact peer cohort | 2 | peer | Descriptive, terms unverified |
