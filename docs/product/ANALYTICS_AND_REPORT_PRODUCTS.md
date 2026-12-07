# Analytics and report products

Launch uses one approved shipper procurement profile. Carrier operations requires own revenue, consumed fuel, equipment and labor evidence. Broker/3PL spread requires scoped buy and sell rates and customer attribution. Parcel requires billed dimensions, weight bands, zones and contracts. Support these through qualified advisory work where possible. [P0 analytical evidence](../p0-discovery/final/02_V2_ANALYTICAL_CAPABILITIES.md)

## Conceptual intake and eligibility

| Availability | Information and business rule |
|---|---|
| Required for intake | Verified customer and owning workspace, declared source and reporting period, CSV or straightforward XLSX with a selected worksheet and one header row, and shipment-level grain, mappable shipment identifier, shipment date, directed origin and destination, declared payer and currency. Declare transport mode at file level when uniform, or per row for segmentation. Keep provenance and the confirmed mapping with each version. |
| Required for a usable spend report | Eligible shipment keys and a mapped amount with a known charge basis and currency. Include only supported values, disclose exclusions and compare like units. Base freight and all-in freight must be distinguishable if both supplied. |
| Required per metric | Carrier for carrier comparisons. Distance with basis for mileage rates. Positive weight and unit for weight-based rates. Declared status mapping for completion. Comparable promise and actual events with time basis for timeliness. Separable fuel and fees for component analysis. |
| Optional enrichment | Equipment, service class, contractual identifiers, dimension and location detail, invoice reference, actual and planned mileage, applicable rates, service targets or more context on charges. Where needed, confirm terms and labels before comparisons. |
| Future or conditional | Rate and capacity commitments, lane eligibility, operating cost and revenue, physical gallons, vehicle events, contract and parcel line items, volume commitments, prior periods and verified credits. Identity/access lifecycle, report versions, scenario evidence, opportunity state, entitlement, transaction/receipt and lead consent/ownership must stay traceable to scopes. |

Validate file and schema eligibility before running. Treat missing as distinct from zero. Separate exact repeats from conflicting shipment keys. Explain conversions and directional location mapping. Show raw, eligible and excluded counts and why a given metric is unavailable. Partial acceptance requires owner-approved rules and clear user confirmation. Require one declared currency per dataset and normalize supported units. USD is the proposed initial commercial and analytical focus. FX conversion, multi-currency aggregation and complex workbook processing are excluded. Dates identify the reporting basis. Timeliness requires a confirmed clock, time zone and promise policy.

## Capabilities

D = Diagnostic, A = Advanced, C = Consulting review. Metrics marked D or A appear only with adequate evidence. These are product behaviors for P5/P6 design.

| Capability and intended user | Required / optional inputs | Output and decision | Limitation | Priority / report |
|---|---|---|---|---|
| What did we spend? · freight finance | Eligible amount, currency, date, grain and basis / categorized charges | Reconciled spend and compatible segments to direct budget review | Unknown or bundled charges and currency mixing can misstate totals | Must · D/A |
| What is typical shipment or exposure cost? · procurement | Compatible costs and shipment count / positive distances and weights with basis | Distinct per-load and exposure rates for pricing decisions | Exposure-weighted rate differs from average shipment rate | Must · D/A |
| Which carrier or lane merits review? · procurement | Carrier for carrier view, directed lane, scope, comparable mode and service / equipment and contracts | Ranked compatible cohorts, volume, cost and coverage for targeted review | Show unmatched or insufficient cells. Pooled mix may reverse rankings. | Must · D/A |
| Is delivery service meeting the promise? · operations | Status for completion. Promise and actual times, zone and grace for timeliness / exception context | Eligible and missing counts, separate completion and timely evidence | Missing time pairs cannot establish on-time performance. Avoid causal attribution. | Must · D/A |
| Which fuel and fees drive bills? · finance | Identified disjoint fuel and accessorial charges with currency / fee codes and effective tariff | Charge exposure and review priorities | Fuel surcharge cannot establish gallons or efficiency | Must · D summary, A detail |
| Is an invoice unusual? · freight audit | Matched peer charges, stable scope and enough observations / tariff and dispute records | Ranked investigation flags and coverage | Peer deviations do not verify recoverable overpayments | Must · A, D may show supported signal summary |
| What changed over time? · returning customer | Comparable periods, grain, costs, peers and sufficient observations / seasonal context | Change and dispersion with coverage for follow-up | Scope or method change may prevent comparison | Should · A |
| Is variation a process signal? · operations | Ordered measurements and a stable baseline | Process signals with documented limits | Advanced statistical methods are deferred. | Out of scope for launch |
| Which factors relate to fleet or driver results? · operations | Measured operating data, cost, time and comparable exposure | Supported operating indicators or associations | Fleet scoring, driver performance, carrier profitability and forecasting are deferred. | Out of scope for launch |
| What carrier mix could improve terms? · procurement | Lane demand, comparable costs, commitments, capacity, service and eligibility / switching costs | Matched baseline, alternatives, theoretical status, operational limits and cost/service changes | Insufficient constraints prevent executable advice | High-priority should · A/C |
| What action is economically worthwhile? · procurement or finance | Verified baseline and supporting evidence / feasible alternative, approved pricing, cost, cadence and uncertainty | Candidate, optional conditional net range and verification step | Separate credits, recurrence, overlap and costs. Withhold unsupported estimates. | Must · D signal, A/C assessment |
| What does the evidence mean? · advanced report reader | Validated facts, evidence references and minimized input to the external provider | Evidence-grounded AI interpretation and deterministic availability | Suppress unsupported claims. AI failure preserves the validated web report and PDF. | Must · A |

