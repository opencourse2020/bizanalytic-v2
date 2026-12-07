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


## 2026-12-07 P3 · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope completed and evidence:** design system, component library and 17 prototype pages. See the [P3 completion report](docs/design/P3_COMPLETION_REPORT.md), [design system](docs/design/DESIGN_SYSTEM.md), [component catalog](docs/design/COMPONENT_CATALOG.md) and [prototypes](docs/design/UX_PROTOTYPES.md).
- **Files changed / ownership:** only `templates/`, `static/` and `docs/design/`, plus this file and PROJECT_STATUS.md. The five tracked live templates (`400`/`403`/`404`/`500.html`, `core/home.html`) now extend `layouts/base.html` and use no context. No Python, settings, URL, dependency, CI or V1 change.
- **Contracts:** contract v1 acknowledged. The base layout is at `templates/layouts/base.html` with blocks `title`, `meta_description`, `extra_css`, `body_class`, `content`, `scripts`; fragments are in `templates/components/`. The P4 draft `docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md` was read from the `backend/p4-accounts` worktree (unmerged, read-only). The account prototypes follow its routes and fields.
- **Integration and fixtures:** prototypes are rendered to static HTML by `docs/design/preview/render_previews.py` and are not routed. Synthetic data uses one fictional workspace on the `.example` domain, labeled on every data view.
- **Tests run:** template rendering on Django 5.2.20, plus browser checks at 375, 768 and 1280 px (structure, contrast across all states, keyboard, dialogs, menus). The project `pytest` suite was **not** run. By inspection `test_landing` still finds "BizAnalytic V2".
- **Known limitations:** listed in section 9 of the completion report.

**Proposed contract changes (for Codex and owner; none implemented):**

1. **Account templates (P4).** No canonical account templates were created. After P4 merges, Claude Code proposes restyling `p4_accounts/*.html` and `p4_workspaces/home.html` in place:
   - Extend `layouts/base.html`.
   - Use the centered auth card for anonymous pages and the app shell for `settings`, `password_change`, `close` and workspace pages.
   - Keep Codex's file paths and context (`form`, `heading`, `next`, `validlink`, `invalid`, `detail`, `workspace`).
   - Render `form.non_field_errors` in `.bz-form-error-summary[role=alert]`, and field errors as `.invalid-feedback` with `aria-invalid` and `aria-describedby`.
   - Codex to confirm whether Claude Code may edit those app-local templates or whether they should move under `templates/accounts/`.
2. **App shell context.** The sidebar and topbar need:
   - `workspace.name`.
   - A display name from `user.get_full_name`, falling back to email. This matches `first_name`/`last_name` in the P4 draft.
   - The active section, passed as a template variable or set by each page.
   - Proposal: no new context processor. Each page passes `active` to `components/app_sidebar.html`.
3. **Navigation URLs.** Replace the prototype hrefs in `templates/components/` with route names once they exist: `accounts:login`, `accounts:register`, `accounts:logout` (POST form), `accounts:settings`, `workspaces:home`, plus future names for datasets, reports, opportunities, billing, pricing and the advisory pages.
4. **Advisory intake (PD-09).**
   - Two public paths, proposed as `/advisory/freight/` and `/advisory/ecommerce/`, each with its own form.
   - Shared fields: name, email, company, details, and an optional `share_report_consent` boolean (unticked by default; explicit permission).
   - Freight-only fields: `modes`, `annual_spend_band`. E-commerce-only fields: `monthly_orders_band`, `carriers_text`.
   - The bands are placeholders that need owner approval. No response-time promise appears on the confirmation page.
5. **Report and ingestion fields (P5/P6).** The prototypes assume:
   - Rows received, valid and excluded, with reasons.
   - Worksheet choice for multi-sheet XLSX.
   - Per-metric availability and reason.
   - Observed versus estimated flags with a sample size (n).
   - Delivery metrics measured only where promised and actual dates exist.
   - PDF state (`ready` / `generating` / `failed`) per report version.
   - Payment state per report entitlement.

   Codex to confirm or replace these in the P5/P6 contracts before P7.
6. **Pricing copy (P8).** The pricing page shows no amounts, allowances or refund terms beyond "Free", "One-time" and "Custom", and says they are not final.

