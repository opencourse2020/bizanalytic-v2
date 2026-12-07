# Release scope and backlog

Proposed for owner review. **Must** defines the minimum commercially usable launch. Conditional metrics remain available only when their data qualifies. **Should** follows the minimum where justified by pilot evidence. **Could** requires a later decision. The [requirements catalog](FUNCTIONAL_REQUIREMENTS.csv) gives detailed acceptance. The [owner register](OWNER_DECISIONS.md) records launch and architecture gates.

## MUST HAVE

| Requirement | Why the release would be incomplete |
|---|---|
| FR-PUB-001 · Offer pages | Buyers need to distinguish software from the two advisory services. |
| FR-PUB-002 · Pricing and policies | Customers need to know the offer, evidence rules and terms before sharing data or buying. |
| FR-PUB-003 · Samples and contact | Prospects need a way to assess value without uploading a private file and a way to ask for help. |
| FR-AUTH-001 · Registration and authentication | Private uploads and reports require verified, recoverable identities. |
| FR-AUTH-002 · Recovery and settings | A lost password or incorrect profile must have a safe recovery path. |
| FR-ORG-001 · Private workspace | Customers cannot entrust private freight and billing records to an unscoped platform. |
| FR-DATA-001 · CSV intake and history | The service needs a supported intake and a way to find the accepted dataset later. |
| FR-DATA-002 · Detection and mapping | Customer files use different headers and field conventions. Unchecked guesses change results. |
| FR-DATA-003 · Validation and readiness | Customers need to know which rows and calculations count before relying on a report. |
| FR-ANA-001 · Spend and cost rates | Reconciled spend and cost measures are the basic procurement value. |
| FR-ANA-002 · Carrier, lane and delivery analysis | Customers need comparable carrier, lane and service evidence to interpret costs. |
| FR-ANA-003 · Charge components and screening | Charge breakdowns and review flags turn spend totals into concrete next checks when inputs qualify. |
| FR-OPP-001 · Opportunity list | Reviewable next actions distinguish a decision product from a dashboard. |
| FR-OPP-002 · Financial estimate | Commercially useful deeper analysis needs a credible estimate when sufficient financial evidence exists. |
| FR-REP-001 · Free web diagnostic | The customer needs to see real value and coverage before purchase. |
| FR-REP-002 · Advanced web report | A paid customer needs the additional detail and evidence that the offer promises. |
| FR-REP-003 · Dashboard and history | Customers need to resume work after delays and find a retainable record of their results. |
| FR-BILL-001 · Free entitlement | The free offer needs clear, consistent eligibility and usage for fair acquisition. |
| FR-BILL-002 · One-time purchase and billing history | A paid report needs verified access, receipts and reversal handling. |
| FR-CON-001 · Service-specific inquiries | Each advisory offering needs an accessible conversion and inquiry path. |
| FR-CON-002 · Lead qualification | Prospects need accountable follow-up after submission. |
| FR-ADMIN-001 · Customer and billing support | Staff need an auditable way to correct failed access and reconcile money. |
| FR-ADMIN-002 · Dataset, report and operations monitoring | Staff need to detect and resolve failures that customers cannot repair. |
| FR-NOT-001 · Transactional notifications | Customers need identity and transactional updates when events happen outside the current screen. |

Basic unit conversion uses confirmed units where supported. Require declared currency and group or reject incompatible rows under the approved contract. Use consistent directed locations and retain source labels. Detailed geocoding and normalization can follow. The interactive web report provides accessible navigation, filters or drill-down where applicable.

## SHOULD HAVE

| Work | Dependency or trigger |
|---|---|
| FR-PUB-004 · About and blog | Approved copy and an editorial owner. Basic business credibility still belongs on launch pages. |
| FR-DATA-004 · Excel and deeper entity normalization | Confirm enough pilot exports cannot be handled through CSV. Apply the same validation and evidence policies. |
| FR-ANA-004 · Comparable period analysis and dispersion | Repeat dataset demand, stable definitions and comparable populations. |
| FR-OPT-001 · Carrier allocation and cost/service alternatives | Comparable costs, binding constraints and enough operational evidence. |
| FR-AI-001 · Optional evidence-grounded interpretation | Stable deterministic facts, approved provider/data budget and verified fallback. |
| FR-REP-004 · PDF | Verified demand, stable content and consistent access and rendering. |
| FR-BILL-003 · Subscriptions and recurring entitlement | Repeat paid use and owner-approved plan lifecycle. One-time launch remains usable independently. |

## COULD HAVE

FR-ORG-002 team roles after verified collaboration needs. FR-ANA-005 structured process control, disaggregated fleet measures and cost-driver analysis after supportable operating data. FR-OPP-003 formal execution and realized-savings tracking when customers demonstrate recurring usage. One-factor sensitivity in advisory can precede automated scenario tooling.

## OUT OF SCOPE for initial release

Third-party data connectors, multi-grain joins for invoice lines or trips, foreign-exchange normalization, published fleet grades, broad external benchmarks, operational dispatch, automated dispute submission, carrier and broker profit profiles, parcel self-service, automated consulting proposals, forecasts and autonomous agent actions. Keep custom analyses inside scoped advisory work if evidence permits.

## Sequence and release gates

| Sequence | Demonstrable outcome |
|---|---|
| P2–P4 · Foundation, design and account scope | Owner approves P1 scope and boundaries first. Define shared contracts, then prototype and implement ownership, verified accounts and private access. |
| P5 · Intake and deterministic evidence | A supported CSV reaches eligible measures and evidence-linked candidates. Test independent values, sparse groups and invalid inputs. |
| P6 · Reports and interpretation | Deliver diagnostic and advanced views against the same results. Any AI enhancement is gated by evidence validation and fallback. |
| P7–P8 · Integrated experience and commerce | Private history and next actions work end to end. Verify payment and entitlement handling in test mode and lead follow-up for both services. |
| P9–P10 · Release quality and safe pilot | Pass acceptance scenarios in an isolated environment. Use pilot evidence to set operating budgets, usage targets and incremental priorities. |
| P11 · Authorized production continuity | Rehearse migration, reconciliation and rollback under separate approval. |
