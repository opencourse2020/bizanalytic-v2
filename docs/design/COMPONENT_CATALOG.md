# Component catalog · P3

Every component below is CSS in `static/css/` plus markup conventions, usable from any Django template that extends `layouts/base.html`. "Shown in" names the rendered preview under `docs/design/preview/`. Components marked **styled, not demonstrated** have CSS but no prototype uses them yet.

## Layout and navigation

| Component | Markup / classes | Shown in | Notes |
|---|---|---|---|
| Base layout | `{% extends "layouts/base.html" %}`; blocks `title`, `meta_description`, `extra_css`, `body_class`, `content`, `scripts` | all | Skip link and asset loading built in |
| Skip link | `.bz-skip-link` → `#main-content` | all | Each page provides exactly one `<main id="main-content">` |
| Public nav | `{% include "components/public_nav.html" with active="logiflex" %}` (`logiflex`, `freight`, `ecommerce`, `pricing`, `sample`) | homepage, offering-detail, freight/ecommerce-advisory, pricing, advisory | Sticky; off-canvas below 992 px; `aria-current="page"` on the active link |
| Public footer | `{% include "components/public_footer.html" %}` | offering-detail, freight/ecommerce-advisory, pricing | The homepage keeps its own multi-column footer |
| App shell | `.bz-app-shell` > sidebar include + `.bz-main` | dashboard, report, ingestion, opportunities, account-settings | |
| App sidebar | `{% include "components/app_sidebar.html" with active="reports" %}` (`dashboard`, `reports`, `opportunities`, `advisory`, `billing`, `settings`) | same | Renders the desktop sidebar and the mobile off-canvas `#bzAppNavOffcanvas` |
| Menu button | `{% include "components/app_menu_button.html" %}` inside `.bz-topbar` | same | Hidden at ≥ 992 px |
| Topbar | `.bz-topbar` | same | Breadcrumb truncates with an ellipsis on narrow screens |
| Breadcrumbs | `<nav class="bz-breadcrumb" aria-label="Breadcrumb">`, last item `aria-current="page"` | app pages | |
| Page header | `.bz-page-header` with `h1` and muted lead | ingestion, opportunities, account-settings | `h1` clamps between h2 and h1 sizes |
| Responsive h1 | `.bz-h1` | dashboard, report, advisory | Same clamp outside a page header |
| Editorial type | `.bz-kicker` (+ `.bz-kicker-light` on navy), `.bz-display-h1`, `.bz-display-h2`, `.bz-lead`, `.bz-link-arrow` (+ `.bz-link-arrow-light`) | homepage, pricing, offering-detail, freight/ecommerce-advisory | In `components.css` since the pricing work (DS-11). The kicker is a micro label with a gold rule. The arrow link is 44 px tall and its arrow nudge is off under reduced motion. |
| Container | `.bz-container` | public pages | Max 1200 px |
| Section rhythm | `.py-6` | public pages | 3 rem, 4 rem at ≥ 992 px |
| Footer | `.bz-footer` | public pages | |

## Actions

| Component | Classes | Notes |
|---|---|---|
| Primary button | `.btn .btn-bz-primary` | One per view. Pill radius, blue-600. |
| Outline button | `.btn .btn-bz-outline` | Secondary actions. `.active` / `aria-selected="true"` turns navy-filled. |
| Ghost button | `.btn .btn-bz-ghost` | Tertiary actions and icon buttons; icon-only buttons carry `aria-label` |
| Danger outline / solid | `.btn .btn-outline-danger` opens the closure step; `.btn .btn-danger` confirms it. Both use danger-700 and the pill radius. | account-settings (close account) |
| Log-out button | `form.bz-logout-form[method=post]` with `{% csrf_token %}` around `button.bz-sidebar-link` or `button.dropdown-item` | app sidebar, mobile menu, dashboard user menu. POST only (P4 contract). `data-bz-prototype-get` is a preview-only hook; remove in P7. |
| State switch | `.bz-state-switch[role=tablist]` with `.btn-bz-outline[role=tab][data-bz-view-tab][data-bz-view-value]` | **Prototype device**, wraps on small screens. Panels use `[data-bz-view-panel][data-bz-view-value]`. A URL hash matching a value (e.g. `#ecommerce`) selects it on load. |

## Content containers

| Component | Classes | Shown in |
|---|---|---|
| Card | `.bz-card` | everywhere |
| Elevated card | `.bz-card .bz-card-elevated` | offering-detail, freight/ecommerce-advisory |
| Insufficient-evidence card | `.bz-card .bz-card-insufficient` | opportunities (third card) |
| Offer icon | `.bz-offer-icon` (`.bz-offer-card` is defined but unused since the homepage revision) | offering detail |
| Hero | `.bz-hero` | public pages except the homepage, which uses `.bz-home-hero` |
| Stat badge | `.bz-stat-badge` | unused since the homepage revision; kept for qualitative-only use |
| Section label / eyebrow | `.bz-section-label`, `.bz-eyebrow` | throughout |
| Error card | `.bz-error-page` > `.bz-error-card` (+ `.bz-error-code`) | error-400/403/404/500, home |

## Data display

