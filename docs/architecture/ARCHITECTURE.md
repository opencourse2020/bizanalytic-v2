# BizAnalytic V2 architecture · P2 review

One Django project serves HTML and runs background work from the same codebase. PostgreSQL holds durable state. Redis transports JSON tasks. Only core and accounts exist today. The [P1 decisions](../product/OWNER_DECISIONS.md) govern the roadmap below.

| Boundary and phase | Responsibility and owned data | Dependencies and interface |
|---|---|---|
| Core P2 | Runtime configuration, public liveness, temporary shell. No business rows | Django middleware, URL names, logging and storage |
| Accounts P2/P4 | Email identity, hashes and admin now. Verification and recovery later | Django auth, sessions and future notifications |
| Workspaces P4 | Single owner and access policy | Configured user, scoped queries and permission checks |
| Ingestion P5 | Private CSV/XLSX, mapping, versions and eligibility | Workspace access, one shipment grain and declared currency. Supply validated cohorts |
| Analytics P5 | Deterministic method versions, facts, units, coverage and exclusions | Eligible versions in, traceable evidence out |
| Optimization P5 conditional | Feasible scenarios and solver status | Comparable rates, capacity and service constraints. Withhold unsupported allocations |
| Opportunities P5 | Findings, actions, assumptions, effort, limits and conditional estimates | Consume facts and optional scenarios. Prevent overlapping benefits |
| AI interpretation P6 | Minimized input, references, validation and outcome | Consume approved evidence. Reject unsupported claims. Never originate numbers |
| Reports P6 | Versioned diagnostic and advanced snapshots, private PDFs | Shared facts, opportunities, optional narrative result and access policy. Preserve advanced web and PDF on AI failure |
| Marketing P3/P7 | Public offers, About, blog and clearly labeled samples | Approved public content, link to product and separate advisory paths |
| Billing P8 | Free allowance, one-time transaction and version-specific entitlement | Verify and deduplicate events. Expose access decisions to reports |
| Consulting P8 | Two advisory intakes, one staff queue and permission record | Accept independent inquiries. Require explicit consent for report context |
| Notifications P4–P8 | Transactional delivery attempts and deduplication | Accept committed events and minimal identifiers. No real transport in P2 |

## Runtime and trade-offs

Use standard CPython 3.13.18, pinned in `.python-version`, and [Django 5.2 LTS](https://www.djangoproject.com/download/) with Psycopg 3. Server-rendered Django templates and Bootstrap 5 keep one presentation boundary. PostgreSQL constraints protect identity across writers. Shared tables simplify migrations and require strict [workspace isolation](DATA_OWNERSHIP.md). The monolith keeps transactions local and allows separate worker resource limits. A single broker and queue minimize operational cost but long-running jobs could delay short ones. Measure before splitting.

Models express persistence and database invariants. Forms validate untrusted inputs. Views authenticate, authorize, call services and select responses. Put multi-step changes and transactions in domain services, reusable scoped reads in querysets or selectors. Templates render supplied facts. Use the ORM directly. Introduce APIs only for agreed clients. See the [contract](../contracts/FRONTEND_BACKEND_CONTRACT.md).

Use [Celery with Redis](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html) for validation, analysis, optional optimization, AI, rendering and notifications as those phases arrive. Enqueue after commit. Recheck ownership, make retries idempotent and persist business progress in PostgreSQL. P2 provides only a smoke task, JSON serialization and no result backend. `/health/live/` reports process responsiveness only. Monitor dependency and queue health separately before release.

## Security and operations

Local debug is loopback-only by convention. WSGI and ASGI default to production. Staging and production require a strong secret, explicit hosts, absolute separate roots, PostgreSQL settings and Redis URL. HTTPS redirect, secure session and CSRF cookies, host-specific HSTS, content-type protection, clickjacking denial, Django password validators and CSRF middleware apply. Forwarded scheme is trusted only with `TRUST_PROXY_HTTPS=1` after restricting direct connections and making the proxy strip and replace inbound headers. Review HSTS scope and preload with the domain owner. In-memory email prevents delivery. Application logs allow UTC timestamp, environment, severity, logger, code location, status and exception type only. Keep private details out of worker arguments, proxy logs and diagnostics.

P4 adds verification, rate limits, access auditing and deletion policy. P5 must bound file size, type, archive expansion and parser resources. P6 minimizes AI disclosure and validates references and rendering. P8 verifies webhook signatures and handles repeated and out-of-order events. Recheck dependencies and rehearse abuse and recovery scenarios before release.

P10 requires owner-approved capacity assessment and protected staging on a temporary TLS host with independent Nginx vhost, service account, directory, Python environment, Gunicorn and Celery services, secrets, database and role, dedicated Redis instance, storage and logs. Bind internally, restrict indexing and access, use test billing and isolated mail. Budget CPU, RAM, concurrency, disk and queue load against measured headroom. Test backup restoration, migrations, rollback and failure isolation. P11 requires separate cutover approval, reconciliation of writes, fallback routing and rollback rehearsal. No server configuration or DNS changes are included.
