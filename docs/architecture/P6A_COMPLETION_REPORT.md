# P6A · Evidence-grounded business interpretation

2026-12-08 · Locally verified and owner-approved under P6A-C-FINAL. The clean backend worktree was switched to a new local `backend/p6a-ai-interpretation` branch from `095b06167ac31260ea44c77acb35f1137a68ca50`. The owner approved P5D and the [integrated Foundation workflow](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48070160870) passed. D-052 applies throughout.

## Delivered

- [Architecture and persistence](../contracts/AI_INTERPRETATION_ARCHITECTURE.md). A workspace-owned Interpretation pins the exact analytical context, optional generation and matching optimization cases, contract versions, policy, limits and provider settings. PostgreSQL guards completed evidence. Transactional claims, stale tokens, idempotent requests, final authorization and a private metadata-only admin protect execution.
- [Projection and registry](../contracts/AI_EVIDENCE_PROJECTION_CONTRACT.md). Full accepted-population group selection uses existing metric definitions. P5D ordering, coverage, gross charges, adjustment signs, case proof and conditions survive projection. Opaque citations resolve through a private map. The provider receives a bounded fact set.
- [Output](../contracts/AI_INTERPRETATION_OUTPUT_CONTRACT.md) and [validation](../contracts/AI_CLAIM_VALIDATION_SPECIFICATION.md). Eight sections cover executive, financial, carrier, lane, service, prescriptive, opportunity and management action needs. A provider selects supported references and an investigation or validation lens. The application owns factual text, numbers, hypotheses and actions. Fallback uses the same contract and carries a visible reason.
- [Provider and cost policy](../contracts/AI_PROVIDER_AND_COST_POLICY.md). Disabled by default, deterministic fake and offline-tested OpenAI Responses transport. Standard library only. No provider SDK, paid request, live model result, latency measurement or commercial cost claim.
- [Private verification interface](../contracts/AI_INTERPRETATION_INTERFACE_CONTRACT.md). History, explicit source selection and confirmation, status, evidence, origin, retry and fallback display in app-local templates. Production routes remain gated.

## Local verification

Commands used uv 0.13.13 through `uvx --from uv==0.13.13 uv`. The existing backend database is the dedicated local P4 database. Django uses a separate PostgreSQL test database. The loopback Redis broker responded to PING on logical database 4. Worker tests use unique queues with eager mode disabled. Logical separation is a local convention, insufficient for deployment isolation.

| Command | Observed result |
|---|---|
| `uv lock --check` and `uv run --locked python --version` | 35 packages resolved, Python 3.13.18, dependency files unchanged |
| `uv run --locked --env-file .env pytest -q --tb=short` before P6A | 172 passed in 74.09 seconds |
| `uv run --locked --env-file .env python manage.py makemigrations interpretation` and `uv run --locked --env-file .env python manage.py migrate interpretation --noinput` | Generated initial migration, added SQL guard, applied both locally |
| `uv run --locked --env-file .env python manage.py` with `check`, `makemigrations --check --dry-run`, `migrate --check`, `showmigrations interpretation` | Zero issues, no drift or pending migrations. 0001_initial and 0002_protect_generation applied |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed, 125 files formatted |
| `uv run --locked --env-file .env pytest -qs tests/test_p6a_evaluation.py --tb=short` | 37 passed in 1.60 seconds |
| `uv run --locked --env-file .env pytest -q --tb=short` | **218 passed in 94.69 seconds**, 172 regressions plus 37 evaluation and 9 workflow cases |

Early workflow tests exposed a case-folded label expectation and lock-order contention during concurrent submission. Corrected the expected normalized label and acquired the request row before the workspace lock consistently. Initial Ruff findings were resolved. The focused rerun passed 40 cases before adding six more evaluations. The final suite includes [real worker and workflow tests](../../tests/test_p6a_runs.py). A solo Celery worker consumed a message through Redis and persisted a completed disabled-provider fallback. Duplicate deliveries produced one completion and one stale response. Simultaneous equivalent requests reused a single record. Other checks cover broker failure, stale retry, closure, suspension before publication, scoped access, CSRF, production denial, PostgreSQL mutation rejection and stable source pins after later optimization.

## Synthetic evaluation catalogue

[Executable evaluation cases](../../tests/test_p6a_evaluation.py) use synthetic records, independently specified expected amounts and adversarial doubles.

