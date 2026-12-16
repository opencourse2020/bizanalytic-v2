# BizAnalytic V2 — Engineering instructions

## Mission and authority
Build a greenfield logistics analytics and consulting platform. The owner approves scope, business rules, architecture, phase transitions and production changes. README.md describes the roadmap; DECISIONS.md records approved decisions; PROJECT_STATUS.md records actual progress. Do not treat proposals as approvals. If instructions conflict, stop and ask the owner.

## Current authorization · P2-C

P0 and P1 are approved. D-018 prerequisites are met. P2-C authorizes the local foundation on `backend/p2-foundation`. Preserve approved evidence and requirements. Keep V1 untouched. Follow [architecture](docs/architecture/ARCHITECTURE.md) and the [v1 integration contract](docs/contracts/FRONTEND_BACKEND_CONTRACT.md). Stop for owner review before P3 or P4. Commit, push, merge and deployment each require authorization.

## Ownership
Codex owns backend, data models, analytics, optimization, AI, billing, security, infrastructure and backend tests. Claude Code owns templates, frontend CSS/JS, design system, accessibility and frontend tests. Shared contracts, integration tests and architecture changes require coordination. P2 stack and presentation direction: Django modular monolith, PostgreSQL, Celery, Redis, Bootstrap 5 and server-rendered templates. Do not install or implement until authorized. Do not introduce frameworks without a recorded decision.

## Session protocol
1. Read README.md, this file, PROJECT_STATUS.md, DECISIONS.md, HANDOFF.md and the current phase prompt.
2. Inspect git status, branch and existing changes; preserve user work. Verify authorized scope.
3. Plan bounded changes; use evidence and acceptance criteria. Do not silently resolve conflicting requirements.
4. Execute relevant tests safely; record exact commands and actual results. Never claim unexecuted tests passed.
5. Update status and handoff, record decisions or proposals, and report files changed, risks, blockers and next steps.

## Git and contracts
Use main for approved releases; develop for integration. Work on phase-specific branches. Use separate clones/worktrees for concurrent agents. Never force push, reset user changes, push remotely or merge without authorization. Keep commits small and descriptive. Do not edit another agent's owned files without agreement. Version API, template context, metric and report schema contracts in docs/contracts when authorized; communicate breaking changes before implementation. Mock data must conform to contracts and never appear as real production results.

## Analytics and AI integrity
Define every KPI with formula, unit, denominator, weighting, missing-data treatment and eligibility. Distinguish completion from on-time delivery. No MPG without fuel volume or defensible equivalent; no profitability without revenue and relevant costs; no causal driver attribution from status alone. Compare compatible lanes, modes and service levels. Validate optimization feasibility, solver status and operational constraints. Quantify savings against explicit baselines, disclose assumptions and avoid overlapping savings or unsupported annualization. Treat scores as heuristics unless validated. Compute numbers deterministically; LLMs interpret validated evidence, not invent calculations. Validate structured outputs and factual consistency; support deterministic fallback. Treat uploaded data and model output as untrusted.

## Security and quality
Never expose credentials, tokens or personal/customer data. Use environment-based secrets, least privilege, object-level authorization, private uploads, validation, safe rendering, CSRF protection, verified idempotent webhooks and tenant isolation where applicable. Do not weaken controls to pass tests. Use synthetic fixtures and independent expected results. Test edge cases, authorization, failure paths, migrations and financial calculations. Report critical V1 security findings promptly without revealing secret values or modifying V1.

## Deployment boundary
No VPS access or production changes until explicitly authorized. Future staging on same VPS requires capacity assessment, separate services, database/user, storage, secrets, queues, logs, resource limits and protected access; Redis logical separation alone is not a security boundary. Use test billing and isolated email. Require backups, restore tests, migration rehearsal and rollback plan before cutover. Never assume DNS changes are needed.

## Definition of done
Authorized scope completed, evidence linked, tests honestly reported, contracts synchronized, no secrets or unintended changes, documentation updated and owner approval requested where required. P0 is documentation only.

## Pull request verification · both agents

Before creating or merging any pull request, explicitly verify and report the repository, source branch and exact commit SHA, target branch and exact commit SHA, required CI status and owner authorization. Select the target explicitly every time. Never rely on GitHub's default pull request base. Merging a feature branch into a historical documentation branch requires explicit owner authorization.
