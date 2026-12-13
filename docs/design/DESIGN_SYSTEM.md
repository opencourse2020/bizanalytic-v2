# BizAnalytic V2 design system · P3 proposal

Status: proposed for owner review on `frontend/p3-design-system`. Nothing here is committed or integrated with live views. Visual direction approved by the owner at the P3 concept checkpoint ("Approved, continue").

## Direction

BizAnalytic is a decision tool for freight spend, not a data toy. The identity aims for **analytical precision with consulting credibility**: ink-navy structure, one signal blue for action, ledger gold only where money is at stake, and generous white space so evidence reads before decoration. The serif accent (`.bz-accent-serif`) appears once per hero headline to lend editorial weight; everything else uses the system UI stack.

The four owner-supplied references (analytics dashboard, consulting site, upload flow, analytical report) informed tone and layout density only. No layout, artwork, copy or asset was copied from them, and they are not licensed for reuse.

Principles, in priority order:

1. **Evidence before claims.** Every figure says whether it is observed, estimated or unavailable, and how many records support it.
2. **Honest states.** Zero, unavailable, unsupported, failed and restricted each look different and say what happens next.
3. **One primary action per view.** Blue fills are reserved for the next step; everything else is outline or ghost.
4. **Accessible by construction.** Tokens are chosen to meet WCAG 2.2 AA contrast; WCAG 2.2 AA is a target, not a certification.
5. **Server-rendered and light.** Django templates, Bootstrap 5.3.3 served locally, about 50 lines of vanilla JS. No build step, no SPA framework.

## Files

| File | Role |
|---|---|
| `static/css/tokens.css` | Design tokens as CSS custom properties (`--bz-*`) |
| `static/css/base.css` | Element defaults, focus, skip link, reduced motion, utilities |
| `static/css/components.css` | `bz-*` components and Bootstrap brand overrides |
| `static/css/motion.css` | Transitions from the transitions.dev skill (`t-*` classes) and their BizAnalytic adaptations (DS-13) |
| `static/css/pages/home.css` | Homepage-only styles, loaded through `{% block extra_css %}` |
| `static/js/app.js` | Chart/table toggle, prototype state switcher, hash deep links, motion orchestration (texts reveal, panel reveal, success check) |
| `static/images/favicon.svg` | Provisional mark |
| `static/vendor/bootstrap/` | Bootstrap 5.3.3 CSS and bundle JS, served locally (MIT) |
| `templates/layouts/base.html` | Base layout: `title`, `meta_description`, `extra_css`, `body_class`, `content`, `scripts` blocks |
| `templates/components/` | Shared fragments: app sidebar, menu button, public nav, footer, advisory service body, pricing (`pricing_logiflex`, `pricing_service_card`, `advisory_engagement`) |

Load order in `layouts/base.html`: Bootstrap → tokens → base → components → motion, then the Bootstrap bundle and `app.js` deferred. A `<noscript>` style shows the motion-hidden starting states (hero lines, success checks) when scripting is off.

## Color

Contrast ratios are computed against white (`#FFFFFF`) unless noted.

| Role | Token | Hex | Use |
|---|---|---|---|
| Ink navy | `--bz-navy-950` | `#0B1A2C` | Headings, dark surfaces, sidebar |
| | `--bz-navy-900` | `#112B45` | Selected state switch, opportunity card |
| | `--bz-navy-800` | `#1B3A5C` | Outline buttons, inline code |
| | `--bz-navy-700` | `#274C74` | Dividers on dark surfaces |
| Signal blue | `--bz-blue-600` | `#2458D9` | Primary buttons, active nav, links |
| | `--bz-blue-700` | `#1A4BC4` | Hover, link text |
| | `--bz-blue-100` / `-50` | `#E6EDFC` / `#F2F6FE` | Info surfaces, icon wells, hero wash |
| Ledger gold | `--bz-gold-700` | `#93651E` | Estimated money figures on light surfaces |
| | `--bz-gold-600` | `#B8842B` | Chart series 2, figures on navy |
| Evidence teal | `--bz-teal-600` / `-700` | `#0E8074` / `#0B655C` | Chart series 3, evidence accents |
| Neutrals | `--bz-gray-950`…`-50` | `#121A26`…`#F7F9FC` | Text, borders, surfaces. Body copy uses gray-600 or darker. |
| Success | `--bz-success-700` / `-600` / `-bg` | `#146344` / `#1E8A5F` / `#E6F4ED` | 700 for text; 600 for fills with no small text |
| Warning | `--bz-warning-700` / `-600` / `-bg` | `#93651E` / `#C77A1F` / `#FCF1DE` | 700 for text |
| Danger | `--bz-danger-700` / `-600` / `-bg` | `#8F2B25` / `#C23B34` / `#FBEAE8` | 700 for small text |

