# Project status

Updated 2026-12-08 for P5D-C-FINAL on `backend/p5d-opportunities`. P5C is owner-approved and integrated at `0137d0e` (D-042 and D-043). P2, P4, P5A and P5B are complete and owner-approved (D-025, D-029, D-033 and D-037). The integrated P4 baseline `bf910d4` passed hosted Foundation CI.

All reported local acceptance checks passed on the approved CPython 3.13.18 baseline. The results include 19 applied migrations, 22 passing PostgreSQL tests, live Redis worker execution, HTTP checks, and local workflow validation. The two documented HSTS warnings carry forward to production-specific verification in P9/P10. [P2 completion report](docs/architecture/P2_COMPLETION_REPORT.md)

The integrated P2 revision `f31076d` passed Foundation CI. The owner authorizes P3 and P4 once Git integration succeeds and the required CI checks pass there. Claude Code and Codex will use separate Git worktrees and share frontend/backend integration contract v1. [Shared contract](docs/contracts/FRONTEND_BACKEND_CONTRACT.md)

| Phase | Lead | Status | Gate |
|---|---|---|---|
| P0 Knowledge extraction | Codex | Complete and owner-approved | P1 preparation authorized in P1-S |
| P1 Requirements | Shared | Closed and owner-approved | All 11 product decisions recorded |
| P2 Foundation | Codex | Complete and owner-approved | Local acceptance checks passed |
| P3 Design system | Claude | In progress independently | Phase acceptance requires approved prototypes. |
| P4 Accounts and workspaces | Codex | Complete and owner-approved | Integrated into `develop` with passing hosted CI. |
| P5A Ingestion | Codex | Complete and owner-approved | Integrated at `2a730ab` with passing hosted CI. |
| P5B Deterministic analytics | Codex | Complete and owner-approved | [P5B verification](docs/architecture/P5B_COMPLETION_REPORT.md) |
| P5C Optimization | Codex | Complete and owner-approved | [P5C report](docs/architecture/P5C_COMPLETION_REPORT.md) |
| P5D Opportunity Intelligence | Codex | Complete and owner-approved locally | Hosted CI and integration pending. [P5D report](docs/architecture/P5D_COMPLETION_REPORT.md) |
| P5 Core Intelligence | Codex | P5A–P5D owner-approved | Initial-release feature freeze takes effect after successful P5D integration. |
| P6 AI and reports | Codex | Pending | Evidence consistency and report tests |
| P7 Frontend | Claude | Pending | Integrated responsive journeys |
| P8 Billing and consulting | Shared | Pending | Test-mode billing and lead flows |
| P9 QA and security | Shared | Pending | Release acceptance |
| P10 Staging and pilot | Codex | Pending | No V1 impact, pilot approval |
| P11 Migration and cutover | Codex | Pending | Rehearsal and owner authorization |

## P5D closeout

The [rule catalogue](docs/contracts/OPPORTUNITY_RULE_REGISTRY.md) covers ten opportunity families using completed analytics and optional optimization. PostgreSQL protects generation evidence independently of review events. The [evidence contract](docs/contracts/OPPORTUNITY_EVIDENCE_CONTRACT.md) separates signed scenario comparisons, observed exposure and supported conditional amounts. Production remains disabled. The owner approved D-044 through D-046, the four opportunity contracts and the six P7D interface requirements. See D-047 through D-049 for the freeze, interface requirements and deferred work.

