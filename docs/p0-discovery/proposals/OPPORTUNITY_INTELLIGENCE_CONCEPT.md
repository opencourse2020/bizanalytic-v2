# Opportunity Intelligence · concept for owner review

**PROPOSED.** Preserve the chain from a measured exception to an operational decision and a separately verified outcome. This document grants no implementation, pricing, schema or phase approval.

## What V1 contributes

[Source key](../05_V1_ANALYTICS_CATALOG.md). O31–231 supplies a scenario comparison. O288–482 supplies lane context. O489–764 and O771–937 provide peer flags and invoice references. F396–427 identifies a score sensitivity. R248–307 provides concise action and follow-up formats. V2556–2596 and M979–1041 keep structured results and a breakdown. These are useful starting points. They do not establish a durable opportunity ID, supported net benefit, overlap treatment or realized-outcome ledger.

## Candidate record

| Group | Proposed fields and evidence test |
|---|---|
| Identity | Stable opportunity ID, version, organization, report, category, status, responsible role and review date. Distinguish new evidence from a repeated upload. |
| Problem | Business question, affected service and exposure, supporting evidence IDs, source period, grain, cohort, exclusions and data sufficiency. Preserve formula version and reproducible input digest. |
| Baseline | Quantity, service level, cost components, currency, units, denominator, current spend and counterfactual. Identify the affected charge keys and compatible demand. |
| Proposed action | Specific intervention, owner, next verification step, no-change alternative, required approvals, dependencies, timing and implementation effort. |
| Economics | Gross savings, one-time implementation costs, recurring expense, fees, service or capacity trade-offs, period net benefit and conservative/base/upside estimates. Use explicit null with reason when unpriced. |
| Time | Analysis start/end and as-of date, one-time vs recurring classification, ramp, forecast horizon, annualization assumptions, seasonality and annual eligibility. |
| Confidence | Evidence quality, sample support, statistical uncertainty, sensitivity, missing data, operational feasibility, reversible risks and hard constraints. Keep each assessment explainable. |
| Interactions | Shared shipments and charge components, overlap group, mutually exclusive choices, prerequisites, joint-scenario ID and incremental contribution. |
| Verification | Priority, review status, verification evidence, independent reviewer, accepted/rejected reason, implementation date, measured outcome, confirmed cash and comparison window. Keep forecast and realization separately. |

## From signal to decision

1. **Detected.** A versioned metric, peer screen or scenario identifies a problem. A hypothesis carries no default value. An invoice above a median goes to review.
2. **Checked.** Reconcile tariff and amounts, eligibility, demand, confidence and service constraints. Unsupported or contradicted cases become deferred or rejected with a reason. A verified billing error may be a single credit.
3. **Priced.** Compare the same demand on one charge basis. Gross = baseline cost − feasible alternative cost. Net = gross + independent one-time credits − incremental implementation, operating and service costs. Exclude a credit already in the cost difference. Keep losses visible.
4. **Prioritized.** Check hard constraints before ranking. Place confirmed, time-sensitive credits with low effort ahead of weak high-dollar hypotheses. Show uncertainty, downside, operational effort and dependencies separately. A single opaque priority score is unnecessary.
5. **Approved and tracked.** A responsible human chooses an action. Measure after implementation against a matched baseline. Verify service, demand and accounting effects. Record realized, disputed and reversed amounts separately with dates.

## Worked synthetic decision

[Inputs](../reference-datasets/datasets/counterexamples.json) · [Expected result](../reference-datasets/expected-results/metrics.json)

For the invented three-month $1,000 baseline, opportunity SYN-01 changes the carrier mix by $100. SYN-02 is an $80 lane repricing wholly contained in that same benefit. SYN-03 is a $60 invoice candidate with only $40 independently confirmed as a one-time credit. Implementing SYN-01 costs $30 once. Assume the credit relates to a distinct historical charge.

| Step | Amount | Why |
|---|---|---|
| Unreconciled candidate sum | $240 | 100 + 80 + 60, unsuitable for a headline |
| Distinct period operating benefit | $100 | 100 + 80 − 80 overlap |
| Independent credit | $40 | Remaining $20 is unverified |
| Conditional period net | **$110** | 100 + 40 − 30 |
| Annual net | Unknown | Neither recurring volume nor seasonality is established. The credit cannot be multiplied by four. |

SYN-01 remains subject to rate and capacity verification. The $110 is a conditional forecast, not cash collected. If the intervention fails to win approval, retain only evidence for the distinct credit. If an action changes eligible volume for another action, reprice the combined remaining volume. Never apply both full standalone benefits to it.

## Owner choices still open

Agree the evidence threshold for displaying money, the person authorized to verify credits, compatible comparison cohorts, service guardrails, period normalization, treatment of fees and internal labor, overlap policy, confidence wording, approval roles and outcome tracking. [Financial audit](../13_FINANCIAL_CLAIMS_ASSESSMENT.md) supplies counterexamples for that review.
