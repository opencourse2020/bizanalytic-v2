# BizAnalytic V2 product requirements

**Owner-approved P1 baseline.** P1-S-FINAL resolves all 11 product decisions. P2 is authorized after Git integration and creation of the implementation branch. [Approved decisions](OWNER_DECISIONS.md)

## Vision and positioning

**Understand what you spend on freight, find service and billing problems, and decide what to investigate or change.** BizAnalytic brings self-service analysis and professional advisory under one brand. LogiFlex answers repeatable questions on supported shipment data. Freight Advisory verifies findings that require tariffs, commitments or operational context. E-commerce Advisory addresses parcel charges and fulfillment through a separate consulting intake. A free sample demonstrates what each offers before a prospect shares data. Keep both advisory pages and a shared lead process. Reserve parcel self-service for a later product decision.

P0 establishes prior routes for freight reports, pricing and advisory intake. It also establishes analytical and entitlement inconsistencies to avoid. Launch demand, willingness to pay, appropriate survey cohorts and usable customer file coverage are hypotheses. [Approved P0 evidence](../p0-discovery/final/P0_COMPLETION_REPORT.md)

## Buyers and jobs to be done

| Segment and decision maker | Operational problem and financial pain | Likely inputs to validate | Desired outcome and buying reason | Adoption barrier and offer |
|---|---|---|---|---|
| Shippers with recurring freight · transportation or procurement manager | Inconsistent lane rates and service, opaque fees and renewal negotiations | Shipment and invoice exports, carriers, lanes, service clocks and rate cards where available | Prioritize invoice or tender review with figures finance can reconcile | Fragmented files and sensitive pricing. **Primary LogiFlex and Freight Advisory segment.** |
| Freight carrier SMB · owner or fleet operations lead | Assignment and performance problems with fuel, labor and equipment costs | Dispatch and delivery events, revenue, planned/actual miles, fuel purchases and operating expense | Improve contribution and reliability by assignment | A shipper charge is carrier revenue. Operating cost, hours and empty mileage need independent evidence. Freight Advisory case by case. |
| Freight broker · operations or margin lead | Buy/sell spread and service commitments vary by load and customer | Buy and sell rates, carrier assignment, customer promise, fees and adjustments | Understand spread and risk before renewing terms or changing carriers | Commercial sensitivity, mixed allocation of fees and missing sell or buy amounts. Freight Advisory first. |
| Third-party logistics provider · account or network manager | Mixed-client performance, fragmented records and cross-account comparisons | Client-scoped shipment files, service terms, network movements and costs | Explain account performance and locate repeatable network improvements | Multiparty permissions, multiple cost perspectives and custom contracts. Freight Advisory where a properly scoped engagement is possible. |
| E-commerce merchant · fulfillment or finance lead | Parcel surcharges, dimensional billing and fulfillment trade-offs | Parcel invoices, package dimensions, zones, services and tariffs | Prioritize fee disputes or packaging/carrier changes | Packaging and contract evidence may span vendors. **Secondary advisory segment only.** |

An initial procurement buyer gives a clear cost perspective, a recurring decision and a tractable file grain. The trade-off is smaller launch coverage for fleets and intermediaries. Begin with one shipper-payer analytical profile. Gather pilot evidence before adding separate carrier operating, broker margin or parcel profiles.

## Value path

| Stage | Objective and platform function | Required information and output | Value, friction and release disposition |
|---|---|---|---|
| Upload | Get existing data into a usable scope with mapping and validation | Private verified account, supported file, grain, period, units and charge basis → accepted cohort and coverage | Low-effort proof of fit. Export quality and mapping are main friction. **Must.** |
| Understand | Reconcile spend and service | Eligible rows and context → evidence-linked metrics and exclusions | Reproducible baseline for operations and finance. Missing clocks or costs limit coverage. **Must.** |
| Identify | Find where to look | Comparable cohorts, charge data and flags → reviewable candidates | Triage effort. Sparse peers and price differences need review. **Must.** |
| Evaluate | Compare evidence and plausible actions before committing | Current results, alternatives and assumptions → matched comparison and optional supported estimate | Check the trade-off. Contract/capacity gaps limit prescriptive scenarios. **Must** for evidence comparison. **Should** for constrained modeling. |
| Recommend | Assign a next action | Evidence and confidence → concrete check, candidate action or advisory referral | Clear decision path with no implied recovery. **Must** for bounded recommendations. |
| Implement | Negotiate, dispute or change operations | Verified action and authority → human decision and execution | Commercial judgment, approval and operational risks. **Advisory-assisted.** |
| Measure | Determine whether outcomes improved | Compatible periods and verified costs or credits → comparison or realized outcome | Distinguish mix change from effect. **Should** for period comparison. Realized tracking deferred. |

## Launch scope and requirements

Launch includes public offer, methodology, policy and sample pages, basic About and blog, verified single-owner workspaces, private shipment-level CSV and XLSX intake, reproducible shipper metrics, free and one-time paid web reports, evidence-grounded AI interpretation and professional PDF for advanced reports, a basic opportunity register, and two advisory intake paths. Constrained carrier allocation is a high-priority, data-dependent should-have. Subscriptions and team access are deferred. [Scope and backlog](RELEASE_SCOPE_AND_BACKLOG.md) · [Functional requirements catalog](FUNCTIONAL_REQUIREMENTS.csv) · [Core journeys](USER_JOURNEYS.md)

