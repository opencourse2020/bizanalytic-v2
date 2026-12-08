# P5D · Opportunity Intelligence Engine

2026-12-08 · Implemented, locally verified and owner-approved under P5D-C-FINAL. Backend worktree `D:/django/bizanalytic-v2-backend`, branch `backend/p5d-opportunities`, base `0137d0e8143f42c89d5c05a7cb19c1f0859eb41c` after approved P5C integration. See [P5C report](P5C_COMPLETION_REPORT.md) and D-042 / D-043.

## Implementation and methodology

The [opportunities app](../../apps/opportunities/) consumes one authorized completed analytical run and optionally up to four compatible optimization executions. It pins shipment-v1, metrics-1, evidence-1 and, when selected, allocation-1, scenario-1 and optimization-1. Full historical calculations reuse P5B eligibility, exact peers and monthly comparisons over the pinned READY population. No new dependencies or changes to upstream calculations.

- [Registry](../contracts/OPPORTUNITY_RULE_REGISTRY.md) covers OPP-01 carrier disparity, 02 lane unit deterioration, 03 reallocation, 04 accessorial exposure, 05 unusual charges, 06 shipment dependency, 07 promise misses, 08 modeled cost-service trade-offs, 09 gross and unit cost changes and 10 evidence gaps. Empty results, insufficient evidence and inapplicable rules are explicit.
- [Evidence contract](../contracts/OPPORTUNITY_EVIDENCE_CONTRACT.md) distinguishes historical exposures, descriptive differences, conditional reductions, conditional net and unquantified findings. A 50 modeled difference with supported 12.50 transition costs yields 37.50 conditional net. Missing costs leave net unknown. Zero and adverse results remain signed. Neither infeasible baselines nor infeasible cases establish a benefit. Negative adjustments are shown separately. No automatic annualization or realized benefit.
- Duplicate IDs collapse. Pairwise population and scenario checks record nested, overlapping, independent, unknown and mutually exclusive relationships. Aggregation is unavailable because additive financial scope has not been established.
- [Priority](../contracts/OPPORTUNITY_PRIORITIZATION_SPECIFICATION.md) gates review on evidence strength, declared targets and qualifying modeled impact. Stable ties use rule and finding IDs. Effort and strategic significance never substitute for evidence. Minimum three observations and 80% coverage are configurable provisional filters where applicable. Customer targets remain optional. P5B screening thresholds are unchanged.

## Persistence, security and execution

PostgreSQL 0001_initial creates Generation and Review with protected relationships, unique request signature, evidence-state constraint and review lookup index. 0002_protect_generation checks analytical ownership, rejects pin changes and completed updates, and checks review ownership, finding membership and event integrity. Supported workflows expose no deletion. Current status uses the latest review event, leaving evidence intact.

[Private routes](../contracts/OPPORTUNITY_INTERFACE_CONTRACT.md) enforce customer ownership, local/test gating, CSRF, escaped rendering and no-store caching. Celery receives only workspace, generation, actor and attempt identifiers after transaction commit. Workers claim once, recheck authority and pins before publication, reject stale attempts and persist safe failure codes. Repeating a failed or five-minute stale request rotates the token. Hard interruption still requires recovery rehearsal.

## Local verification

Commands below use uv 0.13.13 through `uvx --from uv==0.13.13 uv` in the backend worktree. Django 5.2.20 with PostgreSQL and local Redis. Synthetic data only.

| Command | Result |
|---|---|
| `uv lock --check` and `uv run --locked python --version` | 35 packages resolved, CPython 3.13.18 |
| `uv run --locked --env-file .env pytest -q --tb=short` before implementation | 144 passed in 60.93 s |
| `uv run --locked --env-file .env python manage.py makemigrations opportunities` then `uv run --locked --env-file .env python manage.py migrate opportunities --noinput` | Initial generated, SQL guards added, both applied |
| `uv run --locked --env-file .env python manage.py` with `check`, `makemigrations --check --dry-run`, `migrate --check`, `showmigrations opportunities` | No issues, model drift or outstanding migrations. Both marked applied |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed, 111 files formatted |
| `uv run --locked --env-file .env pytest -qs tests/test_p5d_rules.py --tb=short` | 20 passed in 2.39 s including the synthetic benchmark |
| `uv run --locked --env-file .env pytest -q --tb=short` after implementation | **171 passed in 113.89 s**, including all 144 regressions, 20 rule and 7 workflow cases |

[Rule tests](../../tests/test_p5d_rules.py) use independent expected amounts, boundary targets, mixed charge eligibility, monthly volume effects, suppression, screening, proof levels, cost support, projection privacy, overlap and caps. An initial assertion expected numeric 108 instead of the P5B decimal string 108.0. The test now verifies the serialized threshold. The method was unchanged.

[Workflow tests](../../tests/test_p5d_runs.py) include a real Celery solo worker with eager mode off and a unique Redis queue. It consumed a submitted generation and persisted a completed OPP-10 finding. A separate test binds actual P5C output to the correct case and signed difference. Two competing deliveries produced one completion and one stale result. Tests also cover retries, closure, mid-run suspension, unauthorized sources, CSRF, production denial, PostgreSQL update rejection and independent review history.

## Benchmark and remaining limits

The 20,000-row synthetic case with 111 carrier labels retained the last carrier's 110 mean against 100 despite P5B display limits. Generation including the compact size check took 0.684 s and produced 5,570 bytes with synthetic pins. Excludes P5B preparation, database reads and writes, broker and rendering. This is a single low-finding workload, not a production capacity guarantee.