| Component | Classes | Shown in | Notes |
|---|---|---|---|
| KPI tile | `.bz-kpi` > `.bz-kpi-label`, `.bz-kpi-value` | dashboard, report, ingestion | In the report, a null value renders `.bz-unavailable` at body size inside `.bz-kpi-value`, and tiles stack to one column below 576 px |
| KPI delta | `.bz-kpi-delta-favorable` / `.bz-kpi-delta-unfavorable` | dashboard | Prefer these to the legacy `-up` / `-down`, which are kept for compatibility |
| KPI unavailable | `.bz-kpi-unavailable` with `—` value | dashboard | Always states the reason. The P5B report uses `.bz-unavailable` text instead. |
| Status chip | `.bz-chip` + `-success`, `-warning`, `-danger`, `-info`, `-neutral` | dashboard, ingestion | Text label always present; color is secondary |
| Evidence badge | `.bz-evidence-badge` + `.bz-evidence-high`, `-moderate`, `-estimated` | opportunities, dashboard, homepage | |
| Synthetic tag | `.bz-synthetic-tag` | every data-bearing prototype | Required on illustrative figures |
| Table | `.table .bz-table` inside `.table-responsive` | dashboard, report, ingestion, pricing, offering-detail | Header cells use `scope="col"` |
| Chart figure | `figure.bz-chart-figure` with inline SVG (`role="img"`, `<title>`, `<desc>`) | unused since the P5B report rebuild | Kept for a chart that needs SVG; HTML/CSS data visuals (below) are preferred |
| Chart → table toggle | `button.bz-chart-alt-toggle[data-bz-toggle=chart-table][aria-controls][aria-expanded][data-show-label][data-hide-label]` + `.bz-chart-alt-table[hidden]` | dashboard (latest analysis) | Meets the 24 px target size |
| Data visual frame | `figure.bz-viz[aria-hidden=true]` > `.bz-viz-head` (`.bz-viz-title`, `.bz-viz-sub`, `ul.bz-viz-legend > li.bz-viz-key`), `.bz-viz-note`; `.bz-viz-narrow` caps width at 36rem | report, dashboard, opportunities | HTML/CSS only, no chart library. Hidden from assistive tech because a data table with the same figures is always present: visible below it in the report, behind the chart/table toggle elsewhere. Series color is set per mark with `--bz-viz-c`; text keeps text tokens. Hover detail via `[data-bz-tip]` (pointer only; hidden in print). |
| Column chart | `.bz-cols > .bz-col[style=--v] > .bz-col-value + .bz-col-bar`, `.bz-col-labels` | report (months), dashboard | One series over time from a zero baseline. `--v` is value ÷ largest value. A missing value prints "Not available" and draws no column. |
| Bar list | `ul.bz-bars > li.bz-bars-row > .bz-bars-label + .bz-bars-track > .bz-bar > .bz-bar-fill[style=--v] + .bz-bar-value`; `.bz-bars-single`, `.bz-bars-compact` | report (carriers, lanes), dashboard, opportunities dialog | Paired bars share one scale and are never stacked or summed: carrier and lane rows are not additive and unlabelled shipments are excluded. Below 576 px the label sits above its bars; `.bz-bars-compact` keeps short labels beside the bar. |
| Quartile strip | `.bz-qstrips > .bz-qstrip` with `.bz-qstrip-band[--a,--b]`, `-median[--x]`, `-mean[--x]`, `-rate[--x]`, `.bz-qstrip-axis` | report (charges per unit) | Middle half of shipments as a band, median tick, mean dot, weighted rate diamond above the band. Each strip has its own zero-based scale. |
| Evidence strength pips | `.bz-strength > i(.is-on)` inside `.bz-evidence-badge` | opportunities, dashboard | Decorative (`aria-hidden`); the badge text names the level. 3 high, 2 moderate, 0 insufficient. |
| Chart skeleton | `.bz-skel-cols > .bz-skeleton` | dashboard loading state | |
| Opportunity summary card | `.bz-opportunity-card` (navy) with `.bz-figure`, `.bz-figure-caption` | unused since the P5B report rebuild | **Retired for production (D-047):** it was built for annualized ranges. P7D opportunity presentation follows [section 6 of the report specification](REPORT_PROTOTYPE_SPECIFICATION.md). |
| Report section | `section.bz-report-section` with `h2` | report | Sections separated by rules |
| AI panel | `.bz-ai-panel` > `.bz-ai-label` | unused since the P5B report rebuild | Dashed border, kept apart from evidence; the unavailable variant uses gray. Reserved for P6A interpretation text in P6B/P7D, with the owner-approved origin label ("AI-assisted interpretation", "Rule-based interpretation", "Development test output"). See [section 7 of the report specification](REPORT_PROTOTYPE_SPECIFICATION.md). |
| Definition list | Bootstrap `dl.row` | opportunity modals, payment state, account settings | |

## Freight analysis (P5B evidence-1)

The report prototype is built from real `apps.analytics.engine.analyze` output on synthetic shipments. It renders the backend's decimal strings with one half-even rounding and never recalculates a figure. All styles are in the "Freight analysis" block of `components.css`.

| Component | Classes | Notes |
|---|---|---|
| Metric table | `table.bz-table.bz-data-table.bz-metric-table` with `th[scope=row]` label, `.bz-cap-id` metric ID, value, coverage ("n of accepted") and `td.bz-note-cell` | One row per metric-1 result. A null value shows `.bz-unavailable` and the backend's reason, never 0. |
| Data table | `.bz-data-table` on any `.bz-table` | Headers wrap and sit on the baseline, with a 5.5 rem floor (9 rem for the first column) so long measure names don't force sideways scrolling. The wrapper never scrolls vertically. `.bz-narrow-table` drops the floor for three-column tables. `.bz-lane-cell` gives lane names 12 rem. |
| Unattributed row | `tr.bz-row-unattributed` | The "No carrier label" or "Lane not identified" row under a grouped table. Gray, italic, and never added into the group rows. |
| Run scope | `dl.row.bz-run-scope` | Currency, period, record counts, charge, distance and clock bases, and definition versions. Named apart from the advisory `.bz-scope`, which is a different component. |
| Limitations | `ul.bz-limitations` | `evidence.limitations` verbatim, never paraphrased |
| Callout | `.bz-callout` | A blue rule for one distinction the reader must not miss, such as "Completion is not on-time delivery" |
| Layout example | `.bz-card.bz-layout-example` | A dashed card for content from a separate synthetic run. Its label says so. |
| Method legend | `dl.bz-method-legend` | Short definitions of the screening methods (IQR, MAD) under the findings table |