Rules from verification:

- Small text never uses gray-500 (`#768293`, 3.7:1). Gray-600 (`#5B6676`) is the lightest body-text gray.
- Success-600 measures 4.3:1, so deltas and step numerals use success-700.
- Never dim content with `opacity`. Use `.bz-card-insufficient` (dashed border, gray-50 surface) so the text keeps AA contrast.
- Chart palette (`--bz-chart-1`…`6`): blue, gold, teal, violet `#6E4FA3`, gray-600, rust `#B4542C`. Series are also distinguished by label and position, and every chart has a data-table alternative, so color is never the only channel.

## Typography

- **UI stack:** `"Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif`. No web-font download, so nothing shifts while fonts load and there is nothing to license.
- **Accent:** Georgia serif, italic, for one emphasized word per hero (`.bz-accent-serif`).
- **Scale (rem):** display 3 · h1 2.25 · h2 1.75 · h3 1.375 · h4 1.125 · body-lg 1.125 · body 1 · small 0.875 · micro 0.75.
- Page `h1` uses `.bz-h1` or `.bz-page-header h1`, which clamp from h2 to h1 size with viewport width so long titles don't dominate a 375 px screen.
- Tabular figures: KPI values and table numbers use the UI stack at weight 700. Bootstrap's default tabular alignment applies in tables.

## Space, shape and elevation

- **Spacing:** 4 px base, `--bz-space-1`…`-9` = 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6 rem. `.py-6` is the page-section step (3 rem, 4 rem at ≥ 992 px).
- **Radius:** sm 0.375, md 0.625 (cards), lg 1 rem (hero cards), pill (buttons, chips, state switches).
- **Shadows:** sm for resting cards, md for elevated cards, lg reserved for modals and floating panels. Shadows tint toward navy, never pure black.
- **Container:** `.bz-container`, max 1200 px.

## Layout

- **Public pages:** sticky white top nav (`components/public_nav.html`). Inline links appear at ≥ 992 px; below that an off-canvas menu holds the same links plus Log in and Start free diagnostic. Hero, then sections separated by `.py-6`, then a navy CTA band and footer.
- **Customer app:** `.bz-app-shell` = 248 px navy sidebar (≥ 992 px) plus `.bz-main`. Below 992 px the sidebar becomes an off-canvas (`#bzAppNavOffcanvas`) opened from the topbar menu button. The topbar holds the breadcrumb (truncates with ellipsis), notifications and the user menu.
- **Auth:** a centered 28 rem card on a gray-50 page, no app chrome.
- **Error pages:** a centered card with the provisional mark, no navigation and no request context (contract v1).
- **Breakpoints:** Bootstrap defaults. Verified at 375, 768 and 1280 px.

## Interaction and motion