The owner accepted 172 locally passing tests including 144 regressions and 28 new tests, PostgreSQL evidence protection and real Redis/Celery execution. Hosted P5D CI and integration are pending. The feature freeze covers P5A Data Intelligence, P5B Deterministic Analytics, P5C Mathematical Optimization and P5D Opportunity Intelligence once P5D is successfully integrated. See [closeout and phase handoff](docs/architecture/P5D_COMPLETION_REPORT.md#owner-acceptance-and-release-boundaries).

## P5C closeout

The integrated P5B revision `4065611` passed hosted CI. P5C uses PuLP 3.3.2 and CBC 2.10.3 for bounded integer allocations. All 144 tests passed, including 101 regressions and real Redis/Celery execution. Both PostgreSQL migrations, lock, Django and Ruff checks passed. P5C-C-FINAL accepts the four optimization contracts and the 43 new tests. See D-042 and D-043 for provisional limits and release requirements.

## P5B closeout

All 101 tests passed locally, including 69 regressions and a real analytics worker on Redis. Both PostgreSQL migrations, Django, the lock and Ruff checks passed. The owner approved the 76-definition [registry](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md), [evidence](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) and [interfaces](docs/contracts/ANALYTICS_INTERFACE_CONTRACT.md). No dependencies were added. PostgreSQL protects completed evidence. P5B-C-FINAL authorizes publication, integration after hosted checks and branch preparation after integration CI.

Evaluate anomaly coverage in the pilot. Label shipment-based HHI explicitly and keep completion distinct from carrier failure. Address commercial top-N projections before final report release. P5C requires complete authorized input and independently confirmed feasibility. Production analytics access stays disabled pending approved reporting and entitlements.

## P4 closeout

The owner accepted the P4 implementation, local verification and accounts/workspace contract. On CPython 3.13.18 and Django 5.2.20, all 39 tests passed, PostgreSQL migrations were verified, and Redis delivered the smoke task to a real Celery worker. Production email, trusted proxy configuration and rate-bucket maintenance are deferred to P9/P10. Retention and deletion policy await approval during launch preparation. P5A is authorized after P4 integration and successful hosted checks. [P4 completion report](docs/architecture/P4_COMPLETION_REPORT.md)

## P5A closeout

P5A-C-FINAL approves the ingestion implementation and all three contracts. All 69 local tests passed, including 39 regressions. PostgreSQL migrations and validation through actual Redis and Celery passed. The owner approved `shipment-v1`, its supported currencies and canonical units, strict directed lane eligibility, explicit acceptance of duplicate exclusions, and immutable ready versions. File limits are provisional until P9/P10 capacity testing. [P5A completion report](docs/architecture/P5A_COMPLETION_REPORT.md)

P5B may use only confirmed inclusive amounts to establish all-in eligibility. Unknown, exclusive and component-only amounts lack all-in eligibility. Preserve negative adjustments, disclose them separately and exclude them from gross charge metrics. Label gross observed charges accurately and distinguish them from net expenditure. P3 continues independently.

## P0 checkpoints
- [x] WP1 baseline, features, business rules, workflows, data contract — owner review before WP2
- [x] WP2 analytics, optimization, AI, reports — assessment delivered and carried into the final package
- [x] P0-C-FINAL greenfield consolidation and handoff — replaces the planned WP3–WP5 sequence
- [x] Owner approval of final P0 package
- [x] Separate owner authorization for P1 requirements preparation

## P1 checkpoint

The [approved package](docs/product/PRODUCT_REQUIREMENTS.md) includes shipment-level CSV and XLSX, advanced AI interpretation and professional PDF, basic About and blog, a one-time advanced purchase and two distinct advisory intakes. All decisions PD-01–PD-11 are recorded. Git integration and branch creation are prerequisites for P2.

## Historical P0 checkpoint · 2026-12-07 WP2 findings

The assessment used read-only V1 main at `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5` and started from V2 `adeb34e28c983a308239787b4d0db8e734c0a13f`. Independent calculations and isolated source probes expose conflicting service rates, pooled carrier mix bias, unsupported annualization and schema drift. The three recorded test outputs reproduced exactly. End-to-end reports, CBC, production and external AI remain unverified.

The owner must review eligibility, cost basis, compatible demand, scoring, financial evidence and report safeguards. All V2 recommendations remain proposals. Stop here. WP3 and implementation have not begun.

## Session update template
Date / agent / phase / branch / commit:

Completed and evidence:

Tests and actual results:

Blockers and risks:

Pending owner decisions:

Next authorized action:
