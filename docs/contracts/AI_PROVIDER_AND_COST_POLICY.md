# Interpretation provider and cost policy · consulting-1

Owner-approved under P6A-C-FINAL. [Configuration and trusted instructions](../../apps/interpretation/policy.py) and [provider implementations](../../apps/interpretation/providers.py).

## Policy and proposed adapter

Django INTERPRETATION defaults to disabled, model local, external false. For isolated development use provider fake with model local. The deterministic double chooses a validation lens. External operation requires the openai selector, an explicit model identifier, the literal external boolean true and an environment-supplied OPENAI_API_KEY. Only a synthetic mocked transport was used in P6A. Live compatibility, account availability, retention, jurisdiction and commercial terms require later review.

OpenAI Responses is the proposed first adapter because it accepts a strict JSON schema and can be called through the Python standard library. Proposed evaluation configuration uses a pinned structured-output-capable model chosen at approval time, timeout 15 seconds and a 1,600-token output cap. The adapter uses HTTPS, a fixed path, store false and one completed output_text message. Reject oversized envelopes, incomplete results and refusals. Store false alone cannot establish a retention guarantee. See [Responses quickstart](https://developers.openai.com/api/docs/quickstart) and [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).

The provider interface receives a structured payload and timeout and returns plan text with usage metadata. An Anthropic adapter can translate the trusted instructions, structured input, schema and limits into its native request and map its response back to the same text and usage keys. Adding that selector requires implementation and review. Neither provider receives authority to call tools.

The consulting-1 prompt has a canonical SHA-256 content hash in request pins. It defines logistics scope, evidence-only references, hostile data handling, conditional explanations, privacy, missing inputs, financial restrictions, permitted decisions and bounded output. Evidence is supplied separately as JSON. The validator is authoritative even when a provider claims schema compliance.

## Budgets

INTERPRETATION.limits can lower these ceilings. Values are positive integers. Attempts and simultaneous workspace requests are fixed to one in this revision.

| Setting | Maximum | Meaning |
|---|---:|---|
| facts | 64 | Registry cap, minimum 48 |
| groups | 4 | Ranked groups per dimension |
| bytes | 96,000 | Projected JSON sent to the provider |
| input | 110,000 | Conservative encoded request byte budget including schema and instructions |
| output | 1,600 | Requested output token ceiling |
| response | 12,000 | Accepted plan bytes, with a separate 128 KiB HTTP envelope limit |
| timeout | 15 | HTTPS socket timeout in seconds |
| attempts | 1 | One dispatch per attempt |
| seconds | 60 | Total publication budget, Celery soft limit 60 and hard limit 75 seconds where supported |
| concurrent | 1 | Active interpretation per workspace |

Estimated input bytes reflect compact ASCII JSON, independent of provider tokenization. Record only returned integer input_tokens, output_tokens and total_tokens when supplied. Optional nonnegative decimal input_per_million and output_per_million metadata is pinned for future estimation. No price defaults or charges are calculated. A failure can lack usage information.

A timeout or crash may leave a provider request billable. Request reuse, workspace admission, attempt tokens and single dispatch reduce duplication. A five-minute stale resubmission cannot guarantee exactly-once external billing. A socket timeout is per blocking operation. Test process interruption and wall-clock enforcement in deployment before release.
