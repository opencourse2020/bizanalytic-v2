# Public website specification · P7A

Status: **frontend owner-approved, backend integration pending** (P7A-CL-CHECKPOINT, 2026-12-12). Written by Claude Code under P7A-CL. Routing, views, the `public_site` context processor and the indexing controls belong to Codex, as set out in the [route and context contract](PUBLIC_WEBSITE_ROUTE_CONTRACT.md). Results are in the [P7A completion report](P7A_COMPLETION_REPORT.md).

## Principles

1. **Real routes only.** Every link uses a Django named URL. A route that does not exist yet renders as no link (`{% url ... as %}`), never as a dead `href` or a 500.
2. **Content and navigation do not depend on JavaScript.** The hero animates in CSS only, the mobile menu falls back to the footer site map, and FAQs are `<details>`.
3. **Nothing the evidence cannot support.** No savings, annualized or aggregate impact, guarantees, benchmarks, customer counts, testimonials, case studies, certifications or invented company facts. Figures on public pages come from the P5C engine on synthetic data and carry a synthetic label.
4. **Public and private stay apart.** Public pages use `layouts/public.html`, never the workspace shell, and show no workspace data. Signed-in visitors get "Go to workspace" and a CSRF-protected POST sign-out.
5. **Non-indexable by default.** Every page emits `noindex, nofollow` until `public_site.indexable` is set in production after release authorization.

## Pages

| Page | URL | Template | Sections |
|---|---|---|---|
| Homepage | `/` | `public/home.html` | Hero ("Turn freight data into better business decisions."; Start free diagnostic → register; Explore a sample report); synthetic allocation sheet (P5C figures, "Fictional shipper · scenario"); the problem (5 questions); portfolio index (LogiFlex, Freight Advisory, E-commerce Advisory); how LogiFlex works in 5 steps (Upload, Readiness, Diagnose, Analyze, Advise); evidence and methodology (house rules and the anatomy of a result, with a hidden data table for the bars); closing band |
| LogiFlex | `/logiflex/` | `public/logiflex.html` | Hero with "Who LogiFlex is for" and "What it is not"; your data (files, required fields, what extra fields unlock, readiness); 11 analyses with what each needs and where it appears; what LogiFlex does not do; pricing (`#pricing`, shared component); FAQ; closing band |
| Freight Advisory | `/freight-advisory/` | `public/freight_advisory.html` | Hero with who it's for; 7 focus areas; 5-step process (`#process`): qualification, scope and data, assessment, recommendations, implementation; software and judgment; quote and scope (`#engagement`) |
| E-commerce Advisory | `/ecommerce-advisory/` | `public/ecommerce_advisory.html` | Hero with who it's for; 7 areas of work; advisory vs LogiFlex table marking what is not automated; 5-step timeline; quote and scope |
| Pricing | `/pricing/` | `public/pricing.html` | Header with two routes; Section A LogiFlex (`#self-service`): Free Diagnostic $0, Advanced Analysis "$49 one-time purchase", **Provisional** (P7A-D8; what one purchase covers is a P8A decision); Section B advisory (`#advisory`): two custom-quote service cards and quote steps; FAQ |
| Sample report | `/sample-report/` | `public/sample_report.html` | Provenance banner "Sample report · Synthetic data · Rule-based interpretation"; pending block (no figures, no PDF); 8-section outline marked provisional; closing band |
| About | `/about/` | `public/about.html` | Purpose, 6 working rules, the three offerings. No founding date, team, location, customer count, credentials or partners. |
| Blog index | `/blog/` | `public/blog_index.html` | Article list (category, date only when published, otherwise "Draft · not yet published"); empty state |
| Blog article | `/blog/<slug>/` | `public/blog_article.html` | Breadcrumb, meta line, h1, excerpt, body template, related offering aside. Drafts are `noindex` and undated. |
| Contact | `/contact/` | `public/contact.html` | Advisory route (`#advisory`): inquiry link once P8B routes it, else an approved email if supplied, else "Not yet open"; LogiFlex route: register, log in, sample, pricing. No form. |
| Privacy, Terms | `/privacy/`, `/terms/` | `public/privacy.html`, `public/terms.html` on `public/legal_base.html` | "In preparation" chip and pending block. No legal text is invented. |

