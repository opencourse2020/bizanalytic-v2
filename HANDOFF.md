# Cross-agent handoff

## Initial handoff
From: project planning / To: Codex
Phase: P0-C
Status: awaiting execution. V1 read-only; V2 documentation only. Owner reports main and P0 branches exist. Read governance files and P0-C prompt. Verify workspace paths and commit SHA. Complete WP1 and stop for review. Claude Code implementation is not authorized yet.

## Protocol
Append dated handoffs; preserve history. Receiving agent acknowledges contract versions and unresolved blockers before implementation. Never use handoff as authorization for a new phase or production action.

## Handoff template
- Date, sender, receiver, phase, branch, commit:
- Scope completed and evidence paths:
- Files changed / ownership boundaries:
- Contracts and versions (API, template context, data, metrics, report schema):
- Integration instructions and synthetic fixtures:
- Tests run and actual results:
- Known limitations, risks and blockers:
- Proposed decisions / approval references:
- Requested next action and acceptance criteria:
- Receiver acknowledgement:

## P0 to Claude handoff
Use the [greenfield frontend handoff](docs/p0-discovery/final/05_CLAUDE_CODE_FRONTEND_HANDOFF.md) after owner review. It covers terminology, journeys, screens, reports and states. Frontend implementation requires owner authorization.

## 2026-12-06 WP1 checkpoint

Codex completed the [WP1 documentation](docs/p0-discovery/README.md) on the discovery branch using V1 main at bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5. Owner review is pending. The draft shipment contract remains a proposal. Priority findings include report-detail ownership, quota handling and data semantics. After approval, use the WP1 catalogs and pinned source to begin WP2.

## 2026-12-07 WP2 checkpoint

Codex to project owner on `docs/p0-knowledge-extraction`. The owner explicitly approved WP1 in P0-C-WP2. The starting V2 revision was `adeb34e28c983a308239787b4d0db8e734c0a13f`. V1 main remained read-only at `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`.

- Review [WP2 completion and decisions](docs/p0-discovery/WP2_COMPLETION_REPORT.md), [documents 05–13 and catalogs](docs/p0-discovery/README.md) and the [opportunity proposal](docs/p0-discovery/proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md). No application code or approved contracts changed.
- The [synthetic case package](docs/p0-discovery/reference-datasets/README.md) uses fixture version WP2-1. Three recorded outputs matched replay. The calculation probes reproduced a tuple error and an invalid-date failure. Fourteen allocation cases have independent answers. V1 solver and full application execution remain pending.
- Resolve the service clock, charge composition, segmentation and carrier constraints before relying on the figures. Retain the WP1 report-ownership warning. Treat AI output, fleet grades and annual savings as unvalidated. No provider call, account access, production operation, push or merge occurred.
- The next authorized action is owner review. Approval of this assessment and permission to begin WP3 remain pending. No handoff to implementation is implied.

## 2026-12-07 P0 final checkpoint

The owner replaced the planned WP3–WP5 sequence with a concise greenfield handoff in P0-C-FINAL and approved the final P0 package. See the [P0 completion report](docs/p0-discovery/final/P0_COMPLETION_REPORT.md), [requirements seed](docs/p0-discovery/final/07_V2_REQUIREMENTS_SEED.md) and [owner decisions](docs/p0-discovery/final/08_OWNER_DECISIONS.md). Existing WP1 and WP2 assessments remain historical evidence. Codex and Claude Code should coordinate shared contracts once implementation is authorized. P1 remains on hold pending a separate owner instruction.

## 2026-12-07 P1 closeout

The owner approved the P1 package and all 11 product decisions in P1-S-FINAL. Use the [approved PRD](docs/product/PRODUCT_REQUIREMENTS.md), [Claude Code brief](docs/product/FRONTEND_PRODUCT_BRIEF.md) and [decision register](docs/product/OWNER_DECISIONS.md). Preserve IDs and apply the approved priorities for CSV/XLSX, advanced AI interpretation with deterministic fallback, professional advanced PDF, and basic About and blog.

P2 is authorized after Git integration and creation of the appropriate implementation branch. This closeout prepares the P1 documentation for a separate commit authorization. Git integration and branch creation remain pending.

## 2026-12-07 P2-C · Codex to owner

P1 integration and branch creation are complete. Work is local on `backend/p2-foundation` from `2d42372`. Review the [completion report](docs/architecture/P2_COMPLETION_REPORT.md) and D-019–D-023. PostgreSQL migrations, 22 tests, real Redis worker, local HTTP checks, Ruff and actionlint passed. HSTS scope and preload remain open. Remote CI has not run here.

