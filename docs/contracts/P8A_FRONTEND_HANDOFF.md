# P8A frontend handoff

Claude Code can use this contract for P7B coordination and future P8C UI. All customer endpoints return private, non-cacheable responses and require an active verified owner of the workspace. POST requests require normal Django CSRF protection. The browser supplies route identifiers and an optional CSRF form token. It cannot select price, currency, entitlement or interpretation. Resolve routes by name.

| Route | Method and parameters | Response |
|---|---|---|
| analytics:start / analytics:detail | Existing confirmed POST on a finalized version / GET by owned run ID | Prepare or reuse analytical evidence. In commercial mode detail returns only run state until complete, then redirects to commerce:offer. |
| commerce:allowance | GET/HEAD, ws | remaining_diagnostics as an integer or null. Available before analysis. |
| commerce:offer | GET/HEAD, ws, analysis | Advanced sandbox product, immutable dataset version, accepted shipment count, unavailable measure names, refund terms status, provisional offer in currency minor units, remaining allowance and existing purchase summary or null. An absent offer disables new purchases. |
| commerce:checkout | POST, ws, analysis | 202 while preparing local interpretation (retry the POST), 303 to Stripe, or 200 purchase state if already verified or processing. Browser navigation is appropriate for the redirect. |
| commerce:status | GET/HEAD, ws, pk (purchase UUID) | Current payment, entitlement, fulfillment, amount, currency, adjustment event names, actions and report URL when delivered. Both Stripe returns go here. |
| commerce:diagnostic | POST, ws, analysis | 202 with delivery, state and optional error while queued/running, or 200 with report_url on completion. One consumption after successful delivery. |
| commerce:fulfill | POST, ws, analysis | 202 with delivery and state, or 200 with report_url on completion. Request this after payment verifies. Repeated fulfillment is safe. |
| commerce:delivery | GET/HEAD, ws, analysis, kind | Poll {analysis}/delivery/{kind}/ for queued, running, failed or complete. A failed response is 503. Retry the original authorized POST. |
| reports:detail / reports:download | GET/HEAD, workspace_id, pk (report ID) | Authorized web report or advanced PDF. The synthetic public sample has separate public paths. |
| commerce:webhook | POST, Stripe only | Original body and Stripe-Signature header. A customer browser does not call this route. |

The workspace prefix is /workspace/{ws}/commercial/. The allowance suffix is allowance/. The offer suffix is {analysis}/. Action suffixes append checkout/, diagnostic/ or fulfill/ to the offer. Status uses orders/{purchase UUID}/. The provider endpoint is /sandbox/stripe/webhook/.

## Customer states

Use the server actions checkout, wait, fulfill and view_report. Verified payment with pending or failed delivery should lead to a fulfillment request. Avoid a second checkout. Poll status on return with bounded retries and an explicit refresh option. Expose partial availability before checkout. Display the currency using the correct minor-unit exponent. A null diagnostic allowance means policy is unconfigured. Zero means exhausted for a new version.

Private access and missing scope return 404. Invalid client fields return 400. Standard CSRF failures return 403, wrong methods 405. Diagnostic policy errors return 409 with allowance_unconfigured or allowance_exhausted. Transient commercial/provider errors return 503 with retry_or_reconcile. Correlation for support uses the purchase UUID. The approved pilot is USD 49. Present the configured server offer and preserve the exact purchase amount on existing orders.

## Synthetic examples

For the focused tests, workspace and analysis IDs are created at runtime. One fixture configures a USD offer of 1234 minor units and one diagnostic. Its returned purchase moves from open through pending and verified. A delivery fault leaves entitled true and fulfillment failed. Retry returns one private report. A separate CAD fixture configures 1255 minor units. These fixtures are examples for integration, not launch offers. See tests/test_p8a_commerce.py.

In sandbox commerce, dashboard report history includes only delivered diagnostics and verified paid reports. The latest report carries its exact version. Raw analytical and opportunity navigation is unavailable. P7D/P8C should use server URLs, handle a pending interpretation or payment, and distinguish queued delivery from completed access. [Orchestration](COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md)

The purchase summary adds queued, running and adjustment_review fulfillment states. For contact_support, show the purchase reference and suspend new fulfillment until review. Up to 20 recent adjustment names are returned. Never infer a refund amount from them.

## Accepted handoff boundaries

- Show the one-diagnostic lifetime policy, preflight limitations, unsupported measures and remaining allowance before confirmation. Exceptional restoration awaits a support policy.
- P7D uses the authorized report-detail and advanced PDF routes. Keep diagnostic and advanced products distinct, including conditional optimization and permitted opportunity evidence inside advanced reports. A standalone customer opportunity destination requires a separately reviewed entitlement-aware backend contract.
- P8C consumes pending and verified payment, queued and running delivery, recoverable failure, available reports and adjustment-review states. Browser redirects carry no payment authority.
- P8B may share private report context only with explicit customer permission. P8A introduces no advisory endpoint.