Limits are 20,000 accepted rows, four executions, 250 unique findings, 8,000,000 compact bytes and a 60-second processing budget with 75-second Celery hard limit where supported. Reject oversized work as a whole. Pages show 20 results. Validate dense overlaps, memory, hard termination, queue recovery and deployment capacity in P9/P10. Pilot exact-peer and anomaly coverage. Commercial equivalence relies on customer confirmation. Documented costs use trusted internal settings with no customer cost-entry interface. No portfolio reconciliation across runs.

## Pre-acceptance handoff and Git checkpoint

Owner review requested for D-049 through D-051, the four contracts, thresholds, cost support and limits. P6A has an allowlisted projection for eventual interpretation. P6B must use the same immutable findings. P7D can use the temporary route contract for guided interfaces. Production remains disabled pending approved reporting and entitlement integration.

Five tracked files changed locally (three governance files, settings and routes). New files comprise the opportunities app, two test modules, four contracts and this report. No dependency or shared frontend changes. Nothing staged, committed, pushed or merged. Hosted P5D CI remains unverified. No P6 implementation started.

## 2026-12-08 · Updated verification after contract coordination

**Latest full result: 172 passed in 81.52 s** with `uv run --locked --env-file .env pytest -q --tb=short`. This includes 144 regressions, 20 rule tests and 8 workflow tests. The earlier 171-test run predates the additional reference test. Ruff check and format --check passed for the repository.

P5D checks constraint_version and input_reference against the authorized optimization model and scenario. The focused command `uv run --locked --env-file .env pytest -q tests/test_p5d_runs.py::test_pinned_cases_survive_newer_execution --tb=short` passed in 5.19 s. OPP-03 and OPP-08 retained their exact original execution, base and variation references, assumptions, level, proof, feasibility and financial classifications after a second execution completed. [Six coordination answers](../../HANDOFF.md) distinguish existing behavior from proposed P7D changes. No P5C or production interface changes.

## Owner acceptance and release boundaries

P5D-C-FINAL approves D-049 through D-051 (numbered D-044 through D-046 on the P5D branch before integration), all ten rules, opportunities-1, opportunity-evidence-1, rules-1, thresholds-1, ordinal prioritization and private opportunity interface v1. It accepts 172 locally passing tests including 144 regressions and 28 new tests, PostgreSQL migration and evidence protection, actual Redis/Celery execution and immutable execution and case references. The earlier 171-test checkpoint records the initial implementation. Hosted CI and successful integration remain pending. Production qualification belongs to later phases.

Preserve observed exposure, descriptive difference, conditional reduction, conditional net and unquantified findings. Keep signed zero and adverse scenario results, unknown implementation costs, separate negative adjustments, operational validation requirements, non-probabilistic evidence strength, ordinal priority and immutable analytical and optimization evidence. Preserve nested, overlapping, independent, unknown and mutually exclusive relationships. Automatic annualization, realized savings, unsupported recoverability, causal attribution and portfolio financial aggregation are outside the approved methodology. The provisional minimum of three observations and coverage of 8,000 basis points are engineering filters. Statistical significance and commercial materiality require separate evidence.

The owner approved all six future P7D interface requirements described in [HANDOFF.md](../../HANDOFF.md). These cover the backend scenario-1 adapter, exact Decimal conversion, readable labels using canonical groups, backend-owned offer terms, commercial screening pagination with private persistent drafts, and navigation to the exact authorized optimization execution and case.

| Phase | Deferred work |
|---|---|
| P6A | Privacy-filtered evidence preparation, approved scalar facts and opaque references, structured interpretation and validation, deterministic fallback. Keep private opportunity records inside the authorized application. |
| P6B | Commercially meaningful report projections. Show evidence strength, financial classification, effort and limitations. Preserve approved priority and the unavailable portfolio total. |
| P7D | Guided wizard, opportunity review and overlap navigation, exact-case navigation, percentage conversion, backend-owned offer choices and approved screening pagination. |
| P9/P10 | Dense populations, maximum findings and evidence limits, memory and processing capacity, hard interruption and queue recovery, solver deployment, exact-peer and anomaly coverage, and pilot validation of thresholds and materiality. |
| Future enhancements | Customer transition-cost entry and verification, cross-run reconciliation, customer-specific materiality policies and additional rules subject to customer validation and owner approval. |

After successful P5D integration, the Core Intelligence Feature Freeze declares P5A Data Intelligence, P5B Deterministic Analytics, P5C Mathematical Optimization and P5D Opportunity Intelligence feature-complete for the initial release. The freeze permits material correctness fixes, security fixes, integration adapters, approved presentation projections and release-blocking performance and reliability fixes. Any new analytical rule, metric, optimization model or financial methodology requires explicit owner approval.

## P5D-C-FINAL local verification

The closeout reran the full local suite on the approved implementation and got **172 passing tests in 75.09 s** with `uv run --locked --env-file .env pytest -q --tb=short`. The dependency lock resolved 35 packages, CPython was 3.13.18, Django reported no issues, both opportunity migrations were applied with no pending migrations or model drift, and Ruff lint and format checks passed. These results cover the backend worktree on `backend/p5d-opportunities` from base `0137d0e8143f42c89d5c05a7cb19c1f0859eb41c`. Hosted P5D CI and integration are pending.

## Integration checkpoint

Foundation CI passed on branch commit `6866e4e68ffd1d606fe628860918b067cfaa0e4c` before integration. Develop CI was pending when the merge was prepared. P3 retains D-044 through D-048. P5D moves to D-049 through D-054, preserving the approved content. [Branch Foundation run](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/48069678745)
