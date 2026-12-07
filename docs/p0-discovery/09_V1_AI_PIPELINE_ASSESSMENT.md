# 09 · AI pipeline assessment

**The strongest evidence of a routed provider call is the newer advanced Anthropic branch.** A separate OpenAI task is registered. Its schedule and successful delivery are unknown. Other integrations are helpers, template variants or conditional branches. This is source evidence at the [pinned revision](05_V1_ANALYTICS_CATALOG.md). No credentials, live logs, provider requests or paid tests were used.

[Prompt inventory](10_V1_PROMPT_CATALOG.md) · [Output contracts](11_V1_REPORT_SCHEMA_ASSESSMENT.md) · [Report workflow](12_V1_REPORT_METHODOLOGY.md)

## Provider and trigger inventory

| Evidence and reachability | Input and processing | Output, error handling and spend controls |
|---|---|---|
| **PRM-001**, V2332–2515 → R1024–1079 → R492–606. Both HEALTH_CHECK and FULL_REPORT pass `advanced`. | Anthropic Messages `claude-sonnet-4-6`, max 7,000 output tokens. R104–130 role plus R167–313 serialized model results, groups, contingency narrative and first five cleaned rows. | First content block text, fence handling and apostrophe replacement, JSON decode, then usage and estimated cost. Decode failure returns raw_response. No application-level retry, schema validation or validated deterministic fallback in this call. |
| **PRM-002**, R1080–1112 → R609–731. Alternate `expert` selector, no corresponding routed selection established. | `claude-opus-4-6`, max 16,000. Adds ranked carrier frames and first entries as leaders. Empty rankings risk index failure. | Same parse and metadata strategy. Both branches estimate USD as (3×input tokens + 15×output tokens)/1,000,000 rounded to 4 decimals. These hard-coded constants are neither verified tariffs nor a budget. Parse failures omit this usage record. |
| **PRM-003–006**, L1302–1377 Celery name `run_all_llm_analysis`, function `run_All_LLM_Analysis`. | Query requires empty report_text, processing/late and unapproved. Lite uses company, first log flags and L752–799 summary. Advanced attempts three calls from frames. Each OpenAI Responses `gpt-4.1`, temperature 0.2, max 3,500 output tokens. | Inline JSON Schema format requested. `strict` commented out. `output_text` or a scan of response text blocks gives strings for storage. That scan is extraction fallback, not a retried request. No local semantic validator or aggregate spending cap identified. Three calls could request up to 10,500 output tokens before retries. |
| **PRM-007**, C108–211 `generate_analysis`. The call at `bizanalytic/logiflex/utils/tools.py:60` is commented. | OpenAI chat `gpt-4o`, temperature 0.3. Serializes full CSV records and describe output into a strategic review and prints the prompt. | First choice message content returned. JSON requested in prose. No local schema, output-token bound or retry seen in this helper. Active use unknown. |
| **PRM-008–011**, C28–104. File upload helpers exist. C193–208 shows commented Gemini alternatives. | Google generative model selected by constructor argument. Commented Flash examples do not establish a configured production model. Uploaded file plus caller-supplied prompt. | Fence and backslash cleanup, JSON or text. C50–104 applies sleep-on-rate-limit, 2,000 calls/60 s and bucket rate 10 capacity 100. `utils/decorators.py:13–19,47–52,76–89` can return two empty lists on exception or None on exhaustion. Separate retry decorator is not proof of use. No report integration proven. |
| **PRM-012–013**, P116–204 | Standalone prompt text. C9 imports a variant. | No routed provider call or renderer established from those definitions. |

## Failure and confidentiality analysis