After owner authorization Claude Code can acknowledge [contract v1](docs/contracts/FRONTEND_BACKEND_CONTRACT.md) and follow the [P3 brief](docs/contracts/CLAUDE_P3_HANDOFF.md). P4 should build verified accounts, recovery and workspace isolation against the [ownership boundary](docs/architecture/DATA_OWNERSHIP.md). No new phase or Git publication is authorized by this handoff.

## 2026-12-07 P2 runtime upgrade · Codex to owner

The runtime pin moved from the original 3.12.0 environment to standard CPython 3.13.18 (D-024). Use uv 0.13.13 and the locked install. The [development guide](docs/architecture/LOCAL_DEVELOPMENT.md) covers the managed interpreter. All 22 tests passed with PostgreSQL and the real Redis worker returned `ok`. The frontend contract still applies. Owner review remains the next gate for P2 finalization and P3/P4.

## 2026-12-07 P2 closeout · Owner to Codex and Claude Code

P2-C-FINAL closes P2. The owner accepts the implementation and the documented local acceptance results, including all 22 tests on CPython 3.13.18. Remote GitHub Actions verification remains pending for the integrated `develop` revision. Production-specific verification is deferred to P9/P10. [P2 completion report](docs/architecture/P2_COMPLETION_REPORT.md)

After successful Git integration and CI verification on `develop`, Claude Code is authorized to begin P3 and Codex is authorized to begin P4. Each agent will use a separate Git worktree from the verified baseline and follow the existing ownership boundaries. Frontend/backend integration contract v1 is the shared development baseline. [Shared contract](docs/contracts/FRONTEND_BACKEND_CONTRACT.md) · [Claude Code P3 handoff](docs/contracts/CLAUDE_P3_HANDOFF.md)


## 2026-12-07 P4 checkpoint · Codex to owner and Claude Code

The integrated P2 base `f31076d` passed Foundation CI. P4 work is local on `backend/p4-accounts` with CPython 3.13.18. The PostgreSQL-backed suite passed all 39 tests and the real Redis worker smoke check passed. See [P4 verification and remaining decisions](docs/architecture/P4_COMPLETION_REPORT.md).

Claude Code can review the [additive accounts and workspace contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md) against shared contract v1. The backend supplies app-local verification markup. Keep the shared frontend work in its own worktree. P5A can use workspace foreign keys, scoped queries and the private file helper after owner approval. Hosted CI for P4 remains pending.


## 2026-12-07 P4 closeout · Owner to Codex and Claude Code

P4-C-FINAL approves the implementation, CPython 3.13.18 and Django 5.2.20 verification, all 39 passing tests, PostgreSQL migrations and actual Redis/Celery execution. The accounts/workspace contract is the approved P4 interface. [Completion report](docs/architecture/P4_COMPLETION_REPORT.md) · [Approved contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md)

P3 continues independently. After P4 passes hosted CI and integration into `develop` passes its required checks, reuse the backend worktree for `backend/p5a-ingestion` and await P5A-C. P5A can attach datasets to the approved workspace scope. Production mail, proxy configuration and maintenance go to P9/P10. Retention and deletion policy await owner approval during launch preparation.


## 2026-12-07 P5A checkpoint · Codex to owner and Claude Code

P5A uses the owner-approved P4 baseline at `bf910d4` in the backend worktree. Read the [P5A verification record](docs/architecture/P5A_COMPLETION_REPORT.md) for local results, limitations and owner review items. The frontend worktree remains separate.

P5B should consume only authorized ready versions and apply the coverage predicates described in the [analytical data contract](docs/contracts/ANALYTICAL_DATA_CONTRACT.md). P7C can integrate the documented forms and states through the [ingestion contract](docs/contracts/INGESTION_CONTRACT.md). P5B and implementation of subsequent phases await owner approval.


## 2026-12-07 P5A closeout · Owner to Codex and Claude Code

P5A-C-FINAL accepts shipment-v1 and the three P5A contracts. The owner accepted 69 local passing tests, including 39 regressions, PostgreSQL migration verification and actual Redis/Celery processing. The current currencies and canonical units are approved. The file limits are provisional until P9/P10 capacity testing. P3 continues independently. [Completion report](docs/architecture/P5A_COMPLETION_REPORT.md)

