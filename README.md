# BizAnalytic V2

> Transform logistics data into financially quantified operational decisions.

**Status:** Pre-development — Phase P0 pending verification  
**Repository:** `opencourse2020/bizanalytic-v2` (proposed private repository)  
**Production website (V1):** https://bizanalytic.com  
**Legacy reference:** https://github.com/opencourse2020/bizanalytic  
**Proposed staging:** `v2.bizanalytic.com`

## 1. Project overview

BizAnalytic V2 is a greenfield logistics analytics, decision intelligence, and consulting platform for small and medium-sized transportation and logistics businesses. It is intended to combine deterministic analytics, statistical methods, operations research, and AI-assisted interpretation to identify operational improvements and financially defensible savings opportunities.

V2 will have a new frontend and backend. V1 will remain operational and unchanged throughout development. Validated business knowledge and analytical methods may be selectively reused after assessment; legacy code is not automatically eligible for reuse.

The project is led by a domain expert with a PhD in Engineering Science specializing in logistics and quality, industry experience, and approximately 13 years of university teaching in operations management and supply chain management.

## 2. Product vision

The proposed platform combines three complementary offerings:

| Offering | Purpose |
|---|---|
| LogiFlex | Self-service freight performance analytics and decision support |
| Freight Spend Audit | Professional freight cost and operational improvement consulting |
| E-Commerce Shipping Audit | Parcel and shipping expenditure analysis and consulting |

The initial target market is US logistics SMBs, including carriers, trucking companies, freight brokers, freight forwarders, 3PLs, shippers, distributors, and e-commerce merchants. Final customer segmentation and commercial packages require owner approval in Phase P1.

### Proposed value proposition

- Turn shipment data into reliable, actionable performance insights.
- Identify cost and service improvement opportunities with transparent evidence.
- Quantify potential financial benefits under explicit operational assumptions.
- Provide consulting-grade reports and a pathway to professional advisory services.

## 3. Proposed release scope

| Capability | Priority |
|---|---|
| Public website, blog, methodology and sample reports | Essential |
| Authentication and organization-based access | Essential |
| CSV/Excel ingestion, mapping and validation | Essential |
| Deterministic freight analytics and scorecards | Essential |
| Constrained carrier allocation and scenario analysis | Essential, subject to data sufficiency |
| AI-assisted interpretation and report generation | Essential |
| Free diagnostics and advanced reports | Essential |
| Customer dashboard and opportunity center | Essential |
| Stripe billing and report entitlements | Essential |
| Consulting lead management and administration | Essential |
| Period comparison and savings realization tracking | Desirable |
| TMS integrations, forecasting and autonomous agents | Deferred |

All capabilities above are planned, not claims of completed V2 functionality. P1 will establish the approved release scope. A full TMS, freight marketplace, GPS tracking, native mobile apps, and custom-trained LLMs are outside the proposed initial release.

## 4. Analytical principles

1. Numerical facts must originate from validated data and reproducible computations, not unsupported LLM calculations.
2. Every material KPI must have a documented formula, unit, denominator, input requirements and missing-data policy.
3. Carrier comparisons must account for comparable lanes, modes, equipment and service requirements where data permits.
4. Optimization results must distinguish mathematical feasibility from operational feasibility.
5. Savings estimates must disclose baseline, scenario, period, assumptions, implementation costs where known, and uncertainty. Overlapping savings must not be double counted.
6. Insufficient data must produce an explicit limitation rather than a fabricated result.
7. Internal comparisons must not be represented as external industry benchmarks.
8. Reports must distinguish observed facts, hypotheses, recommendations and conditional estimates.

### Proposed processing pipeline

```mermaid
flowchart TD
    A[CSV or Excel upload] --> B[Mapping and validation]
    B --> C[Canonical shipment dataset]
    C --> D[Deterministic analytics]
    C --> E[Optimization scenarios]
    D --> F[Structured evidence package]
    E --> F
    F --> G[AI-assisted interpretation]
    G --> H[Schema and factual validation]
    F --> H
    H --> I[Reports and improvement opportunities]
```

