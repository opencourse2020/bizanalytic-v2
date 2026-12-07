# V2 functional knowledge base

These priorities are proposals for P1. **E** = Essential for V2 launch. **D** = Desirable for V2 launch. **F** = Future enhancement. **O** = Requires owner decision. Sources indicate where the need came from, including new V2 proposals.

Source key: [F1 · WP1 features](../01_V1_FEATURE_INVENTORY.md), [B1 · WP1 rules](../02_V1_BUSINESS_RULES.md), [W1 · WP1 workflows](../03_V1_WORKFLOWS.md), [Q1 · WP1 review](../WP1_QUALITY_REVIEW.md), [R2 · WP2 reports](../12_V1_REPORT_METHODOLOGY.md), [O2 · opportunity proposal](../proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md).

| Feature | Purpose and primary user | Input → output | Rule or acceptance concern | Priority / source |
|---|---|---|---|---|
| Homepage | Orient prospects | Visitor intent → route to product or audit | Show audiences and evidence-backed claims | E / F1 |
| LogiFlex product | Explain self-service value to operations and procurement | Problem and file examples → product and diagnostic CTA | Show data prerequisites | E / F1, R2 |
| Freight audit page | Qualify freight buyers | Network and spend concerns → sample or discovery request | Explain audit scope, evidence and confidentiality | E / W1 |
| E-commerce audit page | Qualify merchants | Parcel and fulfillment concerns → sample or discovery request | Explain parcel inputs separately | E / W1 |
| Pricing | Help buyers choose | Approved offers → comparable tiers and CTA | Show limits, renewal and fees accurately | E / B1 |
| Samples | Demonstrate output to prospects | Illustrative data → diagnostic, full or consulting sample | Clearly label illustrations and reconcile calculations | E / R2 |
| Blog | Bring relevant search traffic and educate prospects | Reviewed article → public content and relevant CTA | Named editorial owner and approved publication | D / F1 |
| Contact and leads | Route buyer inquiries to staff | Contact, service and consent → receipt and lead | Collect minimum data and apply abuse controls | E / W1 |
| Methodology and credibility | Help buyers judge claims | Approved definitions and evidence → public methods and limitations | Cite benchmarks and use permissioned examples | E / R2 |
| Registration and authentication | Let customers enter securely | Credentials and verification → authenticated session | Recovery and verification rules, safe failure states | E / F1 |
| Customer account | Manage contact and privacy | Profile preferences → scoped account settings | Verify sensitive changes and deletion authority | E / F1 |
| Organizations and roles | Support teams | Invitations and roles → shared scope | Owner chooses single-account or organization launch. Enforce object access in either case. | O / F1, Q1 |
| Dashboard | Resume work and see status | Scoped datasets, runs and reports → next actions | Distinguish processing, incomplete, failed and ready | E / W1 |
| Dataset management | Track data provenance | Uploads, versions and retention actions → dataset list and metadata | Private access, deliberate removal and impact on saved reports | E / W1, Q1 |
| File upload | Start intake | Supported file and declared scope → private receipt or rejection | Check type, size, contents and authorization | E / W1, Q1 |
| Mapping and validation | Prepare reliable inputs | Headers, mappings, units and profile → actionable errors and accepted cohort | Review ambiguous mappings and show exclusions | E / Q1 |
| Analysis execution | Compute eligible results | Accepted dataset version → status and evidence | Retry safely and suppress unsupported metrics | E / R2 |
| Report generation | Explain results and follow-up options | Valid results and entitlement → diagnostic or advanced report | Use one factual basis and warn about limited coverage | E / R2 |
| Report history | Retrieve or compare past runs | Authorized list, dates and versions → report detail | Audit access and respect underlying retention | E / W1, Q1 |
| Opportunity identification | Turn findings into actions | Exceptions and feasible scenarios → evidence-linked candidates | Distinguish candidate, approved estimate and realized benefit | E for candidate list / O2 |
| Opportunity tracking | Follow implementation and realization | Approved actions → outcome history | Adjust for mix and count each benefit once | D / O2 |
| Billing and subscriptions | Grant and manage paid access | Offer choice and verified payment state → entitlement, receipt and usage | Apply idempotent changes, reconcile failures and refunds | E for approved paid scope / B1 |
| Notifications | Clarify progress to customers | Verified identity, report or billing event → scoped status or message | Avoid private data in email and duplicate delivery | E for critical events / W1 |
| Customer administration | Support accounts safely | Authorized support request → audited account action | Least privilege and reason for staff access | E / F1, Q1 |
| Subscription administration | Resolve entitlement issues | Payment events and approved adjustment → reconciled ledger | Audit actor, reason, reversal and financial effect | E / B1 |
| Report monitoring | Resolve processing failures | Run status and redacted errors → investigation or retry | Observe retries and preserve version lineage | E / W1, R2 |
| Consulting lead management | Move inquiries to an owner | Verified request → assignment and follow-up | Consent, service-specific routing and private attachments | E / W1 |
| Configuration | Apply agreed changes | Approved rules → controlled configuration | Version policy and restrict staff roles | E for limited controls / B1 |
| Operational monitoring | Keep processing reliable | Job, storage and delivery health → alerts and triage | Redact content, surface stale jobs and audit access | E / F1, Q1 |
| Connected intake and intelligence | Reduce manual work | Approved external feed and mature evidence → integration or forecasts | Confirm demand and validation capacity first | F / V2 roadmap |

See the [commercial rules](03_V2_COMMERCIAL_AND_CUSTOMER_WORKFLOWS.md) and [scope decisions](08_OWNER_DECISIONS.md) before assigning requirements.
