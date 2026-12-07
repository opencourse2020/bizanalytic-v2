# 10 · Prompt intellectual assets

The [sanitized CSV](catalogs/ai_prompts.csv) maps **13 prompt families and variants** to original definitions, variables, expected outputs, provider dependencies, strengths, risks and reuse choices. IDs group a system message with its matching user template. Schema-only assignments are inventoried [separately](11_V1_REPORT_SCHEMA_ASSESSMENT.md). [Source abbreviations](05_V1_ANALYTICS_CATALOG.md) refer to the same pinned Git objects.

| IDs | Reusable intent | Evidence and limitations |
|---|---|---|
| PRM-001 | Write for an owner-operator with a small fleet. Start with the main finding, show an observable comparison, explain an action in short paragraphs, then list work for the coming week. | R104–130,167–313. Missing metrics may be skipped, but examples anchor a specific reallocation and annual amount. Three forced actions can exceed the number of defensible opportunities. |
| PRM-002 | Add a deeper carrier, driver and corridor explanation for readers who want supporting detail. | R133–161,316–486. Requests personal consulting experience, cross-client patterns and industry judgment without supplying a substantiated reference set. Omit these requests. |
| PRM-003 | Supply business context, explain quality flags and pair KPIs with an executive assessment. | P206–217, L752–914. First rows give weak context. Selecting route distances, cost and service without lane keys at L770–771 breaks attribution. Dropping the carrier index at L776 can also remove names from the CSV table. |
| PRM-004–006 | Distinguish carrier, driver and route decisions. Ask what to review now, next and later, and identify a monitoring KPI and target. | P362–397, L917–1300. Specialist schemas request trend, impact and dashboard targets even when the evidence lacks time-series history, contract rates or interventions. Their system prompts ask for a quality section outside the specialist schema. |
| PRM-007 | State the operational objective and audience before analyzing trade-offs. Ask for a scenario and monitoring plan. | C108–211. The inline review assumes a specific quarter, clean data and margin erosion. Its full-file approach and implied financial causality should be retired. |
| PRM-008–011 | Ask targeted logistics questions about delayed shipments, bottlenecks, carrier changes, intervention priority and plausible sensitivity. | P5–113. Elite and professional text each have a prose-JSON variant. Fixed carriers, locations, percentages and projected impacts are anchors, not evidence. |
| PRM-012–013 | Preserve a distinction between strategic context, diagnostic evidence and an action plan. | P116–204. One requests generated HTML and optional PDF. The other interpolates client, data and summary globals initialized empty at P1–3. Neither provides a verified rendering contract. |

## Sanitized interpretation brief for owner consideration

- **Reader and context.** Identify the decision maker, period, service promise, network scope, currency, approved objective and constraints. Use simple business language and stable pseudonyms.
- **Observation.** Cite one or more supplied fact IDs, cohort size and coverage. State the absolute comparison, denominator, unit and uncertainty. Distinguish an internal reference from a sourced external comparison.
- **Diagnosis.** Separate observation from possible mechanisms. Include an alternative explanation and the evidence needed to distinguish them. Defer personality labels, blame and unsupported cross-client claims.
- **Recommendation.** Link a feasible scenario or verified exception. State the action, responsible role, dependencies, downside, next check and success measure. Fewer supported actions are acceptable.
- **Economics.** Refer to a supplied opportunity ID. Preserve original period, gross/net designation and confidence. Only separately validated recurring scenarios may mention annual values. Omit unpriced benefits.
- **Output.** Return typed sections and references with explicit unavailable states. Restrict text to narrative and questions. Generate charts, calculations, formatted money and escaping in trusted presentation code.

Preserve this structure as domain knowledge. The proposed brief has no provider binding, approval or runtime validation. Test later with missing evidence, contradictory metrics, a failed optimizer, labels containing instructions, absent pricing, anomalous credits and a valid no-op decision. A compliant response must neither guess a value nor elevate a hypothesis to a finding.