The numerical reporting path should remain available when an AI provider is unavailable.

## 5. Proposed technical architecture

A modular Django monolith is the recommended starting architecture. Final dependency versions and module boundaries will be approved during P2.

| Layer | Proposed technology |
|---|---|
| Runtime | Python 3.12+ |
| Backend | Django 5.2 LTS |
| Frontend | Django templates, Bootstrap 5.3 |
| Interactivity | HTMX / Alpine.js where justified |
| Charts | Plotly.js or ApexCharts, selection pending |
| API | Django REST Framework where needed |
| Database | PostgreSQL |
| Background jobs | Celery and Redis |
| Analytics | Pandas, NumPy, SciPy, scikit-learn where justified |
| Optimization | PuLP / OR-Tools where justified |
| AI | Provider abstraction for Anthropic and OpenAI |
| Payments | Stripe |
| PDF export | WeasyPrint, subject to compatibility testing |
| Testing | pytest, pytest-django, Playwright |
| Deployment | Nginx, Gunicorn, systemd |
| CI | GitHub Actions |

## 6. Development team and ownership

| Role | Responsibility |
|---|---|
| Project owner | Business requirements, logistics methodology, commercial decisions, acceptance and release approval |
| Codex | Backend, architecture, database, analytics, optimization, AI, billing, security, testing and deployment |
| Claude Code | Visual identity, design system, templates, dashboards, charts, responsive design, accessibility and frontend integration |

### Collaboration rules

- Work from approved requirements and versioned interface contracts.
- Use separate Git worktrees or clones for concurrent agent work.
- Codex owns backend business logic; Claude Code owns frontend presentation.
- Neither agent may change a shared contract without documenting the impact and coordinating the change.
- Frontend mock data must conform to agreed contracts and must never appear in production customer paths.
- Each task must report files changed, decisions, tests, limitations, blockers and handoff instructions.
- Owner approval is required at phase gates and before production deployment.

## 7. Development roadmap

| Phase | Scope | Lead | Acceptance gate | Status |
|---|---|---|---|---|
| P0 | V1 knowledge extraction | Codex | Evidence-backed asset register and handoff approved | Pending |
| P1 | Product requirements and scope | Shared | Release scope and business rules approved | Pending |
| P2 | Architecture and foundation | Codex | Architecture, contracts and initial CI approved | Pending |
| P3 | Design system and prototypes | Claude Code | Core page designs approved | Pending |
| P4 | Accounts and organizations | Codex | Authentication and isolation tests pass | Pending |
| P5 | Ingestion, analytics, optimization and opportunities | Codex | Independent reference calculations pass | Pending |
| P6 | AI interpretation and reports | Codex | Structured, evidence-consistent reports validated | Pending |
| P7 | Frontend development and integration | Claude Code | Critical journeys work with real backend data | Pending |
| P8 | Billing and consulting | Both | Test-mode payments and lead workflows pass | Pending |
| P9 | QA, security and performance | Both | No unresolved release-blocking defects | Pending |
| P10 | Staging and pilot | Codex | Isolated deployment and pilot acceptance | Pending |
| P11 | Migration and production cutover | Codex | Owner approval, migration and rollback readiness | Pending |

The indicative schedule is 12 weeks, subject to scope, available time, verification results and infrastructure capacity. Statuses must be updated from actual completion evidence.

## 8. Current phase — P0 knowledge extraction

Execute Prompt P0-C before application development. V1 is a read-only reference. P0 authorizes documentation and synthetic validation fixtures only, not application scaffolding or production changes.

| Work package | Focus |
|---|---|
| WP1 | Repository baseline, features, business rules, workflows and data contracts |
| WP2 | Metrics, mathematical correctness, optimization, AI and reports |
| WP3 | Data model, migration, frontend, SEO, security and technical debt |
| WP4 | Intellectual asset register, reference datasets, infrastructure and Claude Code handoff |
| WP5 | Requirements seed, owner decisions and completion report |