## Pricing (hybrid architecture, DS-12)

Self-service plans have fixed prices. Professional services are quoted. The two never share a component, so advisory can't drift into a plan tier. All styles are in `components.css`.

Cards use a compact rhythm (owner request, 2026-12-07): 1 rem padding (1.5 rem at ≥ 992 px), a 2.25–2.75 rem price figure, 0.35 rem feature rows and a 7 rem label column in service facts. Measured against the previous rhythm, plan cards are 18% shorter and service cards 18% shorter at 1280 px; content is unchanged.

| Component | Include / classes | Shown in | Notes |
|---|---|---|---|
| LogiFlex plans | `{% include "components/pricing_logiflex.html" %}`: `.bz-plan-grid` > `article.bz-plan` (+ `.bz-plan-featured`) with `.bz-plan-kind`, `h3.bz-plan-name`, `.bz-plan-for`, `.bz-plan-price` (`.bz-plan-amount`, `.bz-plan-unit`), `.bz-plan-note`, `ul.bz-plan-features`, `.bz-plan-cta` | pricing `#self-service`, logiflex `#pricing` | Free Diagnostic $0 and Advanced Analysis "$49 one-time purchase" (provisional; P7A-D8). The entitlement unit is not stated (P8A). The caller supplies the `h2`. No subscription plans. |
| Feature comparison | `.bz-plan-compare` > `table.bz-plan-table` with `caption`, `tr.bz-plan-group` (`th scope="rowgroup"`), `th scope="row"`, price `tfoot` | inside the LogiFlex plans include | Check marks are SVG `.bz-mark` with visually hidden "Included". A dash `.bz-mark-none` carries "Not included". Wraps to fit 375 px. |
| Provisional price | `.bz-provisional-tag` ("Provisional") | beside $49, plus a footnote under the table | Required on every unapproved price until P8. The free allowance reads "to be confirmed before launch". |
| Cross-sell | `aside.bz-crosssell` | inside the LogiFlex plans include | LogiFlex → Freight Advisory; a gold left rule |
| Pricing header routes | `nav.bz-pricing-jump` > `a.bz-pricing-jump-item` (+ `-people` on navy) | pricing | Two jump links that separate self-service from advisory at a glance |
| Section head | `.bz-pricing-section-head` (row with kicker + `h2` left, lead right) | pricing, offering-detail, advisory pages | |
| Advisory service card | `{% include "components/pricing_service_card.html" with service="freight" %}` (`freight`, `ecommerce`): `article.bz-service` with `.bz-service-kind`, `h3.bz-service-name`, `.bz-service-price` ("Custom quote"), `.bz-service-unit`, `dl.bz-service-facts`, `.bz-service-cta` | pricing `#advisory` (inside `.bz-pricing-people` and `.bz-service-grid`) | "Professional service · human-led", "Custom quote", who it's for and what it covers. The CTA comes from `advisory_cta.html`; a second link goes to the service page. P7A removed deliverable and outcome promises. |
| Quote steps | `ol.bz-quote-steps` | pricing `#advisory` | Inquiry → consultation → proposal → engagement |
| Quote and scope | `{% include "components/advisory_engagement.html" with service=service %}`: `section#engagement` with "Typically in scope" and "Outside scope" lists, the `advisory_cta.html` button and a link to `pricing#advisory` | freight-advisory, ecommerce-advisory | P7A replaced the three proposed engagement models with a scope statement; no durations, deliverables or prices. `advisory_service_page.html` was removed. |

## Public website components (P7A)

See the [public website specification](PUBLIC_WEBSITE_SPECIFICATION.md) for page structure. Page classes live in `static/css/pages/public.css`.

| Component | Include / classes | Notes |
|---|---|---|
| Public layout | `layouts/public.html` (blocks `seo`, `structured_data`, `page_css`, `main_class`, `main`) | Extends `base.html`; nav, `main#main-content`, footer; loads `home.css` and `public.css` |
| SEO head | `components/seo_head.html` (`title`, `description`, `noindex`, `og_type`) | Title, description, robots (noindex unless `public_site.indexable`), canonical, Open Graph, Twitter card. No `og:image` until an approved image exists. |
| Public nav | `components/public_nav.html`, `components/public_nav_links.html` | Links render only when their named route resolves (`{% url ... as %}`). Signed in: "Go to workspace" and a POST sign-out form. The "Menu" toggle is a link to `#site-menu`, enhanced by Bootstrap into an offcanvas dialog. |
| Footer site map | `components/public_footer.html` → `nav#site-menu` | The no-JS menu target. Offerings, Company, Account, Legal columns. |
| Advisory CTA | `components/advisory_cta.html` (`service`, `classes`) | "Request a consultation" to `advisory:inquiry` when routed, otherwise "Ask about a consultation" to `public:contact#advisory` |
| Sample provenance | `components/sample_provenance.html` → `.bz-provenance` | "Sample report · Synthetic data · Rule-based interpretation", `role="note"` |
| Interpretation origin | `components/interpretation_origin.html` (`origin`) | P6A origin chips: AI-assisted, rule-based, development test output, or unavailable |
| Evidence reference | `components/evidence_ref.html` (`ref`, `label`) | `a.bz-evidence-ref` to `#evidence-<ref>` |
| Marks and chevron | `components/mark_yes.html`, `mark_no.html`, `icon_chevron.html` | Shared SVGs with hidden text |
| Pending block | `.bz-pending` (+ `-compact`, `-kicker`, `-title`) | Truthful "not yet available" state for the sample, legal pages and contact |
| FAQ | `.bz-faq` > `details` / `summary` | Works without JS; chevron turn only under `prefers-reduced-motion: no-preference` |
| Lists and tables | `.bz-problem-list`, `.bz-focus-list`, `.bz-spec-list`, `.bz-fit-list`, `.bz-not-list`, `.bz-numbered-rules`, `.bz-outline`, `.bz-timeline`, `.bz-cap-table` (in focusable `.bz-cap-scroll`), `.bz-split-table` | Page structures for LogiFlex, advisory, about and sample pages |
| Article | `.bz-crumbs`, `.bz-article-*`, `.bz-prose` | Blog article layout; draft chip, no date until published |

