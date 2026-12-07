# 08 · Independent optimization validation

[14 cases](reference-datasets/datasets/allocation_cases.json) · [Exact results](reference-datasets/expected-results/allocations.json) · [Replay](reference-datasets/README.md) · [Model and evidence](07_V1_OPTIMIZATION_MODEL_CATALOG.md)

**Result.** All 14 independent case assertions succeeded. These are checks of the reference arithmetic. PuLP and CBC were not exercised. The installed assessment interpreter lacked PuLP and SciPy. No dependency was installed. V1 solver statuses, binding values, numerical tolerances and end-to-end rendering remain IMPLEMENTED BUT UNTESTED. The fallback alone ran as an isolated function.

## Independent method

For A share x and B share 1−x, intersect [0,1], [1−u,u] and (sA−sB)x ≥ q−sB. If equal service is below q the set is empty. For the independent capacity extension also intersect [1−capB/N, capA/N]. Check all boundary candidates with exact rational comparisons, then minimize N(cB+(cA−cB)x). Separately enumerate every integer A count 0…N against the constraints. Flat optima retain their full interval. Missing coefficients stop the reference evaluation. No V1 routine supplies these answers.

Amounts below are synthetic period USD. The delta is current minus best and can be negative. The optional capacity and integer comparisons are independent stress tests outside the implemented LP. Some cases override the defaults. Coefficients are controlled inputs, not claims that the active normalizer can produce them.

| Case | Current → minimum | Optimal A share or state | Gross change | Interpretation for V1 |
|---|---|---|---|---|
| LP01 | 1,200 → 1,120 | 70% | +80 | 7×100 + 3×140. Cap binds, service 87%. Valid share solution only. |
| LP02 | — | infeasible | — | Even the better service of 70% cannot meet 90%. Distinguish actual infeasibility from solver failure. |
| LP03 | 1,320 → 1,000 or 1,240 | 100% or 40% | +320 or +80 | Cap u=1. External maximum four A loads binds. An unconstrained figure overstates this opportunity by $240. |
| LP04 | 1,240 → 1,200 | 50% | +40 | 1−0.4x ≥ 0.8. Service binds before diversification. |
| LP05 | — | missing cost | — | Reject before solving. V1 has no equivalent explicit coefficient gate in O73–145. |
| LP06 | 1,100 → 1,100 | 30–70% | 0 | All integer counts 3…7 tie. Do not test for one arbitrary solver vector. |
| LP07 | 1,120 → 1,120 | 70% | 0 | Baseline already minimizes cost. |
| LP08 | — | infeasible | — | Normalized 20-row service vector (0,0) fails 45%. This is an encoding failure. |
| LP09 | 5,580 → 4,788 | 70% | +792 | Replacing only the coefficients with 70% and 40% gives modeled service 61%. Pooled averages reverse the lane decision. |
| LP10 | 1,400 → 1,000 or 1,400 | 100% or 0% | +400 or 0 | A ineligible. Zero external capacity removes the entire opportunity. |
| LP11 | 380 → 336 or 340 | 70% or 2/3 | +44 or +40 | Relaxation buys 2.1 A shipments. Best integer assignment buys two. |
| LP12 | 1,010 → 1,006 | 70% | +4 | Gain $0.40/load would be categorized as no improvement. |
| LP13 | 12,000 → 10,040 | 99% | +1,960 | Stored 1% B can disappear. Projected service becomes 89.1% rather than 90% if omitted exactly at threshold. |
| LP14 | 1,120 → 1,240 | 40% | −120 | Current 72% service violates the 84% mandate. The extra cost buys compliance. |

## Counterfactual check on LP09

The [20-load evidence](06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md) fixes ten Near and ten Far shipments. Keeping the observed lane prices, even the cheapest way to give A fourteen loads assigns all ten Near and four Far to A. It costs 10×100 + 4×500 + 6×450 = **$5,700**, or $120 above current. Moving A to fourteen via the pooled model instead prices 14×180 + 6×378 = **$4,788**, apparently saving $792. That $912 discrepancy comes from changing the implied mix underneath the same twenty loads.

As a second hand check, A costs $10 more Near and $50 more Far. With only the two portfolio caps, A must take at least six shipments. Assign six Near to A and leave B four Near and ten Far. Cost = 600 + 360 + 4,500 = $5,460. Historical cell service would imply (6×0.875 + 4×1 + 10×0.25)/20 = 58.75%, above the chosen floor. This illustrative $120 difference requires unverified volume, service stability and acceptance. No carrier decision or annual figure follows.

The [direct fallback probe](reference-datasets/expected-results/isolated_v1_observations.json) proposed A 75.4%, B 24.6%. Independently, (1−180/378+0.7)/(1−180/378+0.7+0.4) ≈ 0.7537. That exceeds the cap by about 5.4 percentage points. The displayed five-load change would also take A to 15/20. This is verified behavior of the heuristic only.

## Acceptance checks proposed for later work

1. Reject missing, nonfinite or unsupported coefficients. Reconcile N, baseline actual dollars, current feasibility and metric provenance. A service requirement can make the current plan infeasible.
2. Preserve native termination, solver version, objective, residuals, integrality, complete vector and reason for every excluded recommendation. Re-evaluate constraints on the displayed plan. Test absent solver, interruption and numerical tolerance separately.
3. Test rate breaks, capacity reductions, unsupported lane or equipment, price changes, minimum commitments, service deterioration and rounding. E.g. LP01 saves $80 gross, so $80 in transition costs alone erases the benefit.
4. Report period, current cost, scenario cost, incremental costs, remaining uncertainty and overlaps. A feasible set, an implementable tender and a credible net opportunity need separate approval. No fixture asserts financial realization.