## Nonfunctional requirements

| Area | Product requirement and release evidence |
|---|---|
| Security and customer isolation | Verify identity and permissions at each dataset, report, download and staff action. Test cross-owner access, role revocation and private file handling. Treat uploads and rendered content as untrusted. |
| Privacy and retention | Collect purpose-limited information, scope business records to the workspace and support configurable retention and deletion. Apply approved policy to uploads, results and recovery copies. Minimize data sent to external AI providers. Exact retention periods and legal terms are deferred. |
| Authentication | Verification, recovery, session termination and access denials must behave consistently. Prevent account disclosure in unauthenticated flows and revoke compromised or expired access. |
| Reliability and errors | Provide visible progress, actionable errors, safe retry and consistent payment, usage and report states. Verify partial failure, duplicate events and interrupted analysis. |
| Performance and scalability | Test agreed workload bands for file size, concurrency and time to first result. Measure queue and processing time separately. P2 and pilot evidence determine provisional budgets and overload behavior. |
| Accessibility and responsiveness | Core journeys work on narrow and wide screens and by keyboard. Test focus, semantics, contrast, errors and chart alternatives against the roadmap target of WCAG 2.2 AA. |
| Maintainability | Version method and report behavior, document changes that alter results and coordinate shared frontend/backend contracts. Design around separate business responsibilities. |
| Reproducibility | Approved dataset, scope, method version and eligibility produce the same numeric results in business precision. Retain reference examples and trace each report to its evidence. |
| AI numerical integrity | Ground advanced report interpretation in validated evidence. Suppress unsupported claims and preserve access to the deterministic advanced report and PDF if AI is unavailable or fails validation. |
| Monitoring and operating cost | Track throughput, failure, retry, support load and per-report resource use without retaining unnecessary row contents. Set spending/capacity review thresholds after representative measurements. |
| Backup, recovery and deployment isolation | Demonstrate restore and authorized rollback in isolated staging. Confirm no shared customer state, credentials, payment modes, queues or public indexing with V1. Measure recovery and agree tolerances before release. |

## Release acceptance

- **Identity and privacy.** Pilot customer can register, verify, sign in and reset access. Unauthorized users cannot retrieve another customer’s dataset or report by direct link, history or export. Authorized support access is auditable.
- **Intake.** A CSV and a straightforward XLSX with a selected worksheet and one header row reach the same mapping and validation flow. Check normalized units, declared currency, conflicts, unsupported structure and actionable feedback.
- **Evidence.** Independent expected values match eligible supported metrics. A data-limited run explicitly suppresses unsupported metrics. Rerun with the same dataset, methods and settings yields matching factual content. Report and opportunity figures agree and financial estimates show assumptions, period and uncertainty.
- **Paid access and delivery.** One confirmed purchase grants the correct advanced report. Pending, failed, duplicate and reversed payments reconcile. An entitled customer can obtain evidence-grounded interpretation and a professional PDF. Simulated AI failure preserves the validated web report and PDF.
- **Consulting.** Separate freight and parcel intakes feed a shared queue. Staff manage qualification through engagement. A referral without explicit permission carries no private report context.
- **Experience and operations.** Complete core journeys on mobile and desktop, including keyboard and error states. Exercise backup restore and run the product independently on a protected temporary domain with agreed capacity and test-mode payment/email. Promotion requires owner approval.

## Commercial measurement

Measure technical acceptance, upload completion, report delivery, customer usefulness, paid conversion, repeat usage, qualified consulting leads and operational cost. Agree observation windows and set numerical commercial targets after representative pilot evidence. Exclude staff, synthetic and test-mode activity from commercial measures.

| Indicator | Proposed measurement |
|---|---|
| Visitor to registration | Distinct eligible visitors who register within the attribution window divided by eligible visitors. Report coverage when visitors cannot be attributed. |
| Registration to upload | Registrants who attempt a file submission within the window divided by newly registered customers. |
| Upload completion | Submitted files that complete mapping and reach a validation decision divided by submitted files. Track acceptance and abandonment separately. |
| Report generation and time to value | Usable reports delivered divided by eligible run requests. Measure time from registration to first valid report and summarize queue and processing time separately. |
| Free to paid | Recipients of a usable free diagnostic who make a verified paid purchase within the window divided by diagnostic recipients. Report reversals separately. |
| Advisory conversion | Qualified leads divided by received leads, then accepted engagements divided by qualified leads. Segment by offer and referral source. |
| Repeat use and retention | Customers with a later analysis divided by customers with a first valid analysis in a sufficiently observed cohort. Track active customers in the next agreed period. |
| Customer usefulness | Ask report recipients whether the evidence identified a concrete next action. Record the response rate and the share of respondents reporting a useful next action. |
| Operational cost | Record attributable processing, storage, AI and support effort for delivered and failed reports. Review cost per delivered report by depth. |

[Commercial model](COMMERCIAL_MODEL.md) · [Frontend product brief](FRONTEND_PRODUCT_BRIEF.md)
