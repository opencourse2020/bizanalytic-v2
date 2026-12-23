# P8B advisory intake and staff workflow

**Owner-approved technical contract.** PD-09 and FR-CON-001/002 authorize Freight Advisory and E-commerce Advisory with one human-led qualification process. The P8A pilot price and free diagnostic allowance apply to LogiFlex. Advisory intake creates a lead. Staff determine whether to pursue a discovery call or separately scoped proposal. [Owner requirements](../product/OWNER_DECISIONS.md) · [Approved dispositions](../product/P8B_OWNER_DECISIONS.md)

## Routes and access

The local/test URL configuration mounts `advisory:inquiry` at `/advisory/inquiry/?service=freight` or `?service=ecommerce`. GET/HEAD render the service form. Native POST submits to the same URL. A successful submission redirects to `advisory:received` at `/advisory/received/`, a generic confirmation with no contact, lead or report details. Both pages use no-store caching. The separate P7A marketing routes retain their own templates and named URLs. Their existing URL resolution automatically activates the two service CTAs locally. Deployed URL configurations retain the existing fallback until activation is authorized.

A prospect can submit without signing in. An authenticated active, verified customer with an eligible workspace can submit a workspace inquiry and optionally share a report. The server obtains the workspace from `owned_workspaces`; posted owner, staff, source, status and workspace identifiers have no authority. An ineligible account can submit the ordinary public form. Oversized or malformed fields produce validation errors. Attachments are rejected. The server never follows a posted return URL.

## Data model and lifecycle

| Record | Persisted state and authority |
|---|---|
| `Lead` | Server-issued UUID, service, name, email, optional company and inquiry text, only the selected service's qualification fields, server-derived source (`public` or `workspace`) and optional workspace. Timestamps cover creation and workflow updates. A consented report has its exact protected foreign key, scope and timestamp. |
| Staff workflow | Status, optional responsible staff user, follow-up date and integer revision. Change forms lock the lead and compare the posted revision. Stale changes return a bound form error. Staff cannot alter the submitted intake, report or consent through admin. |
| `LeadEvent` | The initial intake and each accepted staff edit append a timestamped event with actor, resulting stage, assignee, follow-up date and optional note. Stage changes require a reason. The event model has no public or editable admin surface. |
| Delivery states | Separate acknowledgement and internal notification states. Submission and its first event commit atomically before either local message is attempted. |

The provisional lifecycle is **New → Qualification → Discovery → Proposal → Engaged**. Staff can close an open lead without engagement and record why. Engaged and closed are terminal stages. Notes and assignment remain editable with history. The internal Django admin queue supports service, status, date and assignee filters and open, unassigned and due-follow-up views. No status change generates a proposal, contract or billing event.

Database constraints enforce known service/status values, source/workspace consistency, and either no report scope or the complete consent tuple. Foreign keys protect referenced workspace, report and staff identities. Cross-record ownership and entitlement are verified in the application. The `advisory.0001_initial` migration introduces advisory tables only.

## Staff access and consent

Active staff need `advisory.view_lead` for the intake and workflow history or `advisory.change_lead` to update it. Assignment choices require active staff with change authority. The queue is shared among authorized advisory staff. The customer workspace provides no lead listing. Admin creation, deletion and bulk actions are disabled. Staff-entered notes are escaped on display and should record the qualification decision or next action without copying report contents.

Sharing is unchecked by default. An eligible customer must select an exact report ID and explicitly opt in. Without that opt-in, a supplied report ID is discarded. The server uses `reports.services.report_for` to resolve current workspace ownership, sealed report identity, supported report kind and current access including P8A delivery/entitlement rules. An invalid or inaccessible consented selection produces the same form error and persists nothing. The customer may submit again without sharing. No report generation, diagnostic allocation or purchase occurs.

The persisted scope `report-metadata-1` grants disclosure of **report ID, report kind and creation date** only. Staff additionally require `advisory.view_shared_context` to see this projection. Display rechecks the original workspace owner's current report access. Loss of access suppresses the projection. The lead contains no report document, raw shipment, amount, source map, AI payload, download URL or attachment. Customer-entered free text is visible to authorized staff. The form asks customers to omit sensitive records. The generic confirmation and both notifications omit the inquiry content.

## Replay, rate limits and delivery

Each form carries a signed UUID bound to the session, authenticated identity and service, valid for one hour. An unchanged replay of that form returns the original success outcome within the rate budgets, including concurrent submissions. A changed payload reusing a consumed key returns 409 and leaves the first lead intact. A newly opened form expresses a new inquiry. The system does not silently combine different inquiries by email address.

The existing PostgreSQL rate buckets count up to 20 advisory POST attempts per peer and six valid-token submissions per normalized email per fixed 15-minute window across both services. The peer comes from server connection metadata. Keys are hashed with Django's keyed HMAC. Exceeding a budget returns 429 with Retry-After. Django CSRF failure returns 403. Missing, repeated or unsupported service selectors return 404. Unsupported methods return 405. Invalid forms or expired tokens return 400.

Only Django's in-memory mail backend in local/test is eligible to send. Each destination is claimed separately before delivery. A failed acknowledgement does not suppress the staff notice. A failed send records `failed`; a crash can leave `pending` or `sending`. Staff can inspect these states. Replaying submission does not resend. A non-isolated mail configuration records `disabled`. In-memory delivery has no external mailbox. Release needs an approved destination, mail provider, reconciliation procedure, retention and withdrawal policy, and deployment verification. [Owner decision register](../product/P8B_OWNER_DECISIONS.md)

Support-managed consent withdrawal is a production prerequisite. Self-service withdrawal and wider evidence disclosure require separate authorization. P8C owns final presentation. [Accepted integration](../architecture/P8B_CLOSEOUT_REPORT.md)
