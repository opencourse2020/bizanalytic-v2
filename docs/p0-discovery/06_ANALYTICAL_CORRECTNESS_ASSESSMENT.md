# 06 · Analytical correctness and decision validity

**Decision.** Reuse reconciled counts, component subtotals and transparent exception screens after specifying their populations. Withhold service-driven allocation, driver blame, profitability, fleet grades as benchmarks and the annual savings headline. A formula can be reproduced exactly while answering the wrong question.

[Evidence key and catalog](05_V1_ANALYTICS_CATALOG.md) · [Independent answers](reference-datasets/expected-results/metrics.json) · [Observed function results](reference-datasets/expected-results/isolated_v1_observations.json) · [Replay](reference-datasets/README.md)

## Method and bounds

The independent calculation uses row arithmetic, statistical definitions and exact combinatorics. It neither imports V1 nor takes V1 results as targets. The separate probe compiles only selected unchanged definitions from the pinned commit. Rows below marked **observed** refer to that probe. **Static** refers to inspected source and manual counterexamples. No application, trained model, provider or live data was used. Reference rules for timestamps, charges and invalid rows are synthetic test conditions, pending owner choice.

## Denominators and charge definitions

| Test and evidence | Independent expectation | V1 result and difference | Decision |
|---|---|---|---|
| 20 complete rows, R751–785 | 20 base charges total $5,580, $279/load. A $1,800 and B $3,780. U $1,200 and A charges $200 give $6,980 if disjoint. | Observed carrier sums and $180/$378 means agree. O357–375 lane spend $5,780 excludes $1,200. O805–814 screening includes all three components when present. | Different bases can be valid when labelled. No revenue or complete contribution margin follows from any of them. |
| Same loads, L124–136, R937–947 | $5,580/6,000 = $0.93/mi. Arithmetic mean of row rates = (10×1 + 10×0.90)/20 = $0.95. All-in $1.163333/mi. | Observed R mean and median $0.95. Difference from aggregate +$0.02. Local carrier “cost per mile” $0.20 equals surcharge per mile. First row base rate $1.00. | Keep separate base, surcharge and invoice rates. Use paired sums for a mileage budget and row averages for typical shipment rates. |
| 200 rows, R937–947 | $52,500/60,000 = $0.875/mi. Equal-load rate $1.385. Total with extras $65,500. | Observed R mean $1.385, median $1.32. Mean exceeds aggregate by $0.51. O lane spend $53,500. | Changing the estimator materially changes a purchasing benchmark. |
| 20 rows, L142–163, R778–783 | Fleet $5,580/30,000 = $0.186/lb versus $0.164 equal-load. A $1,800/12,000 = $0.15/lb. B $3,780/18,000 = $0.21/lb. | Observed R gives $0.15/$0.21. L gives $0.130/$0.198, differences −$0.020/−$0.012. | A ratio of means equals the ratio of totals only with matched rows. Weight eligibility by paired exposure. |
| S01, L124–136,346–372 | Base $100, 100 mi, 1,000 lb, 3 h. $0.001/lb-mi, $33.33/h, 33.33 mph elapsed, 8 theoretical repetitions. | Observed speed and repetitions agree. Both displayed lane pound-mile means round to 0.00. Cost per hour verified statically. | Preserve precision and clock type. Elapsed pace includes dwell and 24/t ignores stops, rest and return legs. |
| Same inputs, L135, I744–768 | No measured gallons. Fuel economy is unknown. | Observed 100/(20/4) = 20 nominal MPG. A surcharge and a reference price need not purchase five gallons. | Suppress MPG. Request fuel volume, vehicle, period and matching mileage before using it. |

The additive fixture assumes a separately billed fuel surcharge and accessorial. If S01 instead reports an inclusive $130 with $20 and $10 detail, adding both again gives $160, an overstatement of $30. This is a conditional counterexample. No customer double billing was verified. O327–351 also reads `AvgCostPerMile` as an amount, otherwise estimates fuel at $0.60/mi and driver cost at $0.18/mi. Neither estimate enters the displayed F+A spend. A rate cannot replace a dollar charge. The isolated lane function reports fuel data absent even when U is present.

## Population and service

