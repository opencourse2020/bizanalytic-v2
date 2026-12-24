# P7D immutable report presentation

New reports retain `report-1` and pin presentation revision 4 and `presentation-1`. Both renderers consume the `presentation` property in the same PostgreSQL report document. Advanced reports additionally pin `pdf-2`. Diagnostic reports have no PDF. The projection is assembled within the existing one-megabyte document budget, then written with the report identity, evidence pins and document in the existing atomic seal. Report retrieval checks ownership, entitlement where applicable, the exact source pins, signature and permitted version combination. Existing database guards cover the whole document.

## Consumer fields

| Property | Meaning |
|---|---|
| `document.presentation.version` | `presentation-1`. Absence on earlier revisions selects their existing sections and renderer. |
| `kpis[]` | Ordered accepted shipments, gross observed charges, financial coverage, average eligible cost per shipment, weighted cost per mile, and on-time delivery rate. Registry IDs respectively are `shipment_count`, `gross_charges`, `financial_coverage`, `cost_per_shipment`, `cost_per_mile` and `on_time_rate`. |
| `comparisons.carrier`, `comparisons.lane` | Caption, columns, rows, shown, available, omitted and note. The existing authorized rank selection supplies the rows. Diagnostic has at most three per dimension, advanced at most ten. Directional labels retain origin and destination order. |
| `rows[].cells[]` | The row's gross, eligible cost per shipment, shipment count and shipment share, in the same order as the column identifiers. Each cell retains its own coverage and limitations. |
| `series` | Advanced only. Keys are `monthly_gross`, `monthly_cost_per_shipment`, `monthly_shipment_count` and `monthly_on_time_rate`. Source is the existing last twelve within-version monthly comparisons selected for the report. Duplicate endpoints represent a single month. |
| `opportunities[]` | Advanced only. Up to the first twelve selected findings in the approved order, each with its financial classification, amount basis (unit), currency, priority, coverage, conditions, assumptions, limitations, overlap counts and report-local evidence target. Detailed actions remain in the sealed opportunity section. No portfolio sum is supported. |
| `references` | Map of this document's evidence target IDs to their entry titles. Each citation in the existing narrative has its original label and target plus the target title. A target must resolve within this report. |
| `document.sections[].id,type` | Stable section anchor and semantic role present on revision 4. Roles include scope, summary, analysis, opportunities, interpretation, action_plan and appendix. Preserve the eight interpretation sections. |

A KPI or comparison cell has `metric`, `label`, `value`, `unit`, `currency`, `display`, `status`, `status_label`, `ref`, `numerator`, `denominator`, `coverage`, `eligible`, `accepted`, `excluded`, `coverage_display` and `limitations`. Excluded means ineligible within that measure's accepted cohort. Raw values are exact decimal strings, integers or null. Counts can be zero. The eligibility fraction and the metric's denominator have separate meanings. Use the supplied display and preserve the unit, population, limitations and currency. Financial coverage uses the existing financial count and accepted population. On-time rate uses compatible delivery pairs. Gross charges exclude negative financial adjustments.

For example, a synthetic available gross charge of `"250.5000"` USD can have `display="$250.50"`, `ref="analytics-gross_charges"`, `eligible=3` and `accepted=3`. These are presentation fields of one stored fact. Computing another financial value from the display text would lose precision.

## Availability and charts

An available zero has an exact value of zero. Missing series observations have null value and status `missing`. An unquantified monetary finding is `unavailable`. The registry's `insufficient_data`, `not_applicable` and `partial` remain distinct. Preserve source limitations on insufficient coverage and partial declared months. Series gaps carry the month endpoints, reason, status and a report-local reference. Show a table or an explicit unavailable state when there are no comparable observations.

Each chart point supplies its label, exact value, display, unit, currency, coverage, limitations, reference and status. A plottable point also supplies `scale`. Both `scale` and the series' `zero_scale` are integer positions on the same zero-inclusive axis from 0 to 100. They use exact rational arithmetic before rounding the final graphics coordinate. A bar extends between those two coordinates. Show the supplied value even when a very small nonzero observation shares the zero coordinate. Consumers unable to represent signed coordinates should show the table. Keep gaps explicit and use no interpolation.

## Historical and commercial behavior

Reports sealed before revision 4 carry no projection. Preserve unnumbered, revision-2 and revision-3 documents, including advanced `pdf-1` snapshots. Retrieval revalidates the pinned source identities and expected historical presentation/renderer combination. It never creates a projection, queries newer evidence, consumes an allowance, or creates an order. The approved static public JSON/PDF pair and its download adapter retain their accepted identities.

The report-generation access policy, P8A order and diagnostic-use associations, and P8B consent checks remain authoritative. Charts, comparison rows and citations grant no independent access to another report, source run, opportunity or scenario.