- **Requested next action:** owner review of P3. Codex: acknowledge proposals 1–5 or counter-propose. No commit, push or merge has occurred; each needs owner authorization.
- **Receiver acknowledgement:** pending.

## 2026-12-07 P3 revision · Claude Code to owner

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner · P3-CL revision · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope:** the owner requested changes to the homepage, which looked AI-generated. Only `templates/marketing/homepage_prototype.html` was redesigned, and `static/css/pages/home.css` was added. The approved palette, light theme, system font, Georgia accent and synthetic workspace are unchanged. No contract, backend or Codex-owned file changed.
- **Evidence:** DS-10 and DS-11 in [DESIGN_SYSTEM.md](docs/design/DESIGN_SYSTEM.md), a homepage section in [COMPONENT_CATALOG.md](docs/design/COMPONENT_CATALOG.md), and the revision note and limitations in the [completion report](docs/design/P3_COMPLETION_REPORT.md).
- **Requested next action:** owner review of the revised homepage. A decision is also needed on whether to carry this art direction to LogiFlex, pricing and the advisory pages.

## 2026-12-07 P3 pricing architecture · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL pricing clarification · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope completed:** the hybrid pricing architecture (DS-12 in [DESIGN_SYSTEM.md](docs/design/DESIGN_SYSTEM.md)):
  - One central pricing page (`marketing/pricing_prototype.html`) with a self-service section (LogiFlex Free Diagnostic $0, Advanced Analysis $49 one-time, provisional) and a professional advisory section (Freight and E-commerce Advisory, custom quote, consultation CTAs).
  - LogiFlex `#pricing` reuses `components/pricing_logiflex.html`.
  - Both advisory pages gain `#engagement` from `components/advisory_engagement.html`.
  - No subscription plans and no per-service pricing pages.
- **Files changed / ownership:** only `templates/`, `static/css/` and `docs/design/`, plus this file and PROJECT_STATUS.md. No billing logic, routes, entitlements, models or settings were touched.
- **Supersedes** proposal 6 of the 2026-12-07 P3 entry: the pricing page now shows $0 and a provisional $49.

**Proposed contract changes (for Codex and owner; none implemented):**

1. **Route.** `/pricing/` with URL name `pricing` (for example `marketing:pricing`), rendering the central pricing page. In-page anchors: `#self-service` and `#advisory`. The LogiFlex page uses `#pricing`; the advisory pages use `#engagement`.
2. **Pricing context (P8).** Replace the hard-coded figures with server context so the plans component renders configured values. Proposed shape: `pricing.free_diagnostic` (`amount`, `currency`, `allowance_text`) and `pricing.advanced_analysis` (`amount`, `currency`, `unit` = "per dataset", `is_provisional`). When `is_provisional` is true, the template keeps `.bz-provisional-tag`. Codex owns the source of truth (settings, model or billing provider) and entitlements.
3. **Purchase CTA (P8).** "Get Advanced Analysis" currently links to sign-up. In production it should go to sign-up when anonymous, or to the dataset upgrade or checkout flow when signed in. The route and entitlement checks are Codex's.
4. **Advisory quote request.** "Request a quote" and "Request a consultation" reuse the PD-09 intake routes proposed earlier (`/advisory/freight/`, `/advisory/ecommerce/`). No new fields.

- **Owner decisions needed:**
  - The final Advanced Analysis price.
  - The free allowance wording.
  - The three engagement models per service and their quote bases (fixed quote, per project, per review period).
  - The scope boundaries ("Outside scope").
  - Whether "Ongoing review" is acceptable, or reads too close to a subscription.
- **Tests run:** template rendering on Django 5.2.20, plus browser checks at 375, 768 and 1280 px (no overflow, one `h1`, no duplicate IDs, contrast across all states). The project `pytest` suite was not run.
- **Requested next action:** owner review. Codex: acknowledge proposals 1–4 or counter-propose. No commit, push or merge has occurred.