Two original article drafts exist (`templates/blog/articles/`): "Comparing carriers fairly: why overall averages mislead" and "A fuel surcharge is not a fuel bill". They contain no statistics, citations, authors or dates and stay unpublished until the owner approves them.

## Components

New and changed components are listed in the [component catalog](COMPONENT_CATALOG.md#public-website-components-p7a). Reused from P3–P5C: tokens, buttons, the hero sheet, pipeline, anatomy card, house rules, offerings index, plan cards, comparison table, service cards and quote steps. Changed: `pricing_logiflex.html`, `pricing_service_card.html` and `advisory_engagement.html` lost unsupported claims (annualized and range language, deliverables, engagement models). Removed: `advisory_service_page.html`.

## Navigation

- Desktop (≥ 992 px): LogiFlex, Freight Advisory, E-commerce Advisory, Pricing, Sample report; Log in and "Start free diagnostic". Signed in: "Go to workspace" and Sign out (POST).
- Mobile: a "Menu" link to `#site-menu`. With JavaScript, Bootstrap opens an offcanvas dialog with the same links plus About, Blog and Contact. Without it, the link jumps to the footer site map.
- Footer (`nav#site-menu`): Offerings, Company (About, Blog, Contact), Account, Legal.
- Active page: `aria-current="page"` from `request.resolver_match.view_name`.

## SEO

Each page sets a title, a description, robots, a canonical URL, Open Graph (`og:site_name`, `og:type`, `og:title`, `og:description`, `og:url`, `og:locale`) and `twitter:card` through `components/seo_head.html`. There is no `og:image` until an approved image exists. Exactly one `h1` per page (tested).

Structured data appears only where it is factual. A `BlogPosting` (headline, description, `datePublished`, optional `articleSection`) is emitted only for a published, dated article. No `Organization` block until the owner approves the company facts it would carry. No `FAQPage` or `Product` markup, because prices are provisional.

The descriptions for the homepage, LogiFlex, both advisory pages and About run past 160 characters and may be shortened in search results. They are accurate; trim them during the owner's copy review if wanted.

### Keyword-to-page mapping

These are candidate search intents chosen from the page content. **No search volumes or difficulty were researched or are implied.** Validate them with a keyword tool before launch and adjust copy only where it stays truthful.

| Page | Primary intent | Supporting terms |
|---|---|---|
| `/` | freight analytics for shippers | transportation spend analysis, freight data analysis, carrier allocation |
| `/logiflex/` | freight analytics software | shipment data analysis, carrier performance analysis, freight spend analysis tool, CSV shipment upload |
| `/freight-advisory/` | freight consulting | transportation consulting, freight procurement support, carrier bid preparation, lane performance review |
| `/ecommerce-advisory/` | e-commerce fulfillment consulting | shipping cost consulting, parcel carrier selection, returns logistics, fulfillment partner review |
| `/pricing/` | freight analytics pricing | logistics consulting pricing, one-time freight analysis |
| `/sample-report/` | sample freight analysis report | freight spend report example |
| `/blog/comparing-carriers-on-comparable-loads/` | compare carrier costs | carrier cost per shipment, freight benchmarking within your own data |
| `/blog/fuel-surcharge-is-not-a-fuel-bill/` | freight fuel surcharge explained | fuel surcharge vs fuel cost |

### Indexing, robots and sitemap

The owner approved this architecture on 2026-12-12 (P7A-D4). Codex implements the backend controls. The full rules are in the [route contract](PUBLIC_WEBSITE_ROUTE_CONTRACT.md#indexing-controls-owner-approved-2026-12-12-codex-implements).

- **Off by default.** Every page emits `noindex, nofollow` unless `public_site.indexable` is set in production after release authorization.
- **Production origin.** Production canonical URLs use an explicitly configured HTTPS origin, never the request host.
- **Outside production.** Every non-production response carries `X-Robots-Tag: noindex`.
- **Sitemap.** It exists only when indexable. It excludes unpublished articles, the sample report while it is pending, and privacy and terms while their legal text is pending.
- **Template overrides.** The templates force `noindex` on these pending pages, whatever the flag. Each override is removed when approved content arrives.
- **`robots.txt`.** It is `Disallow: /` unless indexable. Once indexable, it allows public pages and disallows `/account/`, `/workspace/` and `/admin/`.
- **Staging (P10).** Staging needs access protection. `noindex` does not stop anyone from opening a page.
- **Not a security control.** `robots.txt` is a public request to crawlers, not authorization or privacy. Private pages rely on authentication and authorization.

## Accessibility

Target: WCAG 2.2 AA, proposed. **No conformance is claimed.**

- Skip link to `main#main-content` (focusable, visible focus).
- Landmarks: banner, Primary and Mobile navigation, main, contentinfo with a labelled Site navigation.
- Headings: one `h1`, sections in order.
- Charts: the hero sheet is a readable `article` whose figures are in text. The anatomy comparison bars are `aria-hidden` and backed by a visually hidden table.
- Capability table: a focusable, labelled scroll region on narrow screens.
- Keyboard: every control is a native link, button, `details` or form. The offcanvas moves focus into the dialog, closes on Escape and returns focus to the toggle (verified in the browser).
- Motion: movement (hero reveal, sheet rise, learn-more chevron, FAQ chevron, offcanvas slide) is switched off under `prefers-reduced-motion: reduce`, and content is static and visible. Short color-only hover transitions remain.
- Text and links keep the P3 token contrast. Status chips pair color with words.

## Performance

No new dependencies, web fonts, trackers, analytics or third-party requests. System font stacks. Uncompressed sizes measured on disk and from the harness:

| Asset | Bytes |
|---|---|
| HTML: homepage, LogiFlex, pricing, article | 23,731 · 27,724 · 23,413 · 10,669 |
| `bootstrap.min.css` (local) | 232,803 |
| `components.css` | 53,564 |
| `motion.css` · `home.css` · `public.css` · `tokens.css` · `base.css` | 14,327 · 14,678 · 14,011 · 5,835 · 3,459 |
| `bootstrap.bundle.min.js` · `app.js` (deferred) | 80,721 · 6,109 |

No compression, cache or Lighthouse figures were measured. The harness is a development server, and production delivery is Codex's (P9/P10).

## Content integrity

Removed from public pages in P7A: annualized and aggregate savings ranges, "estimated ranges" language, the prototype price tag, engagement models with implied deliverables, outcome promises and P3 placeholder copy. The tests fail if visible public text contains "annualized", "$118", "prototype", "lorem", "testimonial", "SOC 2", "ISO 27001", "GDPR" or "certified".

LogiFlex copy does not claim fuel efficiency without fuel volume, carrier profitability, verified overcharges, realized or guaranteed savings, automatic feasibility, or contract-rate discrepancy detection. Advisory copy promises no response time, savings, duration or deliverable.

**Not fixed in P7A (recorded for P7B/P7D under D-047):** `dashboard/dashboard_prototype.html` still shows "$118K–$156K" and "est. annualized". `opportunities/opportunity_list_prototype.html` shows the same range and annualized impacts ($46,000–$61,000, $12,000–$19,000). These are private-app prototypes, not public pages. Replace them with contract evidence when those phases are authorized.

## Owner inputs needed before launch

1. Privacy policy and terms text.
2. About copy beyond the current purpose statement (founder, company facts), if wanted.
3. A public contact address, or approval to wait for the P8B inquiry form.
4. Final LogiFlex price, free allowance and refund terms, and what one $49 one-time purchase covers: the entitlement unit, re-uploads, later dataset versions and regeneration rights (P8A).
5. Approval to publish each blog draft, with a date.
6. Confirmation of the eight sample-report section headings once P6B ships.
7. An approved social sharing image, if wanted.