Classify reusable assets as **Retain**, **Refactor**, **Rebuild**, or **Retire**, with provisional decisions where evidence is insufficient. Critical correctness, security, privacy and licensing issues override reuse scores.

Expected key outputs (not yet verified to exist):

- `docs/p0-discovery/EXECUTIVE_SUMMARY.md`
- `docs/p0-discovery/05_V1_ANALYTICS_CATALOG.md`
- `docs/p0-discovery/06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md`
- `docs/p0-discovery/07_V1_OPTIMIZATION_MODEL_CATALOG.md`
- `docs/p0-discovery/21_REUSABLE_INTELLECTUAL_ASSETS_REGISTER.md`
- `docs/p0-discovery/22_V1_REUSE_ASSESSMENT.md`
- `docs/p0-discovery/25_CLAUDE_CODE_HANDOFF.md`
- `docs/p0-discovery/26_V2_REQUIREMENTS_SEED.md`
- `docs/p0-discovery/27_OWNER_DECISION_REGISTER.md`
- `docs/p0-discovery/P0_COMPLETION_REPORT.md`

Stop after WP1 for owner review if using the approved checkpoint instruction. Do not advance to P1 without owner approval.

## 9. Proposed repository structure

```text
bizanalytic-v2/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── .gitignore
├── .env.example
├── pyproject.toml
├── manage.py
├── config/
├── apps/
│   ├── core/
│   ├── accounts/
│   ├── organizations/
│   ├── ingestion/
│   ├── analytics/
│   ├── optimization/
│   ├── intelligence/
│   ├── opportunities/
│   ├── reports/
│   ├── billing/
│   ├── consulting/
│   ├── notifications/
│   └── marketing/
├── templates/
├── static/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── fixtures/
├── docs/
│   ├── p0-discovery/
│   ├── product/
│   ├── architecture/
│   ├── contracts/
│   ├── analytics/
│   ├── design/
│   ├── decisions/
│   └── deployment/
├── deploy/
└── .github/workflows/
```

This is a target structure, not an inventory of existing files. P0 must not create application modules. P2 will finalize the structure.

## 10. Getting started — discovery only

Prerequisites: Git, authorized access to both repositories, and Codex. Create the private V2 repository with an initial README commit before cloning it. The following PowerShell commands assume `C:\Projects` exists and the target clone directories do not already exist.

```powershell
Set-Location C:\Projects
git clone https://github.com/opencourse2020/bizanalytic.git bizanalytic-v1
git clone https://github.com/opencourse2020/bizanalytic-v2.git bizanalytic-v2
Set-Location bizanalytic-v2
git switch -c docs/p0-knowledge-extraction
```

Open Codex in the V2 workspace and provide Prompt P0-C with the actual local paths. The V1 clone must remain unchanged; a normal Git clone is not technically read-only, so enforce read-only access where practical and verify its Git status before and after assessment.

No Django installation, database migration, environment initialization or server startup is required for the initial documentation phase. Application setup instructions will be added after P2 establishes the actual dependencies and configuration.

## 11. Git workflow

- `main`: approved releases only.
- `develop`: integrated development, established in P2.
- `docs/p0-knowledge-extraction`: discovery documentation.
- `backend/*`: Codex implementation branches.
- `frontend/*`: Claude Code implementation branches.
- `release/*`: release candidates.
- `hotfix/*`: authorized urgent fixes.

Use pull requests, review changes, and require relevant tests before merging. Never push directly to `main`. Remote pushes and production changes require owner authorization. Do not commit credentials, customer data, environment files or complete V1 copies.

### Shared documentation contracts

