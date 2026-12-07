# V2 conceptual data requirements

Essential means needed for the relevant capability at launch, subject to approved scope. A report can remain available with limited analyses where eligible. This inventory describes business information and relationships.

| Concept | Essential information | Optional or advanced information and quality rule |
|---|---|---|
| Users | Owned identity, verification, status, privacy request and contact preferences | Display name and locale. Verify authority for changes. |
| Organizations | Customer boundary and owner when team scope is approved | Billing entity, sites and divisions. Every private object has one accountable customer scope. |
| Memberships | User, scoped role, invite and access state when teams are approved | Role expiry and delegated approval. Revocation affects file and report access. |
| Datasets | Scope, source, period, grain, mapping/version, retention, provenance, row identity and validation outcomes | Source system and mapping profiles. Keep corrections explainable and file immutable by analysis. |
| Shipments | Declared grain, stable scoped key, dates, status, location pair and fields required for chosen metrics | Mode, equipment, distance/weight basis, planned and actual clocks, revenue, physical fuel, charge lines, tender and vehicle events. Separate reference from measurement. |
| Carriers | Scoped reference, source label and identity confidence | Contracts, modes, equipment, service, rate tiers and capacity. Review ambiguous aliases. |
| Lanes | Directed origin and destination with consistent geographical precision | Mode, service and equipment segmentation, ordered movement and empty mileage. |
| Analytical results | Dataset/run version, method, population, denominator, units, counts, coverage, facts and limitations | Confidence intervals, benchmark source and period. Require reproducible values and null semantics. |
| Optimization scenarios | Matched baseline, eligible demand, constraints, scenario version, solver outcome, feasibility evidence and effects | Contracts, capacity schedules, risk and switching cost. Distinguish modeled and executable results. |
| Reports | Audience, scope, source versions, type, state, entitled access and evidence-backed sections | Export, shared access expiry, narrative source and review. Store report state with failures and audit access. |
| Financial opportunities | Evidence, affected scope, baseline, action, period, confidence, source, owner and state | Feasible counterfactual, gross/net, costs, overlap, realized amounts. Unknown value stays unknown. |
| Subscriptions | Customer, offer/entitlement version, status, period, units allowed and usage | Provider reference, add-ons and history. Keep reversals and grants explainable. |
| Payments | Payment reference, currency and amount, status, event identity and reconciliation | Refund and receipt references. Store only business references needed for reconciliation. |
| Consulting leads | Service, consent, verified contact, origin, stage, staff owner and next action | Supporting data, budget and attribution. Limit intake to approved private channels. |
| Notifications | Recipient and scope, event, channel, status and delivery time | Preference, retry and expiry. Avoid duplicate messages and restricted content. |

**Contract decisions for P1.** Specify supported file formats and input grain, key namespaces, exact versus conflicting duplicates, ambiguous mappings, partial acceptance and retention. Declare ISO currency, units, direction of travel, date precision and timezone. Distinguish operational status from timeliness, quoted from actual rate, and base from all-in. Validate numerator and denominator on the same eligible rows, report missingness and guard invalid denominators. Treat identifiers such as postal codes as text and document conversions. [Draft contract](../proposals/PROPOSED_V2_DATA_CONTRACT.md) · [WP1 quality review](../WP1_QUALITY_REVIEW.md)

**Inputs to acquire for advanced use.** WP1 and WP2 did not establish reliable availability of effective rate cards, tender commitments, actual available capacity, promise/actual pairs, landed charge reconciliation, revenue and avoidable costs, vehicle movement and gallons, or verified credit and realized savings records. Capture these selectively. Missing inputs suppress their dependent claim and leave independent measures available. [WP2 correctness](../06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md) · [Allocation validation](../08_OPTIMIZATION_VALIDATION.md)
