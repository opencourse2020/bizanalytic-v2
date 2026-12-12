# Interpretation output · interpretation-1

Owner-approved under P6A-C-FINAL. [Rendering and schema](../../apps/interpretation/claims.py) use one contract for external, fake and deterministic results.

The private persisted evidence contains output, projection, private, origin, reason, plan, usage and validation. origin is fallback, fake or openai. Show the origin and reason to the reader. The external response consists only of version plus a decision for each section. Each decision has focus, lens and retain_limits. The backend supplies the section-specific focus options. Lens is investigate or validate. Retain_limits must equal all. Use absent only for an empty eligible focus list.

| Section | Interpretation scope |
|---|---|
| executive | Gross, coverage, exclusions and cited management checks across categories |
| financial | Efficiency, composition, separate adjustments, invoice checks and available period changes |
| carrier | Shipment concentration, label identification and observed carrier comparisons |
| lane | Directional exposure, mix and matching limitations |
| service | Completion, compatible delivery pairs, clock and status limitations |
| prescriptive | Feasibility, solver outcome, signed case comparisons, commitments and validation |
| opportunity | Approved order, overlap, strength, classifications and rule actions |
| actions | Responsible functional role, immediate investigation and prerequisites for subsequent evaluation |

Each supported section has a focus reference, ordered references to factual observations, interpretation, conditional hypothesis, recommendation, validation, generic role, limitations and cited investigations. Resolve all values from projection.facts using ref. Empty optional sections carry no_selected_evidence, an empty reference list and an explicit limitation. An empty opportunity register has a distinct count of zero.

P6B must reauthorize the exact completed snapshot and entitlement before assembly. Use the same references, signed values, evidence versions, priorities and interpretation origin for web and PDF. Preserve case proof, limitations, missing data, omission counts and adjustment separation. Keep private mappings internal. A deterministic interpretation remains valid when provider access fails. Any changed rendering semantics require version review.