Ready versions are immutable. Keep strict directed lane eligibility and require explicit acceptance of duplicate exclusions. Confirmed inclusive freight costs establish all-in eligibility. Keep unknown, exclusive and component-only amounts outside all-in metrics. Preserve negative adjustments, disclose them separately and distinguish gross observed charges from net expenditure. [Approved analytical contract](docs/contracts/ANALYTICAL_DATA_CONTRACT.md)

After P5A integration and passing hosted CI on `develop`, reuse the backend worktree for `backend/p5b-analytics` and await P5B-C.

## 2026-12-07 P5B checkpoint · Codex to owner and Claude Code

P5B-C started from the approved, CI-verified P5A merge `2a730ab`. The local backend branch `backend/p5b-analytics` has [101 passing tests and real Redis worker evidence](docs/architecture/P5B_COMPLETION_REPORT.md). Review D-035 and D-036 before accepting P5B. No commit, push or merge was made.

P5C, P5D and P6 should consume [evidence-1](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) with [metrics-1](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md) after phase authorization. Review peer restrictions, provisional statistical thresholds, monthly comparisons and truncation. P7D can coordinate against [analytics interface v1](docs/contracts/ANALYTICS_INTERFACE_CONTRACT.md). Keep final frontend work separate and deployed access closed pending entitlement controls. Await owner approval.

## 2026-12-07 P5B closeout · Owner to Codex and Claude Code

P5B-C-FINAL accepts [metrics-1](docs/contracts/ANALYTICAL_METRIC_REGISTRY.md), [evidence-1](docs/contracts/ANALYTICAL_EVIDENCE_CONTRACT.md) and [analytics interface v1](docs/contracts/ANALYTICS_INTERFACE_CONTRACT.md). The owner accepted 76 definitions, 101 passing tests including 69 regressions, successful PostgreSQL migrations, database protection of completed evidence and actual Redis/Celery execution. No dependencies were added. [Verification and benchmark scope](docs/architecture/P5B_COMPLETION_REPORT.md)

Preserve the approved financial and weighted aggregation rules, exact matching and provisional screening thresholds. Assess anomaly coverage during the pilot. Explicitly label shipment-based HHI. Expenditure-based HHI remains optional future work. Completion rate does not measure carrier failure. Address commercially prioritized top-N projections before final report release. Keep production access disabled pending approved reporting and entitlement integration.

After hosted branch and integration checks pass, publish `backend/p5c-optimization` from the verified develop commit and await P5C-C. Never treat truncated groups as complete optimization inputs. Resolve full authorized observations and independently confirm operational feasibility. Monthly comparisons stay within one immutable version. Contract differences require commercial equivalence.

## 2026-12-07 P5C checkpoint · Codex to owner and Claude Code

The backend worktree uses `backend/p5c-optimization` from the verified P5B integration `4065611`. [P5C verification](docs/architecture/P5C_COMPLETION_REPORT.md) records 144 passing tests, both PostgreSQL migrations, real Redis/Celery and native Windows and Linux CBC results. Review D-040 and D-041. Changes remain local.

For P7D coordinate against the [private interface](docs/contracts/OPTIMIZATION_INTERFACE_CONTRACT.md). For P5D and P6 preserve [evidence](docs/contracts/OPTIMIZATION_EVIDENCE_CONTRACT.md) with its historical coverage, conditional assumptions, baseline violations and solver proof status. Independently supported operational inputs require a separate review record. Await owner approval.

## 2026-12-07 P5C closeout · Owner to Codex and Claude Code

P5C-C-FINAL accepts 144 passing automated tests, including 101 regressions and 43 new tests, both PostgreSQL migrations and actual CBC, Redis and Celery execution. [P5C verification](docs/architecture/P5C_COMPLETION_REPORT.md)

The owner approved allocation-1, scenario-1, optimization-1 and the optimization interface, including integer carrier allocation, independent verification and four-decimal rate precision. PuLP 3.3.2, CBC 2.10.3 and current resource limits are provisional. Linux CI, solver maintenance, licensing and deployment verification remain release requirements. Exact peer matching is approved subject to pilot coverage evaluation.

Level 2 conditional modeling is the normal self-service capability. Level 3 requires independently documented operational evidence. JSON scenario entry is temporary and P7D must provide a guided scenario configuration wizard. Exclude transition costs unless separately supported and preserve unknown implementation costs as unknown. Conditional differences never establish realized savings. Verify hard worker interruption recovery in P9/P10. Production access remains disabled pending approved reporting and entitlement integration.

Prepare `backend/p5d-opportunities` after hosted CI passes on the branch and integrated develop commit. Await P5D-C before implementation.
