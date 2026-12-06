# V1 workflows

## Customer and consulting entry points

```mermaid
flowchart TD
  V[Visitor] --> F[Free report request]
  V --> A[Allauth signup or login]
  V --> C[Consulting discovery or sample form]
  A --> E[Email confirmation and client link]
  E --> D[Dashboard and report requests]
  E --> P[Pricing and checkout]
  P --> B[Webhook updates payment and usage]
  B --> D
  C --> T[Lead verification email]
  T --> O[Verified lead and owner notification]
  T --> S[Verified sample download]
```

Free intake can precede signup. Allauth email confirmation links a client record or creates one; local settings change the verification requirement. Consulting forms apply anti-bot checks and rate limits, and discovery or snapshot submissions can include service-specific information or files. Missing, expired or invalid verification evidence prevents the corresponding verified outcome. Qualification criteria beyond form fields, proposal handling, commercial follow-up and repeat-download policy remain unverified. See `config/urls.py`, `bizanalytic/logiflex/signals.py` and `bizanalytic/consulting/{urls,views,models,forms,admin}.py`.

## Report paths

```mermaid
flowchart TD
  Upload[Report request and upload] --> Free[Free legacy intake]
  Upload --> Paid[Signed-in advanced intake]
  Free --> Legacy[Save LogiflexReport and queue preprocessing]
  Legacy --> Mail[Send upload acknowledgement and report link]
  Legacy --> Jobs[Local analysis and LLM tasks]
  Paid --> Gate[Check entitlement and create FreightOpsReport]
  Gate --> Debit[Consume report allowance]
  Debit --> Clean[Validate and clean file]
  Clean --> Analyze[Compute statistics and generate report narrative]
  Analyze --> Store[Store report fields and JSON]
  Store --> Read[Dashboard or report detail]
```

The legacy path sets approval and download fields and queues `test_validator`. Signed-in legacy and new-client report paths also remain routed. The advanced path writes upload metadata and report state before synchronous processing. `LogiflexReport`, `FreightData` and `FreightOpsReport` capture different generations of storage. The advanced path sets a fingerprint from carrier, driver and lane labels. That grouping is too coarse to establish byte- or shipment-level identity. Durable retry semantics, deletion, retention and entitlement restoration after failures remain unverified. See `bizanalytic/logiflex/views.py:1611`, `:1753`, `:2177`, `:2332`; `utils/pre_process_datafile.py:799`; and `utils/local_analytics.py:484`, `:599`, `:1302` within LogiFlex.

**Priority security finding for the owner.** Source inspection found no object ownership check in the report lookups in `bizanalytic/logiflex/views.py:2618` and `:2683` on the two routed `FreightOpsReport` detail views. Treat possible report disclosure as urgent and verify protections with the deployment owner. Production behavior was not tested.
