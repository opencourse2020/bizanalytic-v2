# P7A completion report · Production public website

**Final revision-3 checkpoint.** The public page now renders the approved corrected document and supplies its verified PDF. The accepted JSON and PDF live in `docs/samples/p6b-v2/B/`. The original F7 references and pending-page descriptions below document the earlier checkpoint. The current page retains noindex protection and sitemap exclusion. [Final acceptance evidence](../architecture/P7A_FINAL_ACCEPTANCE_REPORT.md)


**Status: FRONTEND OWNER-APPROVED — BACKEND INTEGRATION PENDING**

Date 2026-12-12 · Claude Code · branch `frontend/p7a-public-website` · authorized by P7A-CL, accepted under P7A-CL-CHECKPOINT. Specification: [PUBLIC_WEBSITE_SPECIFICATION.md](PUBLIC_WEBSITE_SPECIFICATION.md). Approved routing contract for Codex: [PUBLIC_WEBSITE_ROUTE_CONTRACT.md](PUBLIC_WEBSITE_ROUTE_CONTRACT.md).

The original P7A-CL verdict was "P7A FRONTEND COMPLETE — BACKEND INTEGRATION PENDING". The owner then accepted the frontend on condition that it is integrated. P7A is not closed until Codex's adapter lands and the pages are checked on real routes.

## Owner acceptance · 2026-12-12 (P7A-CL-CHECKPOINT)

The owner reviewed this report, the specification, the route contract and the handoff, and approved ten decisions. Codex's `backend/p6b-report-generation` branch is active and may allocate decision IDs that are not yet published. So no permanent `D-0xx` IDs were allocated here. The approvals are recorded under the dated entry "P7A owner acceptance" in [DECISIONS.md](../../DECISIONS.md), labelled P7A-D1 to P7A-D10. Permanent IDs are reconciled at integration.

| Label | Approved decision | Effect in this checkpoint |
|---|---|---|
| P7A-D1 | Accept the completed frontend implementation | Status above |
| P7A-D2 | Approve the public routing contract | Route contract marked owner-approved |
| P7A-D3 | Approve the shared public layout | `layouts/public.html` with `{% url ... as %}` link degradation |
| P7A-D4 | Approve the indexing architecture | Refinements added to the route contract (see below) |
| P7A-D5 | Approve the lightweight blog registry | In-code registry and template bodies; no CMS, no stored HTML |
| P7A-D6 | Approve the temporary advisory CTA fallback | Contact until P8B `advisory:inquiry` |
| P7A-D7 | Approve CSS-only progressive enhancement | Hero reveal and content never wait for JavaScript |
| P7A-D8 | Revise provisional pricing wording | "$49 per dataset" became "$49 one-time purchase", still marked Provisional |
| P7A-D9 | Require canonical sample integration | The sample page stays pending until the P6B canonical sample; no alternative evidence |
| P7A-D10 | Authorize controlled Git publication and integration | Commit and push of `frontend/p7a-public-website`. No merge into `develop` or `main`. |

**Changes made under this checkpoint:**

- **Pricing wording (P7A-D8).** The price now reads "$49 one-time purchase" and keeps its visible Provisional tag. "Per dataset" is gone from all of these:
  - the pricing component: unit, CTA note, comparison footer and plan description;
  - the pricing page: header lead, route card, section text and SEO description;
  - the LogiFlex page: hero, pricing heading and SEO description;
  - the homepage offering line.
- **Pricing FAQ.** "What does 'per dataset' mean?" became "What does the one-time purchase cover?". The answer defers what one purchase includes to the final prices. Entitlement units, free allowances, refunds, regeneration rights and dataset-version billing are still P8A decisions.
- **Indexing (P7A-D4).** The route contract now requires:
  - an explicit HTTPS canonical origin in production;
  - a mandatory non-production `X-Robots-Tag: noindex`;
  - sitemap exclusions;
  - staging access protection in P10.
  It also states that `robots.txt` is not a security control.