| Scenario | Automated result |
|---|---|
| Complete freight data | Six shipments yielded gross 600, shipment HHI 0.5 and on-time rate 1. All eight sections preserved. |
| Sparse charges, unidentified carrier, poor delivery coverage | Observed zero preserved separately from signed −2.123456. Unknown charge scope yielded null. One valid pair out of three remained distinct from three recognized statuses. |
| Unusual charges and overlapping findings | Two method hits retained. Exposure and nested anomaly stayed distinct with unavailable portfolio total. |
| Conditional allocation and unknown transition costs | Positive 50 remained conditional. Net stayed unestablished. |
| Infeasible case and infeasible baseline | Neither established an eligible reduction. |
| Adverse incumbent and zero | Signed −50 and zero preserved without positive reduction claims. |
| Empty register and absent optional sources | Zero findings remained distinct from omitted optimization and opportunity evidence. |
| Malicious source strings and provider output | Private labels and fingerprints stayed out of captured requests. Unsupported amounts, causality, currencies, periods, proof, classifications, identifiers and missing qualifications triggered validated fallback. |
| Unavailability and privacy | Timeout, refusal, malformed and oversized replies exercised fallback. Mock HTTP verified request path, strict schema, disabled storage and token metadata filtering. |

### Engine-only benchmark

The synthetic 20,000-row case included 111 carrier labels and a high-expenditure label outside P5B presentation limits. The selected leading carrier gross was 100,220. Projection and fact construction took 0.2731 s. The 34-fact JSON projection occupied 13,818 bytes. Plan validation took 0.0394 ms and disabled-provider fallback including request preparation took 0.3464 ms. Compact serialized evidence including the private mapping occupied 20,376 bytes. This is the JSON value prepared for persistence, excluding PostgreSQL storage overhead and separate request pins.

Single local timing sample. Input generation, prior analytics, database reads and writes, queue time, network, model inference and UI rendering are outside the measurement. Dense opportunity and multi-case capacity need further verification.

## Pre-acceptance decisions and handoff

Review D-055 through D-057. The controlled plan limits arbitrary claims while restricting narrative variety. Human reviewers still need to assess focus, operational relevance, commercial usefulness, coverage and wording. Vendor retention, small-group disclosure, live model compatibility, timeout behavior, provider pricing and interruption recovery require separate review. Ambiguous external timeouts can create duplicate usage after resubmission.

P6B should authorize and consume the exact stored interpretation, fact registry, origin, qualifications, omissions and private citation mapping for consistent web and PDF rendering. P7D should expose source selection, accessible citations, limitations and status. Both remain future work.

All P6A changes are local to the backend checkout and await owner review. The integration baseline has hosted CI evidence. P6A verification is local only.

## Owner acceptance and release gates

The owner accepted D-055 through D-057, the six contracts, the dedicated interpretation app and persistence, the approved projections and versions, all eight sections, strict validation, fallback, the offline-tested provider adapter and the 218-test checkpoint. Full-population selection continues to use the approved analytics. P5 remains feature-frozen.

The provider chooses an authorized focus and either investigation or validation. The backend renders facts, approved management guidance, hypotheses, recommendations and qualifications. Strict validation rejects arbitrary provider prose. The controlled plan restricts narrative variety and original consulting synthesis. Independent senior consulting reasoning has yet to be evaluated.

Preserve the allowlist, opaque references, private mapping, immutable identities, Decimal and missing values, signed results, solver proof, baseline feasibility, overlap, unknown transition costs, unavailable totals and visible origin and fallback reason. Keep raw records, identities, private labels, fingerprints, signatures and assumptions inside the authorized backend. External providers remain disabled by default. Preserve current provisional budgets. Encoded bytes estimate input size and do not measure tokens. Workspace concurrency does not cap global expenditure. Keep estimates separate from provider-reported usage.

| Phase | Deferred requirements |
|---|---|
| P6B | Reauthorize exact snapshots, reuse citations and approved projections, preserve origin and fallback reason in web and PDF, preserve qualifications, version reports consistently and coordinate controlled regeneration with P8. Preserve earlier completed interpretations. |
| P8/P9 | Global spend controls, entitlement-aware regeneration, live model verification, small-cohort safeguards, vendor retention and jurisdiction, timeout and interruption behavior, duplicate billable request risk and production provider/model selection. |
| P10 | Compare deterministic and live results for factual and financial accuracy, relevance, depth, actionability, uncertainty, clarity, prioritization, context sufficiency and value relative to inference cost. Material factual or privacy violations disqualify results. Consider richer synthesis only if this evaluation demonstrates a need. |

Hosted P6A verification is separate from local acceptance. Live operation and production readiness remain pending.

## P6A-C-FINAL local verification

The final local rerun passed 218 tests in 104.21 seconds with `uv run --locked --env-file .env pytest -q --tb=short`, including all 172 regressions and real Redis/Celery verification. All 37 focused evaluations passed in 1.73 seconds. CPython 3.13.18, dependency lock, Django checks, migration consistency and Ruff lint and format checks passed. Both PostgreSQL migrations were applied. The closeout made documentation changes only after the implementation checkpoint.

## 2026-12-12 · Integration checkpoint

Hosted Foundation CI passed for `b527754436b8444e6229be753737b0019681e11b` before integration. Claude’s review at `fbbbf4a` records the presentation requirements for future phases. The develop workflow is the separate integration gate. [Branch Foundation run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48132805417)
