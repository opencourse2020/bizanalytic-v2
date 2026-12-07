# BizAnalytic V2 product requirements

**Owner-approved P1 requirements package.** Individual priorities and commercial choices retain their disposition in the [decision register](OWNER_DECISIONS.md). P2 awaits separate authorization.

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

A commercially usable first release includes public acquisition and advisory intake, verified single-owner workspaces, private one-grain CSV intake, reproducible metrics, free and one-time paid web reports, evidence-linked opportunities, entitlement-aware checkout and support. Excel, recurring plans, AI narrative, constrained scenarios and PDF can follow as separately prioritized capabilities. The backlog lists the material reason for each mandatory capability and the sequence. The machine-readable catalog defines observable acceptance per requirement. [Scope and backlog](RELEASE_SCOPE_AND_BACKLOG.md) · [Functional requirements catalog](FUNCTIONAL_REQUIREMENTS.csv) · [Core journeys](USER_JOURNEYS.md)

## Nonfunctional requirements

| Area | Product requirement and release evidence |
|---|---|
| Security and customer isolation | Verify identity and permissions at each dataset, report, download and staff action. Test cross-owner access, role revocation and private file handling. Treat uploads and rendered content as untrusted. |
| Privacy and retention | Collect purpose-limited information, show approved retention/erasure terms and apply them to uploads, results and recovery copies according to policy. Log authorized support actions without unnecessary customer content. |
| Authentication | Verification, recovery, session termination and access denials must behave consistently. Prevent account disclosure in unauthenticated flows and revoke compromised or expired access. |
| Reliability and errors | Provide visible progress, actionable errors, safe retry and consistent payment, usage and report states. Verify partial failure, duplicate events and interrupted analysis. |
| Performance and scalability | Test agreed workload bands for file size, concurrency and time to first result. Measure queue and processing time separately. P2 and pilot evidence determine provisional budgets and overload behavior. |
| Accessibility and responsiveness | Core journeys work on narrow and wide screens and by keyboard. Test focus, semantics, contrast, errors and chart alternatives against the roadmap target of WCAG 2.2 AA. |
| Maintainability | Version method and report behavior, document changes that alter results and coordinate shared frontend/backend contracts. Design around separate business responsibilities. |
| Reproducibility | Approved dataset, scope, method version and eligibility produce the same numeric results in business precision. Retain reference examples and trace each report to its evidence. |
| AI numerical integrity | Derive numbers from validated results. Check optional narrative for evidence consistency, suppress unsupported claims and show the deterministic report during provider or validation failure. |
| Monitoring and operating cost | Track throughput, failure, retry, support load and per-report resource use without retaining unnecessary row contents. Set spending/capacity review thresholds after representative measurements. |
| Backup, recovery and deployment isolation | Demonstrate restore and authorized rollback in isolated staging. Confirm no shared customer state, credentials, payment modes, queues or public indexing with V1. Measure recovery and agree tolerances before release. |

## Release acceptance

- **Identity and privacy.** Pilot customer can register, verify, sign in and reset access. Unauthorized users cannot retrieve another customer’s dataset or report by direct link, history or export. Authorized support access is auditable.
- **Intake.** Supported file proceeds from mapping to validation. An ambiguous mapping, invalid file and duplicate conflict each produce understandable feedback and the correct eligibility outcome.
- **Evidence.** Independent expected values match eligible supported metrics. A data-limited run explicitly suppresses unsupported metrics. Rerun with the same dataset, methods and settings yields matching factual content. Report and opportunity figures agree and financial estimates show assumptions, period and uncertainty.
- **Paid access.** One approved purchase grants the correct advanced report. Pending, failed, repeated and reversed payments reconcile without double grant or charge. Before enabling subscriptions, test renewal, payment lapse, cancellation, entitlement reset and history access.
- **Consulting.** Both service forms produce confirmed, scoped leads with owner, status and follow-up. No private report data is attached without permission.
- **Experience and operations.** Complete core journeys on mobile and desktop, including keyboard and error states. Exercise backup restore and run the product independently on a protected temporary domain with agreed capacity and test-mode payment/email. Promotion requires owner approval.

## Commercial measurement

Agree the observation window, event definitions and pilot targets before evaluating commercial success. Exclude staff, synthetic and test-mode activity. Measure per-report processing and support burden alongside conversion.

| Indicator | Proposed measurement |
|---|---|
| Visitor to registration | Distinct eligible visitors who register within the attribution window divided by eligible visitors. Report coverage when visitors cannot be attributed. |
| Registration to upload | Registrants who attempt a file submission within the window divided by newly registered customers. |
| Upload completion | Submitted files that complete mapping and reach a validation decision divided by submitted files. Track acceptance and abandonment separately. |
| Report generation and time to value | Usable reports delivered divided by eligible run requests. Measure time from registration to first valid report and summarize queue and processing time separately. |
| Free to paid | Recipients of a usable free diagnostic who make a verified paid purchase within the window divided by diagnostic recipients. Report reversals separately. |
| Advisory conversion | Qualified leads divided by received leads, then accepted engagements divided by qualified leads. Segment by offer and referral source. |
| Repeat use and retention | Customers with a later analysis divided by customers with a first valid analysis in a sufficiently observed cohort. Track active customers in the next agreed period. If subscriptions launch, track renewal separately. |

[Commercial model](COMMERCIAL_MODEL.md) · [Frontend product brief](FRONTEND_PRODUCT_BRIEF.md)
