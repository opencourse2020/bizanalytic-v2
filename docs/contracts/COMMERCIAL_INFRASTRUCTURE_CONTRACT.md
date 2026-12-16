# P8A commercial infrastructure

Local and test environments can opt into Stripe-hosted test Checkout for a single advanced report. The public synthetic sample remains independently accessible. Verified workspace owners can consume a configured diagnostic allowance. The authority for paid delivery is a purchase with a verified provider intent.

## Ownership and persisted data

| Record | Authority and retention behavior |
|---|---|
| Offer | Staff with specific offer permissions configure one active provider Price, lowercase currency code and positive integer amount in provider minor units. Configure a synthetic test Price explicitly. |
| Purchase | One advanced product per immutable dataset version. Stores workspace, exact analysis, optional compatible completed interpretation, provider Price, currency and amount at purchase creation. Later edits to the offer do not reprice it. |
| Attempt | One usable attempt per order. UUID doubles as the provider idempotency key. Session ID is unique. A failed or expired attempt remains inspectable. |
| Receipt | Unique Stripe event ID, event kind, referenced object and limited reconciliation fields. The verified payment intent associates reversals with the purchase, including reversals received before payment confirmation. |
| DiagnosticUse | One delivered diagnostic per version. The workspace row serializes allowance checks for concurrent requests across versions. Failed or rejected generation commits no consumption. |

PostgreSQL checks, uniqueness constraints and triggers protect scope, immutable purchase terms, pinned interpretation, terminal payment state and report linkage. Report retrieval rechecks current ownership, actor, dataset provenance, product and historical report pins. Staff can inspect orders, payment states, failures and adjustment records. The admin offers no manual grant, reversal or deletion action on purchase records.

## Checkout and fulfillment

Preflight requires an existing completed authoritative analysis. The offer includes the shipment count, unavailable analytical measures, refund-policy status and applicable price. Test-mode checkout verifies the configured Price with Stripe, creates exactly one line item and disables adaptive pricing. Metadata carries only the attempt UUID. The order UUID is the client reference. Both return URLs lead to a read-only status route on the configured origin.

A signed event triggers an independent server-side Checkout Session retrieval. The service checks provider mode, purchase and attempt references, local ownership relationships, amount, currency, the single price and quantity, and the completed paid session. Event deduplication and grant occur in one transaction. The original event body, card details, addresses, analytical values and freight data are excluded from the commercial ledger.

Fulfillment resolves the stored analysis and pinned interpretation. At purchase creation the service selects the most recent compatible completed interpretation for the authorized analysis, verifying its evidence pins with P6B. New purchases initiate the deterministic P6A workflow when needed. Existing purchases retain their original pins. The first successful fulfillment seals or reuses an exact matching immutable report. Its ID controls future web/PDF access. A service-fault retry uses the existing purchase. Commercial mode closes legacy report-generation pages and raw analytical, opportunity, optimization and interpretation views. The application makes no external interpretation call during checkout or fulfillment.

## Local configuration

| Setting | Meaning |
|---|---|
| COMMERCE_SANDBOX | Set to 1 explicitly in local/test. Off by default. Staging and production cannot enable this implementation. |
| STRIPE_TEST_SECRET | Server-side Stripe test secret. The adapter requires the test-key prefix. |
| STRIPE_TEST_WEBHOOK_SECRET | Secret for this sandbox endpoint or local CLI listener. |
| COMMERCE_RETURN_ORIGIN | Server-controlled browser return origin. Defaults to http://127.0.0.1:8000. HTTP is restricted to loopback. Use the operator-controlled HTTPS origin for a test tunnel. |
| DIAGNOSTIC_ALLOWANCE | Unset means unavailable pending configuration. A nonnegative integer enables a workspace-lifetime sandbox cap. Zero is a configured exhausted cap. |

The lock pins the official Stripe Python SDK at 17.1.0. It provides the typed Checkout client, provider retry conventions and timestamped signature verification. Price configuration, taxes, settlement and activation require a separate release decision. [Checkout fulfillment](https://docs.stripe.com/checkout/fulfillment) · [Idempotent requests](https://docs.stripe.com/api/idempotent_requests) · [Webhook signature verification](https://docs.stripe.com/webhooks/signature)

## Optional provider sandbox exercise

Use an isolated Stripe sandbox, its one-time fixed Price and a test customer. Set the local variables above through an ignored environment file. Register matching Price details through the staff offer screen. Forward the listed Checkout and adjustment events from the sandbox listener to the local webhook. Use an authorized synthetic workspace with completed analytical evidence. Initiate checkout, complete it with a Stripe test payment method, wait for verified state, request fulfillment twice and compare report IDs. Inspect the event and purchase from read-only administration. Discard the local listener secret after the exercise. The automated suite uses synthetic provider responses and the real SDK signature verifier.

Delivery and Reconciliation extend the original five records. Delivery provides a durable queue identity and attempt token. Reconciliation stores only verified event IDs, safe rejection reasons and timestamps. Sandbox Checkout currently offers card payments. The signed webhook caps the raw body at 256 KiB. Private browser POSTs retain Django CSRF checks. [Delivery and retry contract](COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md)

## Approved pilot settings

Configure a matching one-time USD Price at 4900 minor units through the existing Offer and set DIAGNOSTIC_ALLOWANCE=1 only for authorized isolated use. Commerce remains off by default. The cap is lifetime per verified workspace. Existing orders retain their terms after Offer changes. Acquisition is US-focused and checkout is card-only. External sandbox acceptance, merchant verification and explicit activation remain separate release gates.