- Focus: `:focus-visible` shows `--bz-focus-ring`, a solid two-layer ring: a 2 px white gap, then 2 px `--bz-blue-600`. The ring measures 6.05:1 on white and 5.7:1 on gray-50, and the white gap keeps it visible on navy. It is never removed. Bootstrap's own `.form-control`, `.form-select` and `.form-check-input` focus styles are overridden, as is the `summary` element. `--bz-focus-ring-inset` is for overlays that sit flush with their container's edge. This replaced a 45% alpha ring that measured 1.8:1.
- Form controls: every input, select, checkbox and radio has a resting border of `--bz-control-border` (`--bz-gray-500`), which measures 3.9:1 on white and 3.7:1 on gray-50 (WCAG 1.4.11). The former values, `--bz-gray-300` and Bootstrap's `#dee2e6`, measured 1.8:1 and 1.3:1.
- Required fields: in a form or flow that mixes required and optional fields (ingestion, advisory inquiry), every required field carries a `.bz-chip.bz-chip-neutral` "Required" chip in its label, or in the legend for a radio group. Optional fields carry no marker. Short forms where every field is required, such as sign-in and password, can omit the chips.
- Skip link: first focusable element on every page, targets `#main-content`.
- Motion tokens: `--duration-*`, `--ease-*`, `--distance-*`, `--scale-*` and `--blur-*` in `tokens.css`, named as the transitions.dev skill ships them. Each transition's own variables in `motion.css` point at these tokens.
- Installed transitions (all in `motion.css`, each with its `prefers-reduced-motion` guard):

  | Transition | Where | Hook |
  |---|---|---|
  | Texts reveal | Hero copy on the homepage, pricing, LogiFlex and both advisory pages: kicker, headline, lead, CTAs, one line each, 40 ms apart, 500 ms rise of 12 px out of a 3 px blur. The homepage report sheet follows on the same curve. | `.t-stagger` on the column, `.t-stagger-line--N` on each line; `app.js` adds `.is-shown`, then `.is-settled` to drop `will-change` |
  | Learn more hover | Every arrow link (`.bz-link-arrow`), the homepage service index rows and the advisory band links. The chevron shifts 2 px and its arms spread 8°. Keyboard focus gets the same cue. | `.t-learn` on the trigger, `.t-learn-chevron` SVG |
  | Panel reveal | Prototype state switches. The incoming panel rises 8 px out of a 2 px blur over 400 ms; the outgoing panel leaves at once, so the two never overlap. | `app.js` adds `.t-panel-slide` and `data-open`; panels are fully visible without JS |
  | Success check | "Processing complete" (upload) and the advisory inquiry confirmation. Fade, rotate, blur and bob, then the stroke draws. | `.t-success-check[data-state]`; `app.js` measures each path and replays on reveal |
  | Shimmer text | "Validating 1,310 source records" (ingestion, validation pending) and "Preparing your PDF." (report). Base color gray-600 (5.8:1) instead of the shipped #7c7c7c; the duplicate layer has empty alt text for screen readers. | `.t-shimmer[data-text]`, CSS only |
  | Modal open / close | Bootstrap modals: the dialog scales 0.96 → 1 over 250 ms and back over 150 ms; Bootstrap's backdrop fade then follows, so a close completes in about 300 ms. Values mapped onto Bootstrap's `.modal.fade` / `.show`, since Bootstrap's JS owns the state. | Bootstrap markup unchanged |

- Bootstrap accordion and collapse use 250 ms on `--ease-smooth-out`; off-canvas menus use 350 ms. The report sheet, skeleton and spinner read the tokens too.
- Not installed: error shake (its auto-revert would hide a persistent validation error), card tilt (decorative for a B2B tool), sliding tabs (the state switch is a review aid, not product UI).
- Under `prefers-reduced-motion: reduce` every transition jumps to its end state, the skeleton is static and the spinner slows. `base.css` also shortens all durations globally.
- Bootstrap modals and off-canvas provide focus trapping, Escape to close and focus return (verified in the browser).

## Data honesty conventions

These are visual rules, not just copy guidelines.