- **Page-level noindex.** The sample report, privacy and terms templates now force `noindex` while their content is pending, matching the sitemap exclusion. A new test covers it.
- **Tests.** The pricing test now asserts "one-time purchase" and the absence of "per dataset".
- **Screenshots.** `03-logiflex-1440.jpg` and `06-pricing-1440.jpg` were retaken with the corrected wording.

No page was redesigned. The design system, the public/private layout separation, responsive behaviour, CSS-only enhancement, keyboard navigation, synthetic provenance, evidence-qualified capabilities, the advisory fallback and the pending sample state are unchanged.

## What this verdict means

| Layer | State |
|---|---|
| Public templates, components, styles, SEO head, tests | Done and owner-approved. Published as `f2a332b` on `frontend/p7a-public-website`. [Hosted CI run 49022942908](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49022942908) passed, 247 tests. |
| Production routing (`config/urls.py`, views, `public_site` context processor, indexing controls) | **Not done.** Codex's adapter, specified in the approved route contract. Claude changed no Python, settings or URLconf. |
| `/` in the real app | Still renders `core/home.html` (the P2 page) until the adapter points `core:home` at `public/home.html` |
| Sample report content | Pending P6B. The page shows a truthful pending state. |
| Advisory inquiry | Pending P8B. Advisory CTAs fall back to `/contact/#advisory`. |
| Prices, legal text, company facts, blog publication | Owner inputs (P8 and pre-launch) |

## Git

- Synced with `develop` at `31126d1` (P6A) through the local merge commit `819a88f`. HANDOFF.md and PROJECT_STATUS.md conflicts were resolved by keeping both sides. Both files were checked as additions-only against both parents. No P6B change was merged; `origin/backend/p6b-report-generation` had no commits beyond `develop`.
- At the checkpoint, before committing, the state was re-verified:
  - `develop` was still `31126d1`;
  - `origin/frontend/p7a-public-website` was `2eec191`;
  - local `HEAD` was `819a88f`, 3 commits ahead: the merge `819a88f` and the two `develop` commits it brings (`b527754` P6A and its merge `31126d1`).
  The P7A checkpoint commit sits on top of these, and the push publishes all four. Nothing is merged into `develop` or `main`.
- Decision IDs: see "Owner acceptance" above. Labels are dated and provisional, and permanent IDs are reconciled at integration.
- Excluded from any commit, as before: `docs/design/preview/*.html`, `docs/design/preview/static/`, `docs/design/references/`, `deck/`.

## Pages

| Page | URL (proposed name) | Template |
|---|---|---|
| Homepage | `/` (`core:home`, exists) | `public/home.html` |
| LogiFlex | `/logiflex/` (`public:logiflex`) | `public/logiflex.html` |
| Freight Advisory | `/freight-advisory/` (`public:freight_advisory`) | `public/freight_advisory.html` |
| E-commerce Advisory | `/ecommerce-advisory/` (`public:ecommerce_advisory`) | `public/ecommerce_advisory.html` |
| Pricing | `/pricing/` (`public:pricing`) | `public/pricing.html` |
| Sample report | `/sample-report/` (`public:sample_report`) | `public/sample_report.html` (pending state) |
| About | `/about/` (`public:about`) | `public/about.html` |
| Blog index | `/blog/` (`public:blog_index`) | `public/blog_index.html` |
| Blog article | `/blog/<slug>/` (`public:blog_article`) | `public/blog_article.html` + `blog/articles/*.html` (2 drafts) |
| Contact | `/contact/` (`public:contact`) | `public/contact.html` |
| Privacy, Terms | `/privacy/`, `/terms/` | `public/privacy.html`, `public/terms.html` (layouts, no legal text) |

The five marketing prototypes were moved with `git mv` into `templates/public/` and rebuilt; `components/advisory_service_page.html` was removed.

