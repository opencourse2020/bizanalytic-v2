# Opportunity prioritization · rules-1 / thresholds-1

Owner-approved under P5D-C-FINAL. [Executable policy](../../apps/opportunities/evidence.py) and [rule gates](OPPORTUNITY_RULE_REGISTRY.md).

## Qualification

Strength describes support for the stated observation. It has no probability interpretation. Every finding requires separate operational validation.

| Strength | Evidence |
|---|---|
| Strong | Full accessorial coverage, full carrier identification, full conflict-free qualifying delivery pairs, directly counted data gaps, or an independently supported level 3 optimum with feasible baseline and positive qualifying impact. |
| Moderate | Qualified exact-peer comparisons, adjacent-month differences, adequate partial carrier or service coverage, verified trade-offs, or a qualifying level 2 allocation or feasible incumbent. |
| Limited | Partial accessorials, anomaly flags, infeasible model or baseline and positive gross differences with nonpositive supported net. |

Historical evidence cannot establish achievable savings. A level 3 optimum is conditional on the supplied model and evidence. A feasible incumbent has no optimality guarantee. A strong data limitation means the missingness is well established.

## Ordinal decision procedure

Apply the first matching rule.

1. Limited evidence always requires investigation.
2. High applies to strong evidence with a missed customer target or a positive conditional net benefit.
3. Medium applies to any remaining declared target miss, conditional reduction or conditional net benefit.
4. Low applies to OPP-10 data completion.
5. Everything else requires investigation, including strong descriptive evidence without established materiality.

Sort high, medium, low, investigate. Break ties by ascending rule ID then ascending deterministic finding ID. No composite score, currency ranking, or hidden tie-break by commercial label. Priority is review order only. A small positive net may still lack commercial materiality.

## Impact and effort

Operational impact is target_gap only for a declared breach. Other operational impacts and all financial and strategic significance remain unknown until business materiality is established. The financial classification and amount are separate from significance.

Effort is a provisional action category. OPP-10 is low for obtaining missing inputs, OPP-01, OPP-02 and OPP-06 are medium for commercial or contingency review, and OPP-03 and OPP-08 are high for cross-carrier operational changes. OPP-04, OPP-05, OPP-07 and OPP-09 remain unknown until investigation. Effort never sets priority and implies no labor hours, schedule or costs.