| Distinction | Treatment |
|---|---|
| Synthetic vs real | `.bz-synthetic-tag` on every view that shows example figures; footer note on public pages |
| Zero vs unavailable | Zero renders as `0` with its basis ("claims column present, none recorded"). Unavailable renders as `—` with `.bz-kpi-unavailable` and the reason. |
| Observed vs estimated | "Observed · n shipments" captions; estimates show a range plus "est. annualized, not realized" |
| Estimated vs realized | Realized savings tracking is deferred (P1). No view claims realized savings. |
| Evidence strength | `.bz-evidence-badge` high, moderate or estimated (small sample); insufficient evidence shows "Not estimated" |
| Evidence vs AI | `.bz-ai-panel` with a dashed border and an "AI-generated interpretation — validate against the evidence" label, separate from evidence sections |
| AI failure vs report failure | AI unavailable shows the evidence package without narrative. A PDF or processing failure is a separate danger alert that states what was not affected. |
| Unsupported vs error | Unsupported capability is a warning notice that names the metric reported as unavailable. Errors are danger alerts with retry. |
| Free vs paid | The pricing comparison and an in-report "what the free diagnostic shows instead" example. Prices, allowances and refund terms are not final (P8). |
| Fixed price vs quoted service | Self-service prices are serif figures on white plan cards. Advisory shows "Custom quote" in italic serif on navy, with no figure. Every unapproved price carries `.bz-provisional-tag`. |
| Favorable vs unfavorable change | `.bz-kpi-delta-favorable` / `-unfavorable`: color follows the business meaning, not the arrow direction |

## Design decisions (P3)

| ID | Decision | Why |
|---|---|---|
| DS-01 | Light theme only for launch | The brief asks for light; dark mode doubles contrast verification |
| DS-02 | System font stack; Georgia accent | No font downloads or licensing; fast first paint |
| DS-03 | Bootstrap 5.3.3 served from `static/vendor/` | Contract v1 direction; no CDN dependency |
| DS-04 | Prototype pages are rendered to static HTML for review, not routed | The brief forbids URL routing changes and asks to keep synthetic routes out of production paths |
| DS-05 | Multi-state prototypes use a visible "state switch" | One reviewable page per journey instead of dozens of near-duplicates |
| DS-06 | Account pages are pattern prototypes under `templates/prototypes/` | Avoids conflicting with Codex's P4 `p4_accounts/` templates |
| DS-07 | Advisory has two public service pages plus one inquiry template with two intake paths | PD-01, PD-09; production routes proposed in HANDOFF.md |
| DS-08 | Shared navigation lives in `templates/components/` | One place to replace hard-coded prototype hrefs with `{% url %}` in P7 |
| DS-09 | Favorability-based delta colors | "Spend +4%" is bad news even though it rises |
| DS-10 | The homepage shows the product's own artifacts (a report sheet, the file-to-finding pipeline, the anatomy of an estimate) instead of feature cards, icon tiles and stat badges. Offerings are an editorial index. Palette, light theme, system font and Georgia accent are unchanged. | Owner review found the first homepage read as generic and AI-made: slogan headline, pill eyebrows, letter-in-square icons, numbered circles and the same four-column grid in every section. Showing evidence beside each estimate builds trust without testimonials or logos, which the no-fabrication rule rules out. |
| DS-11 | Page-scoped stylesheets live under `static/css/pages/` | Homepage art direction should not grow `components.css` for every page; promote a class there when a second page needs it. The kicker and arrow link were promoted for pricing. |
| DS-12 | Hybrid pricing architecture (owner decision, 2026-12-07). One central pricing page (proposed `/pricing/`) with two sections. Self-service: LogiFlex Free Diagnostic ($0) and Advanced Analysis (one-time, $49 provisional). Professional advisory: Freight and E-commerce Advisory as custom-quote services with consultation CTAs. LogiFlex's page reuses the plans component. Each advisory page carries its own engagement models, scope and request-a-quote CTA. No per-service pricing pages and no subscription plans. | Self-service is bought; advisory is scoped. Separate components (plans, service card, engagement models) keep advisory out of a SaaS tier table. A shared include means each price is edited in one place. The cross-sell sits inside the plans component, so LogiFlex always points to Freight Advisory. |
| DS-13 | Motion comes from the transitions.dev skill: its token scale in `tokens.css`, its snippets pasted as shipped into `motion.css`, and project changes kept in marked "BizAnalytic:" blocks after each snippet. Six transitions, each tied to a moment that means something: a page arriving, a link that leads on, a state changing, a job finishing, a job running, a dialog opening. | One motion vocabulary instead of hand-tuned values per component, and a skill audit (`transitions refine`) can check it later. Keeping the shipped snippets intact means a skill update can be diffed in. Reduced motion is honored per snippet and globally. |
