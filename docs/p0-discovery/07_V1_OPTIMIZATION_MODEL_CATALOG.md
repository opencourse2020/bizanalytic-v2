# 07 · Optimization and decision models

**One optimization model was located.** The continuous carrier LP is a useful way to frame a scenario. Its solution cannot authorize dispatch, contract changes or a financial promise. The [machine inventory](catalogs/optimization_models.csv) includes the alternative heuristic as a separately classified comparator. [Validation](08_OPTIMIZATION_VALIDATION.md) gives independent witnesses. [Evidence key](05_V1_ANALYTICS_CATALOG.md) pins all source lines.

## OPT-001 · Carrier portfolio LP

O31–231 `optimize_carrier_allocation` groups a closed file by carrier. For each i, nᵢ is group size, cᵢ the arithmetic mean of base dollars, sᵢ the fraction whose stripped label equals `Delivered`, N the sum of group sizes. The decision xᵢ is the continuous fraction of the entire book assigned to i.

```text
minimize      Σ cᵢ xᵢ                         USD per shipment
subject to    Σ xᵢ = 1                         allocate the whole book
              Σ sᵢ xᵢ ≥ q                      portfolio service, default q = 0.45
              0 ≤ xᵢ ≤ min(1,u)                portfolio share, default u = 0.70
```

O153–156 repeats nonnegativity. The declared 0.05 minimum is unused. It is neither enforced nor penalized. With two carriers the cap implies at least 30% each. With three it can permit zero or arbitrarily small shares. A true conditional minimum would require a participation decision or an equivalent explicit rule. No such business requirement has been approved.

### Feasibility, optimum and reporting

- **Input.** At least two carriers pass the guard. Validate finite costs, probability bounds, N, paired counts and service support first. Missing service after merge defaults to zero. Missing charges can affect a mean without changing group size. Errors at earlier preprocessing may block construction.
- **Mathematical feasibility.** For valid nonnegative caps, their sum must reach one. Allocate mass in descending sᵢ order up to caps to find the maximum attainable service. Feasibility requires this maximum ≥ q. An exchange from a lower to a higher service carrier increases or preserves service, proving the bound. On the normalized L22–120 path every success coefficient is zero, making any positive floor impossible even with good deliveries.
- **Optimality.** A linear objective on a nonempty compact polytope attains a minimum at a vertex. A flat optimal face can support many solutions. Require a primal residual check and objective recomputation on the complete vector. A cost tie provides no reason to churn. No operational or integer optimum follows.
- **Scale.** k carriers yield k variables, two portfolio constraints and O(k) bounds/rows. Grouping scans shipments, repeated per-carrier lookups can rescan the grouped table. Solver performance was not measured. Additional lane/time variables expand with eligible combinations and discrete activation changes the problem class.
- **Termination.** O25 imports PuLP globally, O66–70 also tries locally. CBC runs with messages off, no explicit application time budget or post-solve residual check here. Every status other than Optimal maps to `infeasible`, obscuring interrupted, unsolved, undefined or unbounded states. O963–988 catches per-method exceptions separately. Distinguish invalid input, insufficient evidence, solver absent, execution error, infeasible, feasible incumbent and proved optimum.
- **Serialization.** O104–118 rounds current shares to four decimals before weighting. Three equal shares sum to 0.9999. At $1,000/load this alone understates baseline by $0.10/load. O171–181 retains shares strictly above 1% and rounds them before computing projected service. Cost still uses the solver objective. O190–210 shows moves above three percentage points with separately rounded counts. Such moves need not balance. Failure `current_ontime` is a fraction, success a percent.
- **Value.** O183–229 computes current weighted mean minus optimum, multiplies by N as a “month,” then by 12. A gain below $1/load changes the status to `no_improvement`, including losses and small positive gains. Only `optimal` feeds O998–1000. Economic materiality and solution status must be separate. See [financial audit](13_FINANCIAL_CLAIMS_ASSESSMENT.md).

## HEU-001 · Fallback

O234–281 computes eᵢ = 1 − cᵢ/max(c) + sᵢ with lowercase `delivered` and divides by Σe. This is a deterministic score with no optimizing objective. All equal positive costs and zero successes yield zero total score. All-zero prices also invalidate the ratio. It enforces no service, share, capacity or eligibility rules. Even automatic reachability is uncertain because O25 executes before the local import guard. The directly probed result violates the 70% cap. It must never stand in for a feasible solution.

## Decision-support boundaries

| Source | Method and output | Business test still required |
|---|---|---|
| O288–482 | Directed lane cost premium to internal shipment median | No decision variables or profit. Obtain rate bands, revenue, avoidable costs and customer commitments. |
| O489–764 | Cross-sectional driver deviations and dollar proxies | No sequential process control or prescriptive training effect. Verify assignments and actual penalties. |
| O771–937 | IQR screen and invoice review gaps | No optimal price. Verify applicable tariff, dimensions, exceptions and credits. |
| F66–457, L182–420 | Composite scoring, contingency, ranking, regression and residuals | Descriptive and statistical methods. No route solver, scheduling or fleet utilization optimizer found. |
| O944–1030, R1024–1114 | Orchestration, additive headline and narrative input | No joint portfolio allocation or overlap reconciliation. |

## Proposed operational test before reuse

Define demand by directed lane, period, service, mode, equipment and shipment class. For stratum j and eligible carrier i, units yᵢⱼ must sum to observed demand per j, be zero on unsupported pairs and respect time-specific available capacity, commitments, minimum tenders and network couplings. Use integers when loads cannot be split. Price at applicable forward quotes including tiers, minimum charges, fuel, accessorials and switching costs. Enforce service by contractual segment and stress uncertain performance with plausible bounds. Compare the same demand, period and cost basis for current and proposed plans.

These are questions for the owner. V1 includes a portfolio service floor and diversification cap. It does not demonstrate lane eligibility, compatible capacity, contract enforcement, rate validity at additional volume, dock schedules, balanced equipment or carrier acceptance. Historical success is an estimate affected by mix. Require supported cells, data coverage, sensitivity, an executable rounded plan and commercial confirmation before promoting a scenario.