## Components

- **New:**
  - layout and head: `layouts/public.html`, `components/seo_head.html`;
  - CTAs and labels: `components/advisory_cta.html`, `components/sample_provenance.html`, `components/interpretation_origin.html`, `components/evidence_ref.html`;
  - shared graphics: `components/mark_yes.html`, `components/mark_no.html`, `components/icon_chevron.html`;
  - styles: `static/css/pages/public.css`.
- **Rewritten:** `public_nav.html`, `public_nav_links.html` and `public_footer.html` now use real routes, auth state, a POST sign-out and the no-JS menu fallback. `pricing_logiflex.html`, `pricing_service_card.html` and `advisory_engagement.html` lost their unsupported claims.
- **Reused unchanged:** tokens, base styles, `components.css`, the hero sheet, pipeline, anatomy card, house rules and offerings index.
- **Changed elsewhere:**
  - `layouts/base.html`: head blocks for SEO, and the stagger `<noscript>` hack removed;
  - `motion.css`: the hero reveal is CSS-only;
  - `app.js`: the stagger JavaScript removed;
  - `home.css`: header note only;
  - `docs/design/preview/render_previews.py`: marketing pages dropped, plus an empty URLconf so shared components render. It was re-run and all remaining P3 previews, including the advisory inquiry prototype with the new nav, rendered.