| Input | Expected under stated fixture rules | Result and disposition |
|---|---|---|
| 20 and 200, L22–120,132–185, R744–765, O80–86,516, F96–129 | All completed. Measurably timely 11/20 = 55% and 160/200 = 80%. | **Observed** R carrier and driver fleet values agree because raw labels coincide with the test clocks. L gives 0% for both carriers in both sets. O driver fleet means are 0%. F service points are 0.1. **Static** LP coefficients are all zero after cleaning. |
| exposure, R965–1017 | Three completed, two with comparable clocks, one timely. Service 50%, coverage 2/3. One open $700 and one unknown. | **Observed** split 3/1/1 and open dollars agree. R gives 66.7%, +16.7 points. Bare Delivered was counted as timely. No promised time was checked. |
| identity and invalid, L58–120 | Hold both conflicting IDs and both missing keys. Review all six invalid cases before pooling. | **Observed** two identity rows survive, including one blank key. Six invalid rows survive. One infinite base rate and one infinite speed. Negative values, a second currency and malformed U require field-level policy. |
| bad_dates and exposure, L89–109 | No valid period for two invalid dates. Closed records with missing spend remain unknown. | **Observed** all-invalid dates raise KeyError at mode lookup. One closed base remains missing under pandas 3.0.1 with chained-assignment warnings. If fill succeeds the all-status mean would be (100+100+700+900)/4 = $450, including open and unknown records. Deployed behavior unknown. |
| legacy call chain L599–613 | A KPI frame requires a single population. | **Observed** direct composition raises TypeError because cleaning returns a tuple. The advanced caller unpacks it. Separate leaf results do not establish a successful legacy report. |

**Root cause verified in source.** L maps on-time, on time and delivered to `delivered`, late/delayed/overdue to `delayed`, and several pending labels to `in-transit`. R compares `delivered`, L and the LP compare `Delivered`, while F and driver screening expect `on-time`. Normalization loses whether a promise was met. A casing change alone cannot recover that fact. Proposed acceptance requires counts by raw value and normalized state, clock source, eligible completed denominators, missingness by segment and one shared service result across charts, constraints and narrative.

## Comparability and uncertainty

Local driver and route counts are nonmissing base-charge counts (L252–274,348–367). R754–755 and R853–854 count group rows. The local driver cutoff of five can therefore change membership when the same five trips have a missing charge. R789 also indexes the first carrier without an empty-set guard. L239–241 sorts an empty comparison table if there is only one carrier. These are source-level edge cases, with runtime pending.

**Observed Simpson reversal.** The 20-row carrier means and rates below reconcile to R. Strata are independently counted. Mode, equipment and service are held fixed. Even within a lane these tiny cells are evidence of a failure mode, insufficient for a tender.

| Carrier | Near | Far | Pooled | Equal 50/50 lane mix |
|---|---|---|---|---|
| A | 7/8 timely, $100 | 0/2, $500 | 70%, $180 | 43.75%, $300 |
| B | 2/2 timely, $90 | 2/8, $450 | 40%, $378 | 62.5%, $270 |

A appears cheaper and more reliable in aggregate while B wins both comparisons in **each** lane. Standardize to supported lane × mode × service × equipment × period cells, disclose unmatched volume and confidence intervals, and require signed capacity and quotes before recommending a shift. The [LP09 witness](08_OPTIMIZATION_VALIDATION.md) quantifies this error.

- **Odds and inference, static.** L182–242 chooses a worst carrier with the title-case rate, then builds lowercase tables. L1380–1398 reads p but recommends movement by odds. On [[8,2],[4,6]], odds ratio = 8×6/(2×4) = 6. Probability ratio = 0.8/0.4 = 2. The independent two-sided fixed-margin Fisher probability is 0.16980233. An odds multiplier cannot be labeled a probability multiplier. R787–810 separately constructs a rate comparison that is absent from its returned mapping. Require estimand, cell counts, interval, handling of ties/zero cells, multiple comparisons and an a priori baseline. SciPy execution pending.
- **Spread, static.** L1401–1418 and L1584–1602 use absolute quartile imbalance for “variance.” [1,5,9] and [4,5,6] both give zero, while sample SDs are 4 and 1 and IQRs 4 and 1. The separate smallest-IQR selection does measure central spread. Use dispersion on like charges with n. R759–762 uses sample SD over mean, with a zero fallback for nonpositive means. Singletons can yield missing dispersion.
- **Ranking and regression, static.** L250–291,346–420 ranks groups, takes absolute z above 2 and can call a cheap tail expensive. A five-trip driver minimum does not control assignment mix. The forest predicts base rate using distance, weight and actual duration with an unseeded 80/20 split, then scores all rows including training observations. Residual >$0.035/mi versus <0 uses asymmetric thresholds. No reported holdout accuracy or prediction interval supports an overpayment decision. Require time/group-separated evaluation, fixed seeds, a simple baseline and no post-outcome feature for pre-dispatch advice. Runtime pending.
- **Profiles and flow.** L1423–1578 infers behavior from strict above/below averages. Ties can disappear. R920–947 positive outbound minus inbound is a flow count. A vehicle could continue on a different tour or be repositioned outside the file. Require event, equipment, duty, dwell and sequence evidence for root causes, empty trips or utilization.