## Homepage (`static/css/pages/home.css`)

Shared public styles. Since P7A `layouts/public.html` loads them on every public page. Promote a class to `components.css` only when an app page needs it (the kicker and arrow link were promoted for pricing).

| Component | Classes | Notes |
|---|---|---|
| Display type | `.bz-home-title`, `.bz-home-h2`, `.bz-home-lead`, `.bz-home-body` | Fluid `clamp()` sizes; one `.bz-accent-serif` word per heading |
| Proof line | `ul.bz-proof-line` | Plain facts about the offer, not statistics |
| Hero | `.bz-home-hero` | Gray-50 with a masked graph-paper grid; text contrast measured against the grid-line color (lowest 5.12:1) |
| Report sheet | `figure.bz-sheet-stack > article.bz-sheet` with `.bz-sheet-head`, `.bz-sheet-ref`, `.bz-sheet-title`, `.bz-ledger-figure`, `.bz-sheet-caption`, `svg.bz-sheet-chart` (`.bz-chart-bars`, `.bz-chart-avg`), `.bz-sheet-axis`, `dl.bz-ledger`, `.bz-sheet-foot` | A stylized excerpt of a report. It carries the synthetic tag. The rise animation (500 ms on `--ease-smooth-out`, 80 ms after the hero copy starts) runs only under `prefers-reduced-motion: no-preference`. |
| Pipeline | `ol.bz-pipeline` > `li` with `.bz-pipeline-step`, `.bz-pipeline-value` | File-to-finding steps showing the synthetic workspace's real figures; 1 → 2 → 4 columns |
| Estimate anatomy | `article.bz-anatomy` with `.bz-compare` rows and `ol.bz-annotations` | Evidence, sample, assumption and limit beside one estimate |
| House rules | `ul.bz-rules` | Hairline list with a teal dash |
| Offerings index | `ul.bz-index` > `li.bz-index-row.t-learn` with `.bz-index-num`, `.bz-index-name` (`h3 > a.stretched-link`), `.bz-index-tag`, `.bz-index-desc`, `.bz-index-arrow.t-learn-chevron` | The whole row is the link target. The focus ring draws on the stretched-link overlay. The chevron uses the learn-more hover on row hover and focus. |
| Advisory band | `.bz-home-band` with `ul.bz-band-links` | Navy split band; 44 px link rows |
| Footer heading | `h2.bz-footer-title` | Keeps the heading order valid in the inline footer |

## Forms and validation

