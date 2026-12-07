# Decision register

Approved means explicitly directed by the owner. Proposed means not yet authorized for implementation. Record changes as new entries referencing superseded decisions.

| ID | Status | Decision | Rationale / follow-up |
|---|---|---|---|
| D-001 | Approved | Greenfield V2 frontend and backend; preserve operational V1 | Avoid disruption and inherited debt |
| D-002 | Approved | Codex backend/deployment; Claude Code frontend | Separate responsibilities and coordinate contracts |
| D-003 | Approved | Test V2 on same VPS under temporary domain, then switch after approval | Capacity and isolation assessment required before deployment |
| D-004 | Owner-reported | main and docs/p0-knowledge-extraction branches established | Verify local and remote state |
| D-005 | Approved | P0 read-only extraction with WP1 review and final approval gate | Owner directed WP1 only and expressly requires approval before WP2. AGENTS.md requires approval before P1. |
| D-006 | Proposed | Django modular monolith, Bootstrap 5, PostgreSQL, Redis, Celery | Confirm in P2 |
| D-007 | Superseded | Organization-based accounts and structured opportunity intelligence | D-017 establishes a single-owner workspace and a basic evidence-based opportunity register. |
| D-008 | Proposed | v2.bizanalytic.com staging address | Owner to confirm temporary domain |
| D-009 | Proposed | develop integration branch and phase-specific branches | Confirm before parallel implementation |
| D-010 | Partially resolved | Pricing, entitlements, canonical data schema, analytics methods | D-017 sets product boundaries. Exact pricing and allowance values, schema and detailed methods belong to later phases. |
| D-011 | Open | Migration scope, VPS resources, billing and email isolation | Require evidence and later deployment authorization |
| D-012 | Approved | Consolidate WP1 and WP2 and conclude P0 with a greenfield product handoff | Owner direction in P0-C-FINAL supersedes D-005's work-package sequence. The P1 owner approval gate remains. |
| D-013 | Approved | Close P0 and record the approved documentation in a local commit | The owner approved the final P0 package and placed P1 on hold pending separate authorization. |
| D-014 | Approved | Prepare the P1-S product requirements and scope package | The attached owner brief authorizes documentation. P1 product approval and P2 authorization are separate. |
| D-015 | Superseded | Shipper-first LogiFlex with a free diagnostic, one-time advanced report and two scoped advisory offerings | D-017 records the final owner-approved launch scope and related decisions. |
| D-016 | Approved | Close P1 and record the approved requirements package in a local commit | The owner approved the package. Individual open decisions and P2 authorization remain separate. |
| D-017 | Approved | Close P1 and adopt product decisions PD-01–PD-11, including the modifications to PD-02 and PD-06 | P1-S-FINAL is the explicit owner approval. See the [approved decision register](docs/product/OWNER_DECISIONS.md). |
| D-018 | Approved with conditions | Authorize P2 after Git integration and creation of the appropriate implementation branch | P1-S-FINAL supplies phase authorization. A documentation commit, push or merge requires separate authorization. |

### D-012 · Revised P0 strategy

Use V1 as a read-only source of functional, commercial and analytical knowledge. Preserve prior evidence. End exhaustive legacy investigation and exclude legacy remediation. Design and implement V2 independently. Validate new V2 functionality against approved requirements and independent evidence. Detailed architecture belongs to P2, analytical design and validation to P5, AI and reporting validation to P6, and migration planning to P11. See the [approved completion report](docs/p0-discovery/final/P0_COMPLETION_REPORT.md) and the [open launch policies](docs/p0-discovery/final/08_OWNER_DECISIONS.md).

## New decision template
ID / date / status / owner approval reference:

Context and evidence:

Options and trade-offs:

Decision or recommendation:

Consequences, affected contracts and follow-up:

Supersedes:
