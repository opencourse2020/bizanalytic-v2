# Opportunity evidence · opportunity-evidence-1

Owner-approved under P5D-C-FINAL. Producer [opportunities-1](../../apps/opportunities/services.py). See [rules-1](OPPORTUNITY_RULE_REGISTRY.md) and [priorities](OPPORTUNITY_PRIORITIZATION_SPECIFICATION.md).

## Private record

Generation belongs to a workspace, actor and completed analysis. A unique SHA-256 of canonical sorted compact JSON pins identifies equivalent requests. The signature is computed before adding itself. Pinned fields include the following.

- context carries workspace, dataset, version ID and number, source digest, mapping hash, eligible population counts, confirmed options, source signature, shipment-v1, metrics-1, evidence-1 and P5B parameters.
- analysis names the analytical run. executions lists selected P5C IDs and signatures in ID order with allocation-1, scenario-1 and optimization-1. A scenario reference adds the zero-based case index, with zero for base.
- engine, registry, policy, limits and costs freeze P5D inputs. Authorization and pin equality are rechecked on execution and before publication. A changed request requires a fresh submission.

Completed evidence contains schema, pins, outcomes by rule, count, by_priority, findings in priority order, scenario_assessments, financial_basis, adjustments and aggregate. A missing priority bucket means no findings in it. JSON stores decimal values as exact strings. Parse with decimal arithmetic. Use null for unavailable quantities. Never impute them. Historical period endpoints are ISO dates or a pair of compared YYYY-MM months. Models use their own ISO planning dates.

Each finding contains id, rule, version, title, category, scope, condition, significance, references, scenario, metrics, values, currency, period, coverage, strength, financial, amount_basis, assumptions, limitations, action, validation, validation_status, effort, impact, priority, explanation, overlap and initial status. Its ID hashes request signature, rule and version, scope, period, scenario and sorted-population digest. Resolve actions against the referenced finding and required validation. Coverage gives historical eligible and accepted counts and fraction or modeled demand, cohort count and selected historical coverage. The anomaly values retain individual method records. For model results preserve proof, level, feasibility, limitations and signed comparison. Reviews overlay new, reviewed or dismissed without altering evidence or proving implementation.

## Financial semantics

| classification | Supported amount |
|---|---|
| observed_exposure | Distinct observed accessorials in covered rows. Recoverability unknown. |
| descriptive_difference | Historical mean spread or monthly change. Read amount_basis as per_shipment or observed_total. |
| conditional_reduction | Positive feasible baseline minus verified modeled cost. Scenario total only. Net unknown. |
| conditional_net | Positive difference less documented complete implementation and transition costs for that scenario. Scenario total only. |
| unquantified | Null claim amount. Underlying observations and signed differences can still exist. |

Cost support is optional and internal. Django OPPORTUNITY_COSTS maps `<scenario signature>:<case index>` to an object with nonblank reference, complete true, matching currency, matching period array [start, end] and nonnegative decimal amount string below 10^18 with at most six fractional places. Only supply independently documented total costs, including evidence for explicit zero. A mismatched record fails processing. A missing record leaves net unestablished. Preserve signed net in assessment values even if zero or adverse. Financial.net holds only a positive supported benefit. Gross observed charges exclude negative adjustments. Show each negative count and signed value separately, since categories may overlap. Never infer net expenditure, recovery, annualized or realized savings.

## Overlap and bounds

An identical finding ID is suppressed. At generation, compare every pair and store symmetric lists of finding IDs by relationship. For history use source-row sets within the immutable version. Proper subsets are nested, other intersections overlapping and disjoint populations independent only at observation level. This catches shared carrier, lane, month, component and charge exposure even across different rule families. The same modeled case overlaps. Different cases with common cohort keys and equal periods are mutually exclusive. Model versus history, unmatched scenarios and uncertain intersections stay unknown. Only population digests persist alongside rule-specific evidence. No cross-run reconciliation is attempted. The portfolio aggregate always has null amount and a reason. Disjoint observations cannot prove additive benefits.

Process at most 20,000 accepted rows, four executions, 250 unique findings and 8,000,000 bytes of compact ASCII JSON. Exceeding a cap rejects the request or fails the whole generation. No partial universe is published. Presentation pages have 20 items.

## Downstream boundary

P6A may consume only the [allowlisted projection](../../apps/opportunities/evidence.py) after approval and authorization. It includes schema, counts, financial basis, adjustment aggregates, unavailable portfolio total, finding IDs, rules, metrics, approved scalar facts, financial classifications and units, periods, strength, priority, actions, validation, limitations, coverage and overlap. Treat finding IDs as opaque citations. Keep pins, scenario signatures, raw labels, row references, actor IDs, assumptions, cost references and provenance private. Never serialize the private record to a provider. Unknown schemas fail closed. No provider is called here.

P6B must resolve the same authorized immutable generation and retain the same findings and caveats. Neither consumer may strengthen claims, infer causality, sum scenarios, change proof or priority, clear validation, or treat a review as execution. Missing projection facts must remain unavailable. No P6 implementation or access approval is implied.

## Private optimization reference resolution · P5D

For OPP-03 and OPP-08, finding.scenario and finding.references.scenario identify the same {execution, signature, index}. Look up the exact execution and signature in pins.executions for model, input and schema. The signature identifies the immutable P5C Scenario. The zero-based index addresses execution.evidence.results[index], with base first. Find the corresponding scenario_assessments entry by the full reference, since different executions can have the same case index.

The worker verifies the execution's constraint_version against allocation-1 and both signature and input_reference against the selected Scenario signature. Pinned context, evidence pins and ordered cases must agree with the authorized source. Never resolve through chronological ordering. Preserve values.level, values.proof, values.baseline_feasible, case and base assumptions, limitations, financial.classification and amount_basis. Keep signed differences and baseline violations with the assessment. A trade-off remains unquantified even if the related allocation has a positive conditional amount. Reviews and later executions cannot change these associations.

This private join supports [approved future P7D navigation](OPPORTUNITY_INTERFACE_CONTRACT.md). The external projection continues to omit execution IDs, scenario signatures and free-text assumptions.
