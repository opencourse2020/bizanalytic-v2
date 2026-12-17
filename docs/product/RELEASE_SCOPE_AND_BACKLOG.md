# Release scope and backlog

Owner-approved launch scope from P1-S-FINAL. Conditional metrics require eligible data. **Should** identifies valuable follow-on capabilities outside the minimum release. **Could** requires a later product decision. [Requirements catalog](FUNCTIONAL_REQUIREMENTS.csv) · [Owner approvals](OWNER_DECISIONS.md)

## MUST HAVE

| Requirement | Why the release would be incomplete |
|---|---|
| FR-PUB-001 · Offer pages | Buyers need to distinguish software from the two advisory services. |
| FR-PUB-002 · Pricing and policies | Customers need to know the offer, evidence rules and terms before sharing data or buying. |
| FR-PUB-003 · Samples and contact | Prospects need a way to assess value without uploading a private file and a way to ask for help. |
| FR-PUB-004 · Basic About and blog | Prospects need a way to assess who provides the service and find relevant educational content. |
| FR-AUTH-001 · Registration and authentication | Private uploads and reports require verified, recoverable identities. |
| FR-AUTH-002 · Recovery and settings | A lost password or incorrect profile must have a safe recovery path. |
| FR-ORG-001 · Private workspace | Customers cannot entrust private freight and billing records to an unscoped platform. |
| FR-DATA-001 · Private CSV/XLSX intake and history | Customers need both approved file formats and a way to return to accepted versions. |
| FR-DATA-002 · Detection and mapping | Customer files use different headers and field conventions. Unchecked guesses change results. |
| FR-DATA-003 · Validation and readiness | Customers need understandable exclusions, normalized units and an explanation of which analyses their data supports. |
| FR-DATA-004 · XLSX worksheet intake | Customers with a straightforward workbook must be able to select a worksheet and reach the same mapping and validation as CSV users. |
| FR-ANA-001 · Spend and cost rates | Reconciled spend and cost measures are the basic procurement value. |
| FR-ANA-002 · Carrier, lane and delivery analysis | Customers need comparable carrier, lane and service evidence to interpret costs. |
| FR-ANA-003 · Charge components and screening | Charge breakdowns and review flags turn spend totals into concrete next checks when inputs qualify. |
| FR-OPP-001 · Evidence-based opportunity register | Reviewable next actions distinguish a decision product from a dashboard. |
| FR-OPP-002 · Financial estimate | Commercially useful deeper analysis needs a credible estimate when sufficient financial evidence exists. |
| FR-REP-001 · Free web diagnostic | The customer needs to see real value and coverage before purchase. |
| FR-REP-002 · Advanced web report | A paid customer needs the additional detail and evidence that the offer promises. |
| FR-REP-003 · Dashboard and history | Customers need to resume work after delays and find a retainable record of their results. |
| FR-REP-004 · Professional advanced PDF | Paying customers need a reliable document for sharing and decision review. |
| FR-AI-001 · Evidence-grounded advanced interpretation | The advanced report includes an explanation grounded in validated evidence. Its facts stay accessible if the AI step fails. |
| FR-BILL-001 · Free entitlement | The free offer needs clear, consistent eligibility and usage for fair acquisition. |
| FR-BILL-002 · One-time purchase and billing history | A paid report needs verified access, receipts and reversal handling. |
| FR-CON-001 · Service-specific inquiries | Each advisory offering needs an accessible conversion and inquiry path. |
| FR-CON-002 · Lead qualification | Prospects need accountable follow-up after submission. |
| FR-ADMIN-001 · Customer and billing support | Staff need an auditable way to correct failed access and reconcile money. |
| FR-ADMIN-002 · Dataset, report and operations monitoring | Staff need to detect and resolve failures that customers cannot repair. |
| FR-NOT-001 · Transactional notifications | Customers need identity and transactional updates when events happen outside the current screen. |

Normalize supported units using confirmed input units and require one declared currency per dataset. USD is the proposed initial commercial and analytical focus. Use consistent directed locations and retain source labels. The interactive web report provides accessible navigation and drill-down.

## SHOULD HAVE

| Work | Dependency or trigger |
|---|---|
| FR-ANA-004 · Comparable period analysis and basic dispersion | Repeat dataset demand, stable definitions and comparable populations. |
| FR-OPT-001 · Carrier allocation and cost/service alternatives | High priority when comparable costs, binding constraints and sufficient operational evidence are available. |

## COULD HAVE

FR-ORG-002 team memberships can follow demonstrated collaboration needs. Preserve workspace ownership and a future membership boundary. Team invitations and complex roles are outside launch.

## OUT OF SCOPE for initial release

FR-BILL-003 subscriptions, FR-ANA-005 advanced statistical and fleet/driver analysis, and FR-OPP-003 execution and realized-savings tracking are deferred. Exclude carrier profitability profiles, forecasting, complex workbooks, foreign-exchange conversion, multi-currency aggregation, multi-grain input, parcel self-service, automated proposals and dispatch. Preserve extension points for future membership and recurring entitlements.

## Sequence and release gates

| Sequence | Demonstrable outcome |
|---|---|
| P2–P4 · Foundation, design and account scope | Complete Git integration and create the implementation branch before P2 starts. Define shared contracts, then prototype and implement single-owner workspaces and private access. |
| P5 · Intake and deterministic evidence | Supported CSV and straightforward XLSX reach common mapping, unit normalization, validation and capability eligibility. Test independent values and invalid inputs. |
| P6 · Reports and interpretation | Deliver free diagnostics and advanced web and PDF reports from shared facts. Validate grounded advanced AI interpretation and its deterministic fallback. |
| P7–P8 · Integrated experience and commerce | Private history and next actions work end to end. Verify payment and entitlement handling in test mode and lead follow-up for both services. |
| P9–P10 · Release quality and safe pilot | Pass acceptance scenarios in an isolated environment. Use pilot evidence to set operating budgets, usage targets and incremental priorities. |
| P11 · Authorized production continuity | Rehearse migration, reconciliation and rollback under separate approval. |

## Release dependencies recorded at P7C closeout

P7D owns styling for the version-specific analysis confirmation page. P8C owns presentation of the commercial offer response. P9 retains H04 choice labels and H07 capability names. P9/P10 cover capacity, proxy-generated 413 responses, accessibility audits and screen-reader verification. Pending validation offers manual refresh after the 60-second polling window because stale retry eligibility starts at 120 seconds. [P7C closeout](../architecture/P7C_CLOSEOUT_REPORT.md)