## 2026-12-07 P3 motion and compact pricing cards · Claude Code to owner

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner · P3-CL motion pass · `frontend/p3-design-system` from `f31076d` · uncommitted.
- **Scope completed:**
  - Transitions from the transitions.dev skill (DS-13 in [DESIGN_SYSTEM.md](docs/design/DESIGN_SYSTEM.md)): hero texts reveal on five public pages; a learn-more chevron on every arrow link; panel reveal for prototype state switches; a success check on "processing complete" and the advisory confirmation; shimmer on two in-progress labels; and modal, accordion and off-canvas timing on the shared motion tokens.
  - New `static/css/motion.css`. Motion tokens were added to `tokens.css`, and the orchestration was added to `app.js`.
  - Pricing cards are more compact (owner request). Content is unchanged; the changes are spacing, the price figure size and the facts label column. Measured heights before → after:
    - Plan cards: 691 → 569 px at 1280 px, and 668/814 → 537/694 px at 375 px.
    - Service cards: 714 → 582 px at 1280 px, and 889 → 786/738 px at 375 px.
    - Advisory engagement columns: padding tightened.
- **Files changed / ownership:**
  - `static/css/` (`tokens.css`, `motion.css` new, `components.css`, `pages/home.css`).
  - `static/js/app.js`.
  - `templates/layouts/base.html` (stylesheet link and noscript fallback).
  - Prototype and component templates (hooks only; no copy changes).
  - `docs/design/` (preview audit runner wait raised to 800 ms).
  - Nothing backend, contract or Codex-owned changed.