- **Population drift.** V2441–2478 produces closed/open/unknown frames and local ratios. R1051–1062 recomputes grouped statistics on the closed frame. Their service definitions conflict. Sending both summaries and prewritten relative-odds sentences can elicit a fluent contradiction. The input fingerprint at V2448–2454 is based on distinct labels. Two files with identical names and different amounts can match. It cannot establish result reproducibility.
- **Legacy eligibility.** V1681–1698 approves the free record before the queued preprocessing result. The AI task checks unapproved records and handles only lite/advanced. L762 selects title-case Delivered or Delayed before calling functions with other status assumptions. L1352–1353 passes a tuple to a frame helper, a reproduced failure. Advanced writes specialist fields while selection checks empty report_text. Repeated eligibility is a risk until approval or other state changes. Worker schedule, deduplication and actual provider volume remain UNKNOWN.
- **Data minimization.** R951–962 rounds floats and formats dates but takes every column in the first five rows. The first rows can contain free text, company or driver identifiers, shipment references and commercially sensitive charges. L764–798 also includes up to ten rows, and L840/C194 print prompt content. C uploads files in its separate Gemini helpers. These are source-visible disclosure paths. No actual external disclosure or retention policy was verified.
- **Injection and reliability.** A hostile label can contain instructions or markup inside otherwise valid data. Serialization does not establish trust. Model text and chart labels later cross safe-rendering boundaries in T/reports/full_report.html. Priority controls are tenant scoping, pseudonyms, field allowlists, structured untrusted data, no tool authority, output validation and context-specific escaping. No customer payload was needed to identify these risks.
- **Availability and cost.** Treat unavailable, timed-out, truncated, refused, malformed and unsupported outputs separately. Require per-report budgets, input limits, bounded idempotent retries for transient failures, no duplicate charging on retry and usage tracking even on parse failure. Provider defaults, prices, processing terms, region, residency and consent remain unverified. No vendor selection is implied.

## Who should own each responsibility

| Classification | V1 boundary | Proposed constraint |
|---|---|---|
| Deterministic computation | Mapping, populations, sums, ratios, scores and annualization | Reconcile matched eligible rows, units, clocks, score version, overlaps and net amounts locally. Suppress unsupported values. |
| Statistical computation | Fisher, z scores, dispersion, IQR, forest and driver peer limits | Return cohort, count, uncertainty, fit diagnostics and explicit scope. Never infer causal savings from a flag. |
| Optimization | OPT-001 with HEU-001 alternative | Return feasible scenario evidence, rates, baseline and solver state. A heuristic is not an accepted substitute. |
| AI interpretation | Headline explanation, comparisons, priority rationale and next steps | Cite existing evidence IDs. Reuse supplied values and approved language only. |
| AI-generated hypothesis | Causes, coaching, market patterns, trend and consolidation ideas | Mark as unverified with competing explanations and a verification action. No autonomous financial or personnel decision. |
| Presentation | Template sections, charts, print, gated detail | Assemble trusted facts, escaped prose and coverage notices locally. |
| Unclear | Sample provenance, provider schedule, benchmark basis, observed customer outcomes | Exclude from any claim of validated business results. |

## Proposed V2 sequence

1. Validate customer data and caller scope. Version column mapping, business grain, exclusions, consent and file digest.
2. Compute deterministic and statistical results with cohort, units, observation window, missing counts and reproducibility metadata.
3. Evaluate optimization scenarios on exactly matched demand. Retain failures and checks alongside successful outcomes.
4. Build a minimal evidence package with stable fact and opportunity IDs, approved display values, allowed references, context, limitations and sensitivity. Remove identifiers unless essential and authorized.
5. Request bounded structured interpretation only. Make “insufficient evidence” an acceptable result. Keep proposed causes separate from observations.
6. Validate types, references, entity scope, numbers, ranking, currencies, period, polarity, mutually exclusive scenarios and support for every recommendation. Block new amounts, unverifiable benchmarks and unsafe content.
7. Assemble the report from trusted values. If interpretation fails, render only validated deterministic sections with status and omissions. Persist versions and audit metadata under the same access restrictions.

This separation is PROPOSED. No new service, prompt integration or report code was created.