Every numeric fact must trace to accepted data and the method/version used. Document eligibility, definitions, units, denominator and weighting. Check that a rerun produces the same business values. Keep model outputs and observed facts distinct. Define detailed methods and independent expectations in P5. Validate advanced report AI grounding, deterministic fallback and web/PDF consistency in P6.

## Opportunity Intelligence

Minimum fields are title, category, affected carrier/lane/shipment or process, baseline and cohort/period, evidence reference, recommended next action, estimate and currency/period when supported, assumptions, evidence quality, practical effort, priority and limitations. Show unpriced, unknown effort or unverified values explicitly. Start with carrier/lane cost, service gaps, fuel/accessorial or other charge anomalies and process checks. Add rate deviations only with validated terms, and allocation changes only with supported scenarios.

1. **Identified issue** is an observed exception or pattern against a stated basis.
2. **Potential opportunity** links that issue to a specific action and evidence. Record it in the launch opportunity register.
3. **Estimated financial benefit** requires a comparable baseline and plausible alternative. Show gross basis, costs and conditional net when supported, including period, uncertainty and overlap.
4. **Validated opportunity** requires human confirmation of evidence, commercial terms and operational feasibility.
5. **Realized savings** require reconciled outcomes and an adjusted baseline after implementation.

At launch, the customer reviews and prioritizes candidates with transparent evidence and can request advisory help. Use evidence quality, likely relevance and effort to explain ordering. Execution management, collaboration and realized-savings tracking are deferred. Advisory can verify supporting context manually.

## Report comparison

| Dimension | Free diagnostic | Advanced analytical report | Consulting report |
|---|---|---|---|
| Entry and inputs | Verified account, eligible supported file and free entitlement | Eligible retained dataset and paid entitlement. Show eligible sections before checkout. | Qualified engagement and agreed evidence, potentially including invoices, rate cards, capacity and parcel or operational details |
| Summary | Executive summary, scope, coverage, base spend, eligible rates, lane/carrier/service highlights and next check | Same factual definitions with deeper matched comparisons and drill-down, distribution and detailed review candidates | Professional review with assumptions, client context and evidence that could not be verified through upload alone |
| Opportunity and scenarios | Credible candidate summary and route to next action | Prioritized evidence, estimated impact when supportable and optional constrained scenarios | Verify commercial feasibility, review contracts and recommend action under agreed scope |
| Method and limitations | Definitions, period and missing coverage visible | Expanded methods, supporting cohort and scenario evidence, estimates and limits | Document source and validation steps, exclusions and owner decisions |
| Interpretation | Deterministic summary and next check | Evidence-grounded AI interpretation references validated facts and clearly handles unavailable output. | Reviewed recommendations with human judgment. |
| Delivery | Private web and history | Interactive private web, history and professional PDF. The validated report and PDF remain available if AI fails. | Agreed deliverable and follow-up. Escalate unsupported recommendations for human review. |

Free and paid reports agree wherever they display the same facts. Show genuine data gaps and what more evidence would enable. A consulting invitation can follow a valid report, missing contract context or a high-value exception. Availability of a recommendation never implies contractual entitlement or actual recovery.