- **Tests run:**
  - The preview audit at 375, 768 and 1280 px across all 17 pages: no failures (2,068 text nodes checked for contrast in all states).
  - Browser timing samples: the hero reveal settles by about 520 ms; the panel reveal runs 8 px over 400 ms and leaves no transform; the success-check stroke measures 31 units and draws fully; the shimmer pseudo-element has empty alt text; the modal dialog scales 0.96 → 1 over 250 ms and back over 150 ms (Bootstrap's backdrop fade follows, so it is fully dismissed after about 300 ms), and focus stays in the dialog; the chevron moves 2 px and rotates 8° on hover while links stay 44 px tall.
  - Reduced motion was checked by reading the code (every snippet has its guard, and `app.js` skips the panel reveal), not by emulating the setting in a browser.
  - The project `pytest` suite was not run.
- **Also adjusted:** the advisory confirmation check travels 12 px instead of the shipped 40 px, so it rises inside its 3.5 rem circle.
- **Known limits:**
  - Hero copy starts hidden until `app.js` runs. With scripting off, a `<noscript>` style shows it. If `app.js` fails to load while scripting is on, hero lines stay hidden, so keep `app.js` in the base layout in P7.
  - The transitions.dev library may be used in commercial products but not redistributed as a kit (see the header of `motion.css`).
- **Owner decision (2026-12-07):** approved the motion and the compact card heights.
- **Requested next action:** none for this revision. No commit, push or merge has occurred.

## 2026-12-07 P3 account prototypes on the approved P4 contract · Claude Code to owner and Codex

- **Date, sender, receiver, phase, branch, commit:** 2026-12-07 · Claude Code → owner, Codex · P3-CL · `frontend/p3-design-system` from `f31076d` · uncommitted. `develop` is at `bf910d4` (P4 merged); this branch has not been synchronized yet.
- **Contract:** the owner-approved [accounts and workspace contract](docs/contracts/ACCOUNTS_WORKSPACE_CONTRACT.md) (D-029) was read from `develop` (read-only, `git show`). No Python, settings, URLs, authentication logic or workspace authorization was changed, and no live account workflow was wired.
- **Scope completed:**
  - **`prototypes/auth_pattern_prototype.html`** now has one panel per signed-out route or state: log in, register, check email, resend link, verify link, verify failure (400), verified, reset request, new password, reset link invalid, reset complete, closure requested, and too many attempts (429, proposed).
    - Every form uses `method="post"` and `{% csrf_token %}`.
    - Field names match the contract exactly: `username` for the login email, `password`, `next`, `email`, `password1`/`password2`, `new_password1`/`new_password2`.
    - Copy stays generic, so no screen reveals whether an address has an account. The verify failure uses one message for a bad link and a wrong password.
  - **`prototypes/account_settings_prototype.html`** has separate panels for settings, change password, password changed and request closure, matching the three routes.
    - Field names: `first_name`, `last_name`, `old_password`, `new_password1`, `new_password2`, `password`.
    - The workspace row was removed, because settings views receive no `workspace` context.
    - Closure is now its own step with the current password. Its panel says sign-in ends and records are kept.
  - **Log out** is a POST form with CSRF everywhere: the sidebar, the mobile menu and the dashboard user menu. `button.bz-sidebar-link` and `.dropdown-item` buttons look the same as the old links. A prototype-only `data-bz-prototype-get` hook in `app.js` lets the static preview follow the form; remove it in P7.
  - New styles: `.bz-settings-links` and `.bz-card-danger`. `.btn-danger` and `.btn-outline-danger` now use danger-700.

**P7 integration plan (proposed; Codex to confirm):**

1. **Template ownership.** Restyle the functional templates in place rather than adding new names, so no view changes:
   - `p4_accounts/base.html` extends `layouts/base.html`.
   - `form.html`, `login.html`, `verify.html`, `reset_confirm.html`, `settings.html` and `notice.html` take the markup of the matching prototype panel.
   - `p4_workspaces/home.html` becomes the app shell.
   - Because the files live in the app-local `templates/` folders, Codex should agree which side edits them, or move them to the shared `templates/` tree with the same names.
2. **Context use.**
   - Read `form` fields and errors, plus `heading`, `next`, `validlink`, `invalid` and `detail`.
   - Read only `pk`, `name` and `status` from `workspace`, and only on workspace views.
   - Never print tokens, `uidb64` or reset URLs.
   - Analytics must not run on identity pages, since they are no-store and no-referrer.
3. **Per-route copy.** Views set `heading` ("Sign in", "Create account", …). The prototypes say "Log in" to match the public navigation. Proposal: the templates keep showing `{{ heading }}`, and Codex aligns the strings to the prototype copy ("Log in", "Create your account", "Verify your email", "Reset your password", "Choose a new password", "Request account closure"). Otherwise the frontend keeps the backend strings.
4. **429 page.** `IdentityRateLimitMiddleware` returns plain text today. Proposal: render a `429.html` template, styled like the error pages, with the generic copy in the prototype's "Too many attempts" panel. Keep `Retry-After` and `no-store`. This needs a small backend change by Codex.
5. **Generic 404.** Unauthorized workspace access already reuses `templates/404.html` ("Page unavailable"), which names no workspace or account. No change is needed.
6. **Navigation.**
   - Sidebar and user-menu log out: set `action="{% url 'accounts:logout' %}"` and drop `data-bz-prototype-get`.
   - "Account settings": `{% url 'accounts:settings' %}`.
   - Dashboard: `{% url 'workspaces:home' %}`.
   - Public "Log in" and "Start free diagnostic": `accounts:login` and `accounts:register`.
7. **Suspended workspace.** Settings stays reachable while a workspace is suspended. The app shell should then hide the workspace links and show a neutral notice. The P3 dashboard "payment restricted" state is the closest pattern. The status values need confirming against `workspace.status`.

**Synchronization with `develop` (needs owner authorization):**

- `develop` changes 42 files since `f31076d`. Only `HANDOFF.md` and `PROJECT_STATUS.md` overlap with this branch, and no template, static or design file does. `DECISIONS.md` gains D-026–D-029 with no overlap.
- Git will not merge into this uncommitted working tree, because both overlapping files have local edits. Proposed steps:
  1. Commit the P3 work on `frontend/p3-design-system` as one checkpoint.
  2. `git merge develop`. Keep both sides in `HANDOFF.md` and `PROJECT_STATUS.md` (develop's P4 entries first, then the P3 entries) and take develop's phase table.
  3. Re-render the previews, run `manage.py check` and the test suite, and rerun the browser audit.
- Nothing will be pushed.
- **Tests run:** the preview audit at 375, 768 and 1280 px on all 17 pages, and per-state checks of the account prototypes (one `h1` in every state, every input labelled, no duplicate IDs, log-out forms present). The project test suite was not run.
- **Requested next action:** the owner authorizes the checkpoint commit and the merge of `develop`. Codex confirms or counter-proposes items 1, 3 and 4.