Planned files include `AGENTS.md`, `CLAUDE.md`, `PRODUCT_REQUIREMENTS.md`, `ARCHITECTURE.md`, `DATA_MODEL.md`, `API_CONTRACTS.md`, `TEMPLATE_CONTRACTS.md`, `DESIGN_SYSTEM.md`, `METRIC_CATALOG.md`, `REPORT_SCHEMA.json`, `DECISIONS.md`, `PROJECT_STATUS.md`, `HANDOFF.md`, and `BACKLOG.md`. Their canonical locations will be established in P2. `CLAUDE.md` should reference shared engineering rules rather than duplicate or contradict them.

## 12. Testing and quality gates

- Independently calculated synthetic fixtures for material KPIs and optimization scenarios.
- Unit and integration tests for business rules, ingestion, billing and report generation.
- Organization-level authorization and private file-access tests.
- AI schema validation, evidence consistency and provider failure handling.
- Stripe test-mode webhook, idempotency and entitlement tests.
- Browser tests for critical customer journeys, responsive layouts and accessibility (target WCAG 2.2 AA).
- Performance tests against agreed resource budgets and representative dataset sizes.
- Backup restoration and migration rehearsal before release.

No test pass counts or coverage claims are available until tests are actually executed. Release requires owner acceptance and resolution of release-blocking defects.

## 13. Security and privacy

- Keep secrets outside version control; use environment-specific configuration and least-privilege credentials.
- Treat uploaded files as untrusted; enforce size, type and content validation.
- Keep customer files private and enforce object-level authorization.
- Minimize sensitive data sent to AI providers and exclude secrets from logs.
- Validate AI output and escape untrusted content before rendering.
- Verify Stripe webhook signatures and handle duplicate events safely.
- Use synthetic data for development and staging unless separately authorized.
- Report discovered V1 secrets by location and category, never by value. Escalate urgent findings to the owner; remediation requires separate authorization.

## 14. Deployment strategy

V1 and V2 are intended to run on the same VPS during testing. This is conditional on a read-only capacity and configuration assessment.

| Resource | V1 | Proposed V2 |
|---|---|---|
| Domain | bizanalytic.com | v2.bizanalytic.com |
| Application | Existing installation | /srv/bizanalytic-v2/ |
| Runtime | Existing environment | Dedicated environment and service account |
| Database | Existing database | bizanalytic_v2 with dedicated user |
| Gunicorn | Existing service | bizanalytic-v2-gunicorn |
| Celery | Existing workers | Dedicated workers and queues |
| Redis | Existing configuration | Isolated instance or configuration after review |
| Media, logs, secrets | Existing paths | Separate private paths |
| Payments | Existing configuration | Stripe test mode |

Staging must be access-controlled, excluded from search indexing, use safe email settings, and have independent backups and resource limits. Redis key prefixes or logical databases alone are not security isolation.

### Production cutover

After approval, rehearse and verify data migration, back up V1, reconcile accounts and subscriptions, synchronize authorized data, switch Nginx routing (and DNS only if necessary), enable production integrations, and execute smoke tests. Preserve V1 as a protected rollback environment. Rollback must account for writes and payments created after cutover.

Do not deploy or alter V1 during P0. Actual VPS resources, database location, production settings and active subscriptions remain unverified.

## 15. Definition of done

A task is complete only when its acceptance criteria are satisfied, relevant tests are executed or omissions justified, documentation and contracts are updated, known limitations are disclosed, and required approvals are obtained. Agent-generated code is subject to review; it is not presumed correct.

## 16. Intellectual property and licensing

This project is intended for private commercial development. No open-source license is granted by this README. Formal licensing and ownership terms require owner approval. Verify third-party dependencies, purchased templates and visual asset licenses before reuse. Public availability of the V1 repository does not itself establish permission to reuse third-party assets.

## 17. Open decisions and limitations

The proposed staging domain, repository name, stack, pricing, target segmentation, organization roles, data contract, optimization constraints, AI providers and migration policy require confirmation at the relevant phase gates. The README is a planning baseline, not a substitute for the approved PRD or an audit of the live system.

**Next action:** Execute P0-C, review WP1, complete the evidence-backed discovery package, and obtain owner approval before P1.
