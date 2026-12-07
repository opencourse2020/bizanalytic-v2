# 05 · V1 analytics catalog

**Finding.** The reusable asset is a set of questions about spend, service, assignment, exposure and exception review. V1 has several answers to “cost per mile” and “on time.” A report must identify which question its number answers.

[51 catalog entries in CSV](catalogs/metric_catalog.csv) · [Equivalent JSON records](catalogs/metric_catalog.json) · [Correctness tests](06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md) · [Synthetic evidence](reference-datasets/README.md)

## Evidence key for documents 05–13

All V1 references use Git object `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`. Paths start at the V1 repository root. A letter followed by numbers denotes an inclusive line range. The machine catalogs expand the paths. See [WP1 baseline](00_ASSESSMENT_BASELINE.md) for the two settings trees and [review](WP1_QUALITY_REVIEW.md) for inherited uncertainties.

| Key | V1 source |
|---|---|
| L, O, F | `bizanalytic/logiflex/utils/local_analytics.py`, `or_models.py`, `fleet_score.py` respectively, all in the same directory |
| R, P, C | `bizanalytic/logiflex/utils/report_generator.py`, `prompts.py`, `call_llm.py` in that directory |
| D, I | `bizanalytic/logiflex/utils/process_data.py`, `pre_process_datafile.py` |
| V, M | `bizanalytic/logiflex/views.py`, `bizanalytic/logiflex/models.py` |
| T, K | `bizanalytic/templates/logiflex/` and `bizanalytic/templates/consulting/` |

VERIFIED identifies observed source behavior or an isolated execution, distinguished by `verification_basis`. Isolated verification covers exercised branches only. IMPLEMENTED BUT UNTESTED indicates runtime pending. PARTIAL means some related computation exists. NOT FOUND is bounded to inspected paths. INFERRED denotes interpretation, UNKNOWN denotes missing evidence and PROPOSED denotes an unapproved alternative. Correctness and usefulness are separate judgments. No deployment or customer result was verified.

In formulas, F is base `FreightCost_USD`, U is `FuelCost_USD`, A is `AccessorialCharges`, d is distance in miles, w pounds, t elapsed hours and p diesel price. F in a source citation denotes the score module. M517–565 describes base freight, surcharge and estimated miles. This is evidence for a possible interpretation, not assurance about an upload. Estimated and actual miles, payer and carrier perspectives, billing and physical consumption, shipment and invoice grain all require separate provenance.

## Paths to a number

1. **Advanced request.** V2332–2515 validates and reads the file, separates closed, open and unknown rows, invokes carrier comparisons and passes closed rows to `generate_full_report`. R1024–1114 invokes O944–1030, F66–457 and R737–947 before narrative generation. R965–1017 summarizes open exposure separately. Unknown rows have no equivalent business summary. V2516–2604 persists selected results. This is a source trace through the richer configuration, with end-to-end execution pending.
2. **Legacy request or task.** V280, L599–624 and L1302–1377 reference `run_analysis`. Its direct chain passes a three-frame tuple into a frame-only helper. Downstream L routines remain inspectable assets. Calling a leaf separately establishes its semantics only. L426–441 even rescales driver service for one consumer. Do not infer one common unit across templates.
3. **Ingestion alternatives.** I322–559 maps labels using patterns and a similarity threshold. I744–768 supplies price enrichment with a 3.142 fallback. I799–974 contains separate validator paths with different date and serialization behavior. D382–482 contains a distinct IQR capping/flagging pipeline. Its application before the active report was not established. Capping before auditing would erase evidence of unusual bills. See [data assessment](04_V1_DATA_CONTRACT_ASSESSMENT.md).
4. **Presentation and hypotheses.** Stored metrics, statistical flags, possible allocations, authored examples and generated claims have different origins. The [AI inventory](09_V1_AI_PIPELINE_ASSESSMENT.md), [schema crosswalk](11_V1_REPORT_SCHEMA_ASSESSMENT.md) and [claims ledger](13_FINANCIAL_CLAIMS_ASSESSMENT.md) identify where they meet.

