# Carrier allocation · allocation-1

Owner-approved under P5C-C-FINAL (D-042 and D-043). [Inputs](OPTIMIZATION_SCENARIO_CONTRACT.md) · [Evidence](OPTIMIZATION_EVIDENCE_CONTRACT.md) · [Solver](../../apps/optimization/solver.py) · [Independent verifier](../../apps/optimization/engine.py)

## Decision and scope

One shipper, currency, inclusive charge scope and common planning interval. Each exact cohort l is a directional shipment class. Its confirmed offers c form the entire choice set. An omitted pair has no variable and cannot receive demand. All capacities and commitments count whole shipments in that interval.

Minimize Σₗ꜀ kₗ꜀ xₗ꜀. Each x is a nonnegative integer. The coefficient k is a confirmed comparable cost per shipment. Exclude transition costs unless separately supported. Keep unknown implementation costs unknown. No routing, forecast or automatic dispatch follows.

| Constraint | Definition and application |
|---|---|
| Demand | Σ꜀ xₗ꜀ = Dₗ for every class, including zero demand |
| Local capacity | xₗ꜀ ≤ Uₗ꜀ when applicable |
| Shared carrier capacity | Σₗ xₗ꜀ ≤ B꜀ across every selected class when applicable |
| Minimum | xₗ꜀ ≥ Mₗ꜀ for each applicable contract |
| Eligibility | Ineligible or disqualified offers have x = 0. A positive commitment then makes the scenario infeasible. |
| Dependency | xₗ꜀ ≤ floor(shareₗ꜀ × Dₗ / 10000) for a share in basis points |
| Carrier qualification | A carrier below the class qualification in basis points cannot receive shipments |
| Modeled aggregate service | Σ꜀ qₗ꜀ xₗ꜀ ≥ Qₗ Dₗ using compatible supplied on-time basis points. This is a weighted expectation, with no delivery guarantee. |

Explicit `na` omits only the named restriction. Local bounds intersect demand, capacity, qualification, eligibility and share. Prechecks detect impossible bounds, total shortfalls, commitments and unattainable service maxima. CBC tests the joint system. Diagnostics are sufficient conflicts or a joint infeasibility indication. No automatic relaxation occurs.

## Numerical policy

PuLP 3.3.2 builds anonymous integer variables in sorted order and writes MPS inside a temporary private directory. The bundled CBC 2.10.3 executable runs directly with one thread, both random seeds 1, zero absolute and relative gap targets, elapsed-time budget and full solution output. The subprocess watchdog allows two seconds beyond the solver budget. Files are removed on context exit. No customer labels enter commands or MPS names.

Scale decimal cost text by 10,000 exactly. Maximum coefficient 9,999,999,999 and total demand at most 100,000 keep the integer objective below 10¹⁵, inside the exact integer range of binary64. CBC uses floating-point optimization. Never infer an optimality proof from a feasible assignment. Read the native termination header. Require every expected variable, finite nonnegative values within 0.000001 of integers and exact feasibility after conversion. Recompute demand, local and network capacities, commitments, eligibility, shares, service and objective independently. Compare the scaled objective exactly and reject an alleged optimum worse than a feasible baseline. A tie may yield another allocation across platforms.

## Comparison

Price the baseline and candidate at identical k, D, scope and period. Record baseline violations even when the solver finds a feasible alternative. Difference = baseline cost − candidate cost. Percent = 100 × difference / positive baseline, otherwise null. Preserve negative differences. Infeasible baselines are diagnostic comparisons only. Historical gross uses its original shipment-date scope and never supplies k. No extrapolation, annualization, recovery or realized benefit is established.