| Component | Classes | Notes |
|---|---|---|
| Field | `.bz-field` > `label` + `.form-control` / `.form-select` + `.form-text` | Every input has a `<label for>`; help text linked with `aria-describedby`. A required field adds `<span class="bz-chip bz-chip-neutral">Required</span>` inside its label (or a radio group's legend). Resting border `--bz-control-border` (3:1 or better) |
| Field error | `.bz-field.has-error`; input `.is-invalid[aria-invalid=true][aria-describedby=<error id>]`; `.invalid-feedback` | advisory (email) |
| Error summary | `.bz-form-error-summary[role=alert]` with a heading | auth (login, verify failure); ingestion (upload 400, mapping 400 non-field errors, blocked review) |
| Settings rows | `ul.bz-settings-links` > `li` (label and help left, action right; wraps on narrow screens) | account-settings (Security) |
| Danger card | `.bz-card.bz-card-danger` (danger-600 border, danger-700 heading) | account-settings (close account) |
| Fieldset | `<fieldset>` + `<legend>` | advisory intake paths; ingestion charge basis, with a nested `.bz-subfieldset` for excluded charges |
| Consent checkbox | `.form-check` | advisory | Unticked by default, optional, states what is shared |
| Filter bar | `.bz-filter-bar` with labeled selects | opportunities | |
| File input | plain `input[type=file].form-control` with `accept` and help text | ingestion (upload) | A native control: keyboard and screen reader support come free; the old dropzone was dropped with the P5A rebuild |

## Feedback and status

| Component | Classes | Shown in |
|---|---|---|
| Alerts | Bootstrap `.alert-success` / `-info` / `-warning` / `-danger`, brand-tinted | account-settings, ingestion, report (PDF failed), dashboard (payment) |
| Live regions | `role="status"` for success and progress; `role="alert"` for errors | ingestion, auth, advisory, report |
| Stepper | `ol.bz-stepper` > `li.done` / `li.current` > `.bz-step-num` | ingestion |
| Progress | Bootstrap `.progress[role=progressbar]` with `aria-valuenow` and `aria-label` | report (charge components). Ingestion shows no percentage: the backend reports no progress. |
| Spinner | `.bz-spinner` (decorative, `aria-hidden`) next to status text | ingestion (validation pending), report (PDF generating) |
| Shimmer label | `span.t-shimmer[data-text="same text"]` around the in-progress words | ingestion ("Validating 1,310 source records"), report ("Preparing your PDF.") |
| Success check | `span.t-success-check[data-state="out"][aria-hidden]` with a 48-unit SVG check path; `.t-success-check-sm` inside alerts; `.bz-success-mark` for the round 3.5 rem well | ingestion (version ready), advisory (confirmation) |
| Skeleton | `.bz-skeleton` (sized inline), group `aria-hidden` + one visually hidden status message | dashboard (loading) |
| Empty state | centered `.bz-card` with icon well, one action and reassurance list | dashboard (first-time) |
| Modal | Bootstrap `.modal` with `aria-labelledby` | opportunities (evidence detail) |
| Off-canvas | Bootstrap `.offcanvas` (`.bz-offcanvas-nav` on the app) | all mobile navigation |
| Pagination | Bootstrap `.pagination`, brand-tinted; active item has `aria-current="page"` | opportunities |
| Accordion | Bootstrap `.accordion` | offering-detail, pricing (FAQ) |
| Dropdown | Bootstrap `.dropdown` | dashboard (user menu) |

## Account screens (P4 contract, D-029)

`auth.html` and `account-settings.html` hold one panel per contract route or state. Each HTML comment at the top maps a panel to its route name, so P7 can copy it into the matching `p4_accounts/` template. Field names follow the contract: `username` (the login email), `password`, `next`, `email`, `password1`/`password2`, `new_password1`/`new_password2`, `old_password`, `first_name`, `last_name`. Every form is POST with CSRF. Copy is generic on purpose: no screen says whether an address has an account, and the verify failure covers a bad link and a wrong password alike.

## Customer accounts, shell and dashboard (P7B, production templates)

The production templates replace the P3 account and dashboard prototypes. They override the P4, P5A and P6B app templates through `templates/` (DIRS before APP_DIRS), with no Python change. Styles are in `static/css/pages/app.css`. Menu behaviour is in `static/js/app.js`. Backend context gaps are listed in [P7B_BACKEND_HANDOFF.md](P7B_BACKEND_HANDOFF.md).

| Component | Template / classes | Notes |
|---|---|---|
| Identity layout | `layouts/identity.html`; `.bz-identity`, `.bz-identity-aside` (≥992px), `.bz-identity-card` | Signed-out flows. `noindex`. No account data. Sets no referrer meta (see H0). |
| App shell | `layouts/app.html`; `.bz-app-shell`, `.bz-sidebar`, `.bz-app-topbar`, `.bz-app-main`, `.bz-app-content` / `.bz-app-narrow` | Skip link to `main#main-content`. The sidebar `nav` and the mobile `nav` have separate labels. Breadcrumbs are an `ol`. |
| Workspace nav | `components/app/nav_links.html`; `.bz-sidebar-link` | Real named routes only. `aria-current="page"` marks the open route and `"true"` marks its section. Analyses, Reports and Opportunities are gated on `app_features` (H1). Account pages get the owner's active workspace from the context processor, so Datasets appears there too; it is absent for staff, suspended or no workspace. |
| Mobile menu / account menu | `details.bz-disclosure[data-bz-menu]`, `.bz-mobile-nav`, `.bz-account-menu`, `.bz-avatar`, `.bz-menu-item` | Work with JavaScript off. `app.js` adds one-open-at-a-time, Escape (focus returns to the summary) and click-outside. |
| Sign-out | `components/app/logout_form.html` | POST with CSRF. Never a link. |
| Form field | `components/app/form_field.html` | Label, `autocomplete`, `aria-describedby` (help and error), `aria-invalid`. Never echoes password values. |
| Error summary | `components/app/form_errors.html`; `.bz-form-error-summary[data-bz-error-summary]` | `role=alert`. Focused on load. Links to each invalid field. |
| Messages | `components/app/messages.html` | `role=alert` for errors, `status` otherwise. |
| Next action | `components/app/dashboard/next_action.html`; `.bz-next-action.is-warning/is-danger/is-success` | Renders `dashboard.attention` (or legacy `current`). Copy and CTA from the P5A state only. Actions open existing routes. A stale pending version offers "Retry validation" only when the adapter sets `retry_available`. |
| Processing status | `components/app/dashboard/processing.html`; `.bz-next-action.is-info`, `.bz-pending-dot` | Renders `dashboard.pending` as a status, not a task: "Checking your shipments", state chip, "View progress". No percentage. The dot is decorative and still under reduced motion. |
| Data readiness | `components/app/dashboard/readiness.html`; `.bz-facts`, `.bz-cap-list` | Renders `dashboard.ready`, independently of attention or pending work. Backend labels. A missing value is "Not available", never 0. With `show_actions` (other work in progress) it adds "Analyse this version" (only when `analysis_available`) and "View ready version" above the capability list. |
| Reports card | `components/app/dashboard/reports.html`; `.bz-latest-report` | Shown when `app_features.reports` is on. The latest report shows its own dataset version and links to its source dataset; earlier reports follow. Empty ("No saved reports yet") and unavailable (`role=status` notice) are distinct. No payment, entitlement, PDF or regeneration inference. |
| Getting started / side | `components/app/dashboard/getting_started.html`, `side.html`; `.bz-journey`, `.bz-format-list` | State A and the neutral page. Opportunities card only with `app_features`; "never added together". |
| State chip | `components/app/version_state.html` | Label from `get_state_display`, with an icon for ready, failed and pending. |
| History lists | `components/app/{dataset,version,report}_history.html`; `.bz-history*`, `.bz-empty` | Workspace-scoped context only. Dataset rows show "Latest: version N" with its state chip, plus a neutral "Earlier ready version available" chip from `has_ready_version`. Empty states have one CTA. No PDF or entitlement inference. |
| Pager | `components/app/pagination.html`; `.bz-pager` | Previous/Next with `rel`, "Page X of Y", `keep` for a second paginated list. |

The dashboard prototype (`dashboard/dashboard_prototype.html`) is kept for design previews only. The "$118K–$156K" tile and "est. annualized" amounts were removed from it under D-047. `opportunities/opportunity_list_prototype.html` still shows them; P7D owns that page.

## Ingestion screens (P5A contract, D-033)

`ingestion.html` holds one panel per `ingestion:` route or version state (`select_sheet`, `mapping`, `pending`, `review`, `failed`, `ready`) plus the 400, 409 and proposed 413 responses. The comment at the top of the template maps each panel to its route. Field names, labels, choices and help text were generated from `apps.ingestion.forms`, and rule, exclusion and capability text is copied from `validation.py` and `capabilities.py`; the page adds no validation rules of its own.

| Component | Classes | Notes |
|---|---|---|
| Version header | `.bz-version-head` > `.bz-version-kicker` (dataset), `h2` with a state chip, `.bz-version-links` | State chip text is `get_state_display` |
| Dataset list | `ul.bz-dataset-list` | History shows dataset names only, as the history context provides |
| Source preview | `.bz-preview-scroll[tabindex=0][role=region]` > `table.bz-preview-table` with a sticky header; `.bz-cell-blank` marks empty cells | The first column is the file's own row number (`source_row`) |
| Column mapping | `.bz-map-grid` of `.bz-map-row` (label + `select[name=column_<field>]`); optional groups in `details.bz-map-group`; `.bz-map-ambiguous` for the backend's ambiguity help text | A group opens by itself when it holds an ambiguous field. P7C should also open any group holding a bound error. |
| Choice card | `label.bz-choice` around a radio, title and consequence line; `.bz-choice-list` stacks them | charge basis; checked card is tinted, focus ring follows the radio |
| Attestation | `.bz-attest` around the required `shipper_confirmed` checkbox | Never pre-ticked, matching the form |
| Issue list | `ul.bz-issue-list` > `li.bz-issue` > `.bz-issue-head` (severity chip + message), correction, then count, field, `rule_id` and sample source rows | Severity chips: Error/danger, Blocks finalizing/danger, Warning, Limitation/info, Info/neutral |
| Exclusion table | `table.bz-narrow-table` with a `tfoot` total | Each excluded record counted once; kept apart from overlapping issue counts |
| Coverage table | `table.bz-coverage-table`; `.bz-cap-id` shows the capability ID under its label; `.bz-unavailable` for "Not available" | Eligible records shown as "n of accepted" with a percentage; an unsupported capability never shows 0 |

## Ingestion journey (P7C, production templates)

These are production overrides of the P5A pages. They live in `templates/p5a_ingestion/{upload,version}.html` and `templates/components/ingestion/`. The section above describes the P3 prototype. Group opening on bound errors, which it requested for P7C, is now implemented. [UX specification](P7C_INGESTION_UX_SPECIFICATION.md)

| Component | File · classes | Notes |
|---|---|---|
| Upload progress | `components/ingestion/stepper.html`; `nav.bz-ingest-progress > ol.bz-stepper` | Step from `version.state` only; `aria-current="step"` and hidden "Step N of 5". One row at every width; below 576px only the current label shows. Named `bz-ingest-progress` to avoid the P7B `.bz-journey` list. |
| Form error summary | `components/ingestion/form_errors.html`; `.bz-form-error-summary[role=alert][tabindex=-1][data-bz-error-summary]` | Lists non-field errors and links field errors. A hidden-field error reads "This page is out of date. Reload it and try again." |
| Upload drop zone | `.bz-dropzone[data-bz-upload]`, `.bz-dropzone-hint` (with `.bz-js` only), `.bz-dropzone-file[aria-live]` | Native file input stays the control. JS echoes the name and size with `textContent`. |
| Submit once | `form[data-bz-submit-once]`, `button[data-bz-busy-label]` | `aria-busy` while sending. Reset on bfcache return. |
| Inspection facts | `components/ingestion/source_preview.html`; reuses the dashboard `dl.bz-facts` | Format, worksheet, encoding, separator, records (approximate flag), columns; duplicate and formula notes; `.bz-cell-formula` for formula cells. |
| Mapping select | `components/ingestion/map_select.html`; `.bz-map-row`, `.bz-map-flag` | Business label (`field_name.html`), Required and Suggested chips, ambiguity "!" flag, inline error. |
| Option select | `components/ingestion/option_select.html` | Codes shown as codes; `ltl` and `road_other` relabelled; values never changed (P7C-H04). |
| Mapping form | `components/ingestion/mapping_form.html`; `details.bz-map-group` | Required block plus five groups. "Needs correction" chip; groups open on errors and ambiguity. Confirmations always visible. |
| Disclosure chevrons | `.bz-explain`, `.bz-change-mapping`, `.bz-disclosure-card` summaries | Flex summaries draw a turning chevron, matching `.bz-map-group`. Reduced-motion guard. |
| Validation review | `components/ingestion/validation_review.html`, `issue.html` | KPIs, exclusions by reason with total, issues (blocking first), presence table in a disclosure. |
| Coverage list | `components/ingestion/capabilities.html`; `.bz-coverage-list`, `.bz-coverage-item`, `.bz-coverage-head` | Available, then structure only, then unavailable in a `<details>`. Names from `capability_name.html` (P7C-H07). |
| Finalize card | `components/ingestion/finalize_form.html`; `.bz-finalize` | Hidden `review_token`; unchecked exclusion acceptance; "doesn't start an analysis or a report". |
| Pending poll | `section[data-bz-poll="<version url>"][data-bz-retry-available]`, `[data-bz-poll-status][role=status]` | GETs the version URL every 5 s, at most 12 times; reloads only when the state or retry availability changes (H03). |
| Version tags | `components/app/version_history.html`; `.bz-history-tags` | Newest version, Latest ready and Action needed from the server's `latest_version_number`, `latest_ready_number` and `needs_attention`, on every page (H08). |
| Upload limits | `templates/p5a_ingestion/upload.html`; `dl.bz-limits` | File size (readable and bytes), rows, columns and worksheets from `upload_limits`; general guidance without it (H01). |
| Upload too large | `templates/p5a_ingestion/upload_too_large.html`; `.bz-error-page`, `.bz-error-card.bz-upload-too-large` | Standalone 413 on `layouts/base.html`; reads only `recovery_url`; one recovery link (H02). |
| Dataset summary | `templates/p5a_ingestion/dataset.html`; `.bz-dataset-summary` | Links the newest and latest ready versions, or "none yet"; an attention notice above the list (H08). |
| Retry note | `templates/p5a_ingestion/version.html`; `.bz-retry-note#retry` | Warning left rule with a primary Retry validation button; rendered only when `retry_available` (H03). |
| Prepare analysis | `templates/p5a_ingestion/version.html` "What next" | Primary link to `analysis_start_url` with a visually hidden "of version N"; rendered only when `analysis_available` (H05). |

## P7D analytical and report components

Production overrides for the analytical journey, reports, optimization and opportunity review. Pages live in `templates/p5b/`, `templates/p5c/`, `templates/p5d/` and `templates/p6b/{detail,generate}.html`; components in `templates/components/{analysis,report,optimization,opportunity}/`; styles in `static/css/pages/analysis.css`. Components marked **adapter** are reviewable but not wired: they wait for the backend values named in the [P7D backend handoff](P7D_BACKEND_HANDOFF.md). [Analytical UX specification](P7D_ANALYTICAL_UX_SPECIFICATION.md) · [Report presentation specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md)

| Component | File · classes | Notes |
|---|---|---|
| Tool banner | `components/analysis/tool_banner.html`; `.bz-tool-banner` | "Local review tool" chip and a sentence that the page is local/test only and not a customer product page |
| Version facts | `components/analysis/version_facts.html`; `dl.bz-fact-list` | Dataset, version and finalized time, records, period, currency, charge basis, source label |
| Confirmation card | `templates/p5b/start.html`; `.bz-confirm-card`, `.bz-confirm-check`, `.bz-steps-next` | One native POST with CSRF, one unchecked `confirm` checkbox, one submit. GET creates nothing |
| Run state | `components/analysis/run_state.html` | Queued, Processing, Complete, Failed chips |
| Run failure | `components/analysis/run_failure.html`; `.bz-status-card.is-failed` | Code → safe message; unknown codes get a generic message; the code is never printed |
| Processing | `components/analysis/processing.html`; `section[data-bz-poll-state][data-bz-poll-url]`, `[data-bz-poll-status][role=status]` | Spinner, polite status, "Check status" link. Polls 12 × 5 s, skips while hidden, reloads when the state changes |
| Evidence table | `.bz-table-wrap > table.bz-evidence-table(.bz-stack)` | Stored values, status, eligibility, limitations; stacks below 768 px; `.bz-value-unavailable` for "unavailable" |
| Next links | `.bz-next-links`, `.bz-next-link` | Report, opportunities, optimization; each shown only when its route is the server's to give |
| Report identity | `components/report/identity.html`; `.bz-report-identity`, `.bz-report-meta`, `.bz-report-actions` | Kind chip, private or synthetic chip, `h1#report-title`, meta cards; PDF link only when `download` and `report_id` |
| Interpretation origin | `components/report/origin.html`; `.bz-origin` | Origin label and the mapped reason sentence; nothing when the document has no origin |
| Report contents | `components/report/contents.html`; `details#report-contents.bz-report-toc` | Numbered; sticky rail ≥1200 px below the 66 px top bar; disclosure below; hidden in print |
| Report section | `components/report/section.html`; `.bz-report-section`, `.bz-section-num`, `.bz-report-entries`, `.bz-report-entry`, `.bz-report-lines` | Anchors from `entry.ref`, `tabindex="-1"`, `scroll-margin-top: 5.5rem` |
| Citation | `a.bz-cite#cite-S-E-C[aria-label="Evidence F1"]`, `.bz-citations`, `a.bz-back-ref[data-bz-back-ref][hidden]` | Following a citation marks the entry `.is-target`; scripts reveal "Back to the reference" |
| Report states | `components/report/unavailable.html`, `templates/p6b/pdf_unavailable.html` | queued, running, failed, unavailable; HTML 503 with a link to the web report |
| Report closing | `.bz-report-closing.bz-no-print` | Verify before acting; nothing is a realized saving; Freight Advisory link |
| Report dashboard and KPI grid | `components/report/{dashboard,kpi_grid}.html`; `.bz-kpi-grid`, `.bz-kpi-card` | CR-01. Display, status and coverage as delivered in presentation-1 |
| Comparison table | `components/report/compare_table.html` | CR-05. States shown and omitted groups; coverage only where incomplete |
| Bar chart | `components/report/bar_chart.html`; `.bz-chart`, `.bz-chart-gaps` | CR-04. Backend `zero_scale` and `scale`; bars `aria-hidden`; values always in text; gaps listed below |
| Opportunity register | `components/report/opportunity_register.html`; `.bz-register` | CR-06. Stored order; amounts never summed |
| Measure status | `components/report/status.html` | Available, partial, insufficient, not applicable, missing |
| Optimization outcome | `components/optimization/outcome.html` | "Optimal · proven", "Feasible · optimality unproven", "Screening · descriptive only" and the failure outcomes |
| Scenario steps | `components/optimization/wizard_steps.html`; `ol.bz-wizard-steps` | Describe → Review and confirm → Run and verify, from the server's `review` flag |
| Scenario JSON field | `templates/p5c/create.html`; `.bz-json-field` | Exact input for reviewers; the guided form is the main entry |
| Case navigation | `templates/p5c/detail.html`; `.bz-case-nav`, `.bz-case#case-N` | One link per case; signed difference; infeasible-baseline warning |
| Guided scenario | `templates/p5c/guided.html` with `components/optimization/{field,attribute,attribute_value,group_carriers,group_pager}.html` | Readable lanes, 10/20/30 server pager, `group_id` only, saved draft (B-07, B-09, B-11) |
| Scenario review | `components/optimization/{review_summary,lane_name,percent}.html` | Every lane named or marked "Lane on another page"; the server converts percentages (B-08) |
| Case return | `components/optimization/case_return.html` | Server-built return URL from an authorized finding (B-12) |
| Finding card | `components/opportunity/finding_card.html`; `.bz-finding*` | Title link, rule, priority, strength, effort, review status, classification with basis and period |
| Opportunity chips | `components/opportunity/{priority,strength,effort,review_status,rule_outcome,classification,classification_note,basis}.html` | "Review next · Medium", "Effort high · provisional", "Not yet reviewed", "Checked, nothing found" and others; review status is never an outcome |
| Rule outcomes | `ul.bz-outcomes` | Rule id never wraps; outcome right-aligned |
| Overlap list | `ul.bz-overlap-list` | Relation and linked findings; "Never add their amounts together" |
| Review form | `templates/p5d/finding.html`; `.bz-review-note` | Radios `#review-status-N`; error summary links the first; "not approval, implementation or proof of any benefit" |
| Key–value list | `dl.bz-kv` | Evidence, coverage and values exactly as stored |
| Raw form | `.bz-raw-form` | Styles backend-rendered widgets without changing names or choices |

## Styled, not demonstrated

| Component | Classes | Reason |
|---|---|---|
| Tabs | `.bz-tabs.nav-tabs` | Report sections read better as one scroll. Kept for P7 settings or report sub-views. |
| Table responsive note | `.bz-table-responsive-note` | Reserved for wide tables in P7 |

## Motion (`static/css/motion.css`, DS-13)

| Hook | Use |
|---|---|
| `.t-stagger` + `.t-stagger-line.t-stagger-line--1`…`--5` | Hero copy on public pages, one class per line |
| `.t-learn` + `span.t-learn-chevron[aria-hidden] > svg > path.t-learn-arm.t-learn-arm-top / -bot` | Arrow links and row links; replaces the `→` glyph |
| `.t-panel-slide[data-open]` | Added by `app.js` to state panels; never written in markup |
| `.t-success-check[data-state]` | Completion moments |
| `.t-shimmer[data-text]` | In-progress labels |

See DESIGN_SYSTEM.md, Interaction and motion, for timings and adaptations.

## Behavior (`static/js/app.js`)

1. **Chart ↔ table toggle.** Flips `hidden` on the target and keeps `aria-expanded` and the button label in sync.
2. **View switcher.** Shows the panel whose value matches. Selection follows the value: the `role=tab` with that value gets `.active` and `aria-selected="true"`, whichever button was clicked. Plain buttons in the same group act as wizard Next/Back and never take selected state. When one of them switches the panel, the new panel scrolls to the top of the viewport and takes focus (`tabindex="-1"`, no outline), so a tall panel never opens mid-page.
3. **Hash deep link.** On load, `#<value>` selects the matching `role=tab`.
4. **Texts reveal.** Adds `.is-shown` to every `.t-stagger` after the first paint, then `.is-settled` once the last line lands.
5. **Panel reveal.** The view switcher gives the incoming panel `.t-panel-slide` and `data-open="true"`, then `.is-settled`. Skipped under reduced motion.
6. **Success check.** Measures each check path once (`getTotalLength()`), then replays `data-state` out → in when its panel is revealed or on load if visible.

7. **Analysis status polling (P7D).** On `[data-bz-poll-state][data-bz-poll-url]`, fetches the URL as HTML every 5 s, at most 12 times, skipping while the page is hidden. Reloads when the fetched state differs or disappears; stops on error and says so in the status region. The P7C `[data-bz-poll]` block is separate.
8. **Citation back link (P7D).** Clicking `a.bz-cite[id]` marks the target `.bz-report-entry` as `.is-target` and reveals its `[data-bz-back-ref]` link pointing at the exact citation. Without scripts, "Back to contents" remains.

Timings are read from the CSS custom properties, so JS stays in step with `motion.css`.

The view switcher exists to review states. In production, each state comes from the server: one route or context state per screen, not client-side toggling.
