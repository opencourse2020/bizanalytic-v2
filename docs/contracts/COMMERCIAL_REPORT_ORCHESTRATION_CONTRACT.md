# Commercial report orchestration

## Inputs and authority

Use the existing confirmed analytics:start POST for a ready version. P5B starts or reuses deterministic analysis. Its detail route redirects to the commercial preflight on completion. A diagnostic needs no interpretation. P8A checks allowance before enqueuing and again under the workspace lock before sealing. A delivered version can be reopened after allowance exhaustion.

For a new advanced purchase, the server pins a compatible completed interpretation. When none exists it requests P6A’s local deterministic workflow. A single compatible opportunity generation supplies its pinned execution set. Without a generation, one compatible execution may be included. Multiple candidate scopes are ambiguous and the baseline analysis is used without an arbitrary scenario selection. No optimization is initiated. A preparing interpretation permits retry of checkout before payment. Historical purchases retain their immutable interpretation selection, including the original P6B fallback for a null pin.

## Delivery

POST commerce:diagnostic or commerce:fulfill. One Delivery per analysis and product identifies its workspace, actor and version through the analytical run. The advanced grant additionally checks the purchase against that run and version. PostgreSQL commits the request before dispatch to Celery. Tasks receive only the request ID and attempt UUID.

A worker atomically claims queued work, reloads authority, and locks delivery while using the existing P6B seal and product-specific ledger. Success links a report. A stale attempt cannot replace the result. A failed dispatch, failed delivery or interrupted attempt older than five minutes can be retried by the same POST. An active worker holds the row lock during sealing. Payment survives delivery failure. No polling request starts work. A scope loss denies delivery and future reads.

The diagnostic allowance becomes consumed only when the report and usage record commit together. The sandbox lifetime cap is provisional. Refund or dispute evidence holds a new advanced fulfillment for operator review. Previously delivered access remains subject to the workspace and entitlement checks. There is no automatic refund, revocation, scheduled replay or report deletion.

## Operational evidence

Read-only staff inspection covers Delivery state, safe failure code, attempts, orders, receipts and reconciliation cases. Compare an order’s immutable amount, currency, version and provider identifiers with the sandbox session and signed-event record. A verified grant and paid receipt commit atomically. If records disagree, preserve them and investigate before re-delivery. Retry provider notification after fixing the underlying configuration. Never edit a grant to substitute for provider verification.

Production activation, release monitoring, scheduled reconciliation and capacity testing remain separate gates.

Authorized local operators can run `python manage.py shell -c "from apps.commerce.reconciliation import counts; print(counts())"` with the project settings to inspect aggregate paid events missing grants, grants missing settled events and paid generation failures. Investigate nonzero counts against read-only administration. No repairs or provider calls occur. PostgreSQL also rejects a completed Delivery pointing to an unauthorized report or to another analysis or product.

The approved pilot consumes one lifetime diagnostic upon committed delivery. Show preflight and report coverage limitations. Exceptional restoration requires support policy. Before checkout, P8A may reuse compatible sealed evidence or submit interpretation only with provider disabled and external false. Chargeable prepayment AI requires an approved spending control. P9/P10 own automated recovery, alerting, scheduling, provider and abandoned-delivery reconciliation, queue monitoring, capacity and timeout verification.