## Screening and valuation

| Method | Expected arithmetic | Isolated V1 result | Use and limitations |
|---|---|---|---|
| O364–475 lane screen, 20 rows | Near (980+100)/1,000 = 1.08. Far (4,600+100)/5,000 = 0.94. Shipment median 1.01. Positive gap (1.08−1.01)×1,000 = $70. | $70 and $840 annual. For 200 rows reference 1.35, gap $8,500 and $102,000 annual. Both period screens match. | Ranking sorts by mean load dollars, so Far can be “worst” while Near supplies the rate gap. Fleet medians confound length and fixed fees. This is neither a profit calculation nor a realizable savings target. |
| O771–937 fences, seven rows | Q1=median=Q3=$130. $40 low and $300 high, positive review gap $170. | 2/7 = 28.6%, $170, annual $2,040. In 200 rows T060 $725 vs $225 gives $500 and $6,000 annual. | Correct flag arithmetic. Remapping only sparse carrier cells to a lane pool leaves some rows without bounds. V1 divides by all rows. Report screened count, coverage and both tails. Obtain invoice and tariff evidence before crediting anything. |
| O489–764 drivers, 25 raw cases | Peer rates [1,1,1,1,3], mean 1.4, sample SD √0.8, upper limit 2.74164. D5 alone flagged. Illustrative gap (3−1.4)×500=$800. | D5, $800 and annual $9,600 agree mechanically. One real flag, five truthy flag strings at M1004–1009. | Equal-driver peer SD is a cross-sectional screen. No time-ordered stable process or volume-adjusted limits. With unequal distances a mean row-rate gap times total miles can misstate dollars. |

Driver limits use 1.5 SD below 20 drivers, 1.75 for 20–49 and 2 thereafter. The code compares service, mean base and fuel rates and within-driver cost SD. Zero spread offers no discrimination. O702–713 prices service as |z|×$50×n/20 despite commentary about percentage points. Dispersion contributes zero. No penalty schedule or driver causality was established. The raw drivers case tests the leaf directly, distinct from the normalized 20/200 cases.

## Fleet formula audit

F113–352 transforms each dimension with the [catalog formulas](catalogs/metric_catalog.csv), rounds it to one decimal, then F357–427 redistributes the available 30/25/20/15/10 weights. The clipped weighted mean is rounded to integer. Grade cutoffs are 40, 60, 75 and 90. Drag maximizes weight × (100−score). Strength maximizes weight × score. The projected change substitutes 75 for drag using the already rounded composite.

| Case | Independent check | Observed | Judgment |
|---|---|---|---|
| Direct one-row input | Service 92.4, cost 40.0, fuel 63.3, route 4.8. Sum of weighted points divided by 90 rounds to 57. | 57. No predictability dimension. | Arithmetic matches. The sparse-driver CV fallback of 0.5 is invented information. |
| Only ten raw on-time labels | Logistic at 100 gives 92.4. One dimension rounds to 92. Substitution yields 75. | Elite, “gain” −17. | Incorrect improvement direction. Suppress nonpositive gains and restrict grades by evidence coverage. |
| No dimensions | No defensible grade. | 0 with Insufficient data. | Mask numerical zero in comparisons and charts. |
| Normalized 20 | Rounded [0.1,20,78.3,67,100] weighted sum 40.74 rounds to 41. Clock-based service would give S(55,75,0.1) = 11.9 points alone. | 41. Service dimension 0.1. | Weighting reproducible. Input service is inconsistent. |
| Normalized 200 | 0.5% anomaly rate reduces predictability by 30×0.5/10 = 1.5 points. | With screen 92.6 and total 40. Omitted screen 94.1 and total 41. | Missing evidence improves grade. Mark unavailable and disclose component coverage. |

The service midpoint is 75 while the displayed industry figure is 85%. Cost and fuel constants of $0.50 and $0.40 per mile control logistic transforms. No source population, date, calibration or outcome validation was located. Lane frequency varies with file duration, and surcharge consistency cannot measure physical efficiency. Preserve explainable components only, subject to owner-approved eligibility, comparability and independent calibration. [Financial claims](13_FINANCIAL_CLAIMS_ASSESSMENT.md) assesses recurrence and overlap.