The catalogue is updated: [COMPONENT_CATALOG.md](COMPONENT_CATALOG.md#public-website-components-p7a).

## Backend dependencies (Codex)

1. Point `core:home` at `public/home.html`, and update `tests/test_foundation.py`, which asserts `b"BizAnalytic V2"` on `/`.
2. Add the `public` namespace with 11 `require_safe` routes, the blog views and registry, and `Http404` for unknown or unpublished slugs.
3. Add the `public_site` context processor (`indexable`, `canonical_origin`, `contact_email`), non-indexable by default.
4. Add the indexing controls in the approved route contract: `robots.txt`, a sitemap behind the indexing flag with its exclusions, the non-production `X-Robots-Tag: noindex` header and an explicit HTTPS canonical origin in production. Staging access protection follows in P10.
5. Later:
   - P6B supplies the sanitized `sample_report` context. Rendering it needs a follow-up template change once its shape is fixed.
   - P8B adds `advisory:inquiry`. The CTAs switch to it automatically.

## SEO

- Every page has a unique title and description, plus robots, canonical, Open Graph and Twitter tags (listed in the specification).
- Robots is `noindex, nofollow` unless `public_site.indexable`. A test covers this.
- Structured data appears only on a published, dated article (`BlogPosting`), so none is emitted today.
- The keyword-to-page mapping carries no search volumes.
- Five descriptions exceed 160 characters; noted for the owner's copy review.

## Accessibility (WCAG 2.2 AA target, no conformance claimed)

- **Without scripts:**
  - The hero no longer depends on JavaScript. All `<script>` tags were stripped from the homepage in the browser: all 5 hero lines rendered at full opacity, and the `h1` was visible.
  - The menu toggle is a real link to the footer site map, and the FAQs are `<details>`.
- **Mobile menu by keyboard, at 375 px:** Enter opens the offcanvas with `role="dialog"` and a label, and focus moves inside. The current page is highlighted. Escape closes it and returns focus to the toggle.
- **Reduced motion:** the movement (hero reveal, sheet rise, learn-more and FAQ chevrons, offcanvas slide) is switched off under `prefers-reduced-motion: reduce`; short color-only hover transitions remain. This was **checked by reading the CSS, not by browser emulation**, because the pane cannot emulate the media query.
- **Not done:** no screen-reader session, no automated axe or Lighthouse run and no contrast re-measurement. P3 token contrast is reused. These belong to P9.

## Performance

No new dependencies, fonts, trackers or third-party requests. Measured uncompressed sizes:

| Item | Bytes |
|---|---|
| Homepage HTML | 23,731 |
| LogiFlex HTML | 27,724 |
| Pricing HTML | 23,413 |
| Article HTML | 10,669 |
| Local Bootstrap CSS | 232,803 |
| Bootstrap JS | 80,721 |
| Project CSS | 105,874 |
| `app.js` | 6,109 |

Compression, caching, Core Web Vitals and Lighthouse were **not measured**: the harness is a development server, so those belong to P9/P10.

## Tests and checks

All commands ran from this worktree under `config.settings.test` on 2026-12-12. The table shows the re-run at the owner checkpoint, after the pricing correction. At the first P7A run, the P7A tests were 26 passed and the full suite 173 passed with the same 71 database errors.

| Check | Result |
|---|---|
| `uv lock --check` | Resolved 35 packages, lock consistent |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 127 files already formatted |
| `manage.py check` | No issues |
| `makemigrations --check --dry-run` | No changes detected (no models touched) |
| Template compilation (`get_template` on all 47 files under `templates/`) | All compiled |
| `pytest tests/test_p7a_public.py` | **29 passed** (26 plus 3 pending-page noindex cases) |
| `pytest` (full suite, local) | 176 passed, 0 failed, **71 errors**. All 71 are `django.db.utils.OperationalError` (counted from `-rE` output): the local PostgreSQL refuses the connection without a password. The database tests were **not executed** here. No authorized isolated PostgreSQL is available locally, and Codex's private credentials were not used. Hosted CI ran them. |
| Hosted CI on `f2a332b` ([run 49022942908](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49022942908)) | **247 passed**, including all database tests, with lint and format clean |

**What `tests/test_p7a_public.py` covers** (through the harness URLconf `tests/p7a_urls.py`, the executable form of the route contract):

- **All 13 public URLs:**
  - correct template and public layout;
  - one `h1` and one `title`;
  - description, `noindex` and canonical present;
  - `main-content` and `site-menu` present;
  - no duplicate IDs;
  - no empty, `#` or `.html` hrefs;
  - every in-page anchor exists and every internal path resolves;
  - none of the banned claim words appear in visible text.
- **HTTP methods and errors:** HEAD returns 200, POST returns 405, an unknown article returns 404.
- **Real-URLconf degradation:** the page renders with the project's actual URLconf; the register link is present and unrouted links are absent.
- **Indexing:**
  - the flag and the canonical origin;
  - the sample report, privacy and terms stay `noindex` even when the site is indexable.
- **Signed-in nav:** sign-out is POST with CSRF.
- **Sample report:** no dollar figures and no PDF link.
- **Pricing:**
  - only $0 and $49 appear, with "Provisional" and "Custom quote";
  - "one-time purchase" is present and "per dataset" is absent.
- **Advisory and contact:**
  - the advisory CTA falls back to contact, and there are no forms;
  - contact shows no email unless one is supplied.
- **Blog:**
  - the empty state renders;
  - drafts are `noindex` and undated;
  - published JSON-LD is escaped and parses.

## Browser verification

**Harness, not production routing.** The checks ran in the built-in browser against `docs/design/tools/p7a_preview/serve.py`: the real project, real templates and real `accounts` routes, with `ROOT_URLCONF` swapped for the harness. No production route serves these pages yet, so no "routed application" browser test was possible. The P3 static previews were not used for P7A pages.

| Width | Pages checked | Result |
|---|---|---|
| 375 × 812 | all 13 | No horizontal overflow (after the fix below), no duplicate IDs, one visible `h1`, 0 hidden hero lines |
| 768 × 1024 | 11 (all but one article and Terms) | No overflow, no duplicate IDs, one `h1` |
| 1280 × 900 | 11 (all but one article and Privacy) | No overflow |
| 1440 × 900 | 11 (all but one article and Terms) | No overflow |

Duplicate IDs and the `h1` count are also asserted for all 13 pages in pytest.

- **Fixed during the check:**
  - the homepage's visually hidden data table widened the 375 px layout viewport to 851 px, because `visually-hidden` on a `<table>` does not clip it; it is now wrapped in a hidden `div`;
  - two copy lines: "Fixed prices" contradicted the provisional price, and "questions freight buyers bring to us" implied a client history;
  - the pricing FAQ no longer defines what counts as a dataset for billing, an entitlement term left to P8.
- **Owner checkpoint re-check (pricing only):**
  - On `/pricing/` and `/logiflex/` at 1440 px, the plan unit, route card and comparison footer read "one-time purchase". "Provisional" is visible, "per dataset" is absent and there is no overflow.
  - On `/pricing/` at 375 px, the Advanced Analysis card wraps cleanly with no overflow.
  - `/sample-report/` emits `noindex, nofollow`.
- **Console:** no errors from site code. The single error logged came from my own audit attempt to frame the page, which the server correctly refused (`X-Frame-Options: DENY`).
- **CTA destinations:**
  - "Start free diagnostic" goes to `/account/register/`;
  - "Explore a sample report" goes to `/sample-report/`;
  - "Log in" goes to `/account/login/`;
  - the first three were observed in the browser's accessibility tree;
  - the advisory CTAs' fallback to `/contact/#advisory` is covered by pytest only.
- **Public/private separation:** public pages use the public layout only. Workspace links appear only for signed-in users (tested). No workspace data is rendered.
- **Signed-in pages:** not browsed, because sign-in needs the database. They are covered by the template test with an authenticated user.

## Screenshots

In `docs/design/screenshots/p7a/`, harness renders:

| File | Shows |
|---|---|
| `01-home-1440.jpg` | Homepage, desktop |
| `02-home-375.jpg` | Homepage, mobile |
| `03-logiflex-1440.jpg` | LogiFlex |
| `04-freight-advisory-1440.jpg` | Freight Advisory |
| `05-ecommerce-advisory-1440.jpg` | E-commerce Advisory |
| `06-pricing-1440.jpg` | Pricing |
| `07-sample-report-pending-1440.jpg` | Sample report, pending, desktop |
| `08-sample-report-pending-375.jpg` | Sample report, pending, mobile |
| `09-blog-index-1440.jpg` | Blog index |
| `10-blog-article-1440.jpg` | Blog article |
| `11-mobile-menu-open-375.jpg` | Mobile menu open |

They are viewport captures, scaled by the pane.

## Content integrity

- **Removed:** annualized and aggregate ranges, "estimated ranges", the prototype price tag, engagement models with implied deliverables, and outcome promises.
- **Not added:** no testimonials, customer counts, benchmarks, case studies, certifications, team or company facts.
- **Homepage figures:** these are the P5C engine's synthetic scenario figures and are labelled synthetic.
- **Obsolete app figures, not fixed** (P7B/P7D, D-047): `dashboard_prototype.html` and `opportunity_list_prototype.html` still show "$118K–$156K" and annualized impacts.

## Decisions

The five decisions proposed at P7A-CL are now owner-approved as P7A-D3 (layout), P7A-D4 (indexing), P7A-D5 (blog registry), P7A-D6 (advisory fallback) and P7A-D7 (CSS-only enhancement). See "Owner acceptance" above and the dated entry in DECISIONS.md.

## Blockers and next actions

- **Codex:**
  - build the routing adapter against the published frontend commit (items 1–4 above);
  - then the P6B canonical sample (P7A-D9) and the P8B inquiry;
  - reconcile the ten P7A labels to permanent decision IDs at integration.
- **Owner:** supply the inputs listed in the specification: legal text, contact address, About facts, P8A pricing and entitlement terms, and blog publication.
- **Claude, after the adapter lands:**
  - re-run the browser checks on real routes;
  - render the sample once its shape is fixed.

P7B is not started.