## Coverage and reuse

| Catalog IDs | What exists | Appropriate decision and boundary |
|---|---|---|
| MET-DATA-001–003 | Keep-first IDs, closed/open partitions, outstanding dollars, carrier share above 50%, top five lanes and driver counts | Reconcile the population and prioritize follow-up. A snapshot cannot measure lateness without a due time. |
| MET-COST-001–014 | Base, fuel and add-on views, row and group cost ratios, spread, proposed portfolio rate and missing pallet/mode measures | Retain explicit component and exposure definitions. An average shipment, an average mile and a typical lane are different estimands. |
| MET-SERVICE-001–004 | Three success encodings and a proposed clock-based reference | Separate completed, eligible, timely, late, open, unknown and excluded counts. Bind time zones and grace to contract. |
| MET-CARRIER-001–004 | Count/share, cost and service ordering, contingency tables and a continuous allocation | Ask for comparable quotes. A ranking alone cannot justify reallocating work. See [07](07_V1_OPTIMIZATION_MODEL_CATALOG.md). |
| MET-DRIVER-001–005 | Mileage, elapsed pace, theoretical repetition, imputed MPG and peer profiles | Keep trip exposure. Retire unsupported driver attribution. Actual duration is an input. A planned-vs-actual service metric was not located in these paths. |
| MET-LANE-001–004 | Directed city pairs, spend intensity, internal premium, map and flow counts | Use as a queue for pricing and network review. No revenue ledger, dispatch sequence or capacity utilization denominator was located. |
| MET-STAT-001–006 | Absolute z scores, quartile asymmetry, forest residuals, cross-sectional limits, invoice fences, alternate clipping | Preserve investigative questions and raw observations. Separate model fitting from descriptive comparisons. |
| MET-FLEET-001–007 | Five transforms, grade, contributions and target substitution | Preserve component explanations and sensitivity tests. Weights, anchors and grades are uncalibrated. |
| MET-FIN-001–004 | Allocation, driver, invoice and composite amounts. Lane gap is MET-LANE-002. | Keep candidate-level evidence. No verified recoveries, implementation-cost ledger or mutually exclusive portfolio was found. |

The catalog records inputs, eligibility, arithmetic minimums, aggregation, weighting, nonfinite or missing handling, assumptions, limits, evidence and proposed reuse. An arithmetic minimum such as one load is never a claim of statistical adequacy. S(x,m,k) means 100/(1+exp(−k(x−m))). `clip` limits a fraction to [0,1] and `clip100` limits points to [0,100].

## Boundaries of the inventory

The tracked-tree search covered non-migration Python modules, task names, analysis libraries, grouping and quantile operations, model calls, report templates, sample JSON and the two consulting PDFs. The matching calculation and provider calls concentrate in the six calculation, preprocessing and provider modules L, O, F, D, R and C. No tracked notebook was identified. `bizanalytic/logiflex/utils/sample_generate.py:1–39` contains a random sample generator with a file-write side effect. It was inspected as source only. Its presence cannot establish the provenance of the displayed reports. The WP2 fixtures use fixed arithmetic sequences and hand-specified cases with no random draws.

The inspected calculation, task, view and report paths contain regression, ranking and contingency analysis. No active deterministic Pareto decomposition, time-series forecast, dedicated correlation matrix, clustering, route sequencing, pallet rate, mode-specific aggregation, measured utilization, causal lateness model or sourced external industry comparison was identified. Narrative requests for forecasts, “optimization,” driver categories and sample advice do not establish such methods. A ranked list alone supplies no cumulative Pareto share. The percentile helper at F41–63 is separate from the active score. L1423–1578 and `bizanalytic/logiflex/utils/report_helpers.py` supply classifications and explanatory content, without independent evidence of behavioral traits.

New metric definitions, eligibility thresholds and business interpretations remain proposals. The [test record](reference-datasets/README.md) preserves observed outputs including failures without changing a V1 function.
