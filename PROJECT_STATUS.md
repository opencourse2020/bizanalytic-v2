# Project status

Updated 2026-12-07 on `backend/p2-foundation`. P2 is complete and owner-approved under P2-C-FINAL (D-025).

All reported local acceptance checks passed on the approved CPython 3.13.18 baseline. The results include 19 applied migrations, 22 passing PostgreSQL tests, live Redis worker execution, HTTP checks, and local workflow validation. The two documented HSTS warnings carry forward to production-specific verification in P9/P10. [P2 completion report](docs/architecture/P2_COMPLETION_REPORT.md)

Remote GitHub Actions verification of the integrated `develop` revision remains pending. The owner authorizes P3 and P4 once Git integration succeeds and the required CI checks pass there. Claude Code and Codex will use separate Git worktrees and share frontend/backend integration contract v1. [Shared contract](docs/contracts/FRONTEND_BACKEND_CONTRACT.md)

| Phase | Lead | Status | Gate |
|---|---|---|---|
| P0 Knowledge extraction | Codex | Complete and owner-approved | P1 preparation authorized in P1-S |
| P1 Requirements | Shared | Closed and owner-approved | All 11 product decisions recorded |
| P2 Foundation | Codex | Complete and owner-approved | Local acceptance checks passed |
| P3 Design system | Claude | Authorized after integration and CI | Start after `develop` passes required CI. Phase acceptance requires approved prototypes. |
| P4 Accounts and workspaces | Codex | Authorized after integration and CI | Start after `develop` passes required CI. Phase acceptance requires auth and isolation tests. |
| P5 Ingestion and analytics | Codex | Pending | Independent metric/model validation |
| P6 AI and reports | Codex | Pending | Evidence consistency and report tests |
| P7 Frontend | Claude | Pending | Integrated responsive journeys |
| P8 Billing and consulting | Shared | Pending | Test-mode billing and lead flows |
| P9 QA and security | Shared | Pending | Release acceptance |
| P10 Staging and pilot | Codex | Pending | No V1 impact, pilot approval |
| P11 Migration and cutover | Codex | Pending | Rehearsal and owner authorization |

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
