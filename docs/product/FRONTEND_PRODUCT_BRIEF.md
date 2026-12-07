# Frontend product brief for Claude Code

## Personas and navigation

- **Procurement or transport analyst** wants a credible result from an existing file, evidence behind a comparison and an action to take to a supplier or finance.
- **Shipper operations manager** reviews service, exceptions and follow-up. Launch uses one owner per private workspace. Team invitations and complex roles are deferred.
- **Prospective advisory buyer** wants to see evidence of the service and request a scoped conversation without using LogiFlex.
- **Support or advisory staff** need minimal data, clear ownership, auditable actions and escalation states.

| Surface | Pages and navigation | Page objective |
|---|---|---|
| Public | Home, LogiFlex, Freight Advisory, E-commerce Advisory, Pricing, Samples, Methodology, Contact, Privacy/Security and legal terms. Include basic About and blog listing and article pages. | Find the right offer, trust the evidence, understand input and price, and reach upload or service intake without ambiguity. |
| Account access | Register, verify email, sign in, reset password and account settings | Explain why verification precedes upload. Preserve safe navigation context and show expiration and recovery paths. |
| Customer app | Dashboard, Datasets, Reports, Opportunities, Billing, Account | Resume active work first. Keep authorized history and new upload easy to find. Put plan use and support below the current work. |
| Intake | Choose CSV or XLSX, select a worksheet for XLSX, describe scope, map, validate, review and confirm | Confirm shipment grain, period, cost basis, single currency and units. For XLSX, explain the one-header-row requirement. Preview suggested mappings and accepted/excluded counts. Surface data gaps before consumption or checkout. |
| Results | Diagnostic, advanced, linked evidence, AI interpretation, PDF and history | Start with scope and freshness, summary and next action. Keep definitions, cohorts and exclusions accessible. Keep the advanced web report and its professional PDF available when AI is unavailable. |
| Opportunity | Evidence-based register and advisory follow-up | Explain the affected entity, evidence, priority, effort and action. Label estimates versus observed amounts. Display unpriced and feasibility limits explicitly. |
| Commercial | Eligible upgrade preview, one-time checkout, receipt and billing history. Recurring plans are deferred. | Show original entitlement, added evidence, exact scope and terms. Keep checkout, payment and report status distinct. |
| Staff | Accounts and entitlement, dataset and report monitor, analysis exceptions, lead queue and configuration | Find an owned exception, see redacted diagnostics, retry safely and record a resolution. |

## Required states and evidence

| Situation | User response |
|---|---|
| Empty or first visit | Show the next action, sample file expectations and public example. Explain whether a filter or absent history caused an empty result. |
| Uploading, queued or processing | Present current stage, what can be done next, and when to return. Support an accessible live update. |
| Invalid data or partial acceptance | Show row and field issue counts, accepted/excluded balance, available analyses and recoverable actions. Keep input selection and mapping where permitted. |
| Insufficient evidence | Keep eligible facts visible. Explain missing inputs, suppressed results and how to close the gap. |
| Failure, stale result or retry | Separate upload, validation, compute, report, payment and AI interpretation failures. Keep the last valid outcome and display retry or support guidance without duplicate-counter ambiguity. |
| Entitlement or permissions | Give clear access guidance. Protect private names, files and summaries in denied states. Distinguish free quota, a locked feature, pending payment and expired access. |
| Advisory referral | Offer distinct freight and parcel forms. Explain which report context would be shared and require explicit permission before sending it to the shared lead workflow. Show receipt and next contact. |

Target WCAG 2.2 AA. Validate keyboard navigation, visible focus, meaningful headings and field labels, accessible validation and contrast, noncolor-only state indicators, chart text/table alternatives and screen reader status updates. Maintain task order and usable controls across mobile, tablet and desktop. Keep wide report tables navigable without losing evidence context. Be clear about what gets uploaded, stored or shared.

Use approved product terminology and business fields from the [analytics/report specification](ANALYTICS_AND_REPORT_PRODUCTS.md). Coordinate template and API contracts for permission, run and payment state, evidence references, units, coverage and estimate labels. Use synthetic evidence in later design work. Visual identity, typography, components and layouts are P3 decisions. [Customer journeys](USER_JOURNEYS.md) · [P0 frontend handoff](../p0-discovery/final/05_CLAUDE_CODE_FRONTEND_HANDOFF.md)
