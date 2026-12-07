# UX prototypes · P3

All prototypes use **synthetic, labeled data** for design review. None is routed in Django (no URL or view changes). Rendered copies live in `docs/design/preview/`.

## Previewing

From the repository root, with any Python 3.10+ that has Django 5.2 installed:

```powershell
python docs/design/preview/render_previews.py
```

In the project environment that would be `uv run python docs/design/preview/render_previews.py`. P3 did not run it that way, because no project dependencies were installed.

```powershell
python -m http.server 8842 --bind 127.0.0.1
```

Open `http://127.0.0.1:8842/docs/design/preview/homepage.html` and follow the links, or open any page below directly.

- `render_previews.py` is standalone. It configures a minimal Django template engine with no builtins (so a missing `{% load static %}` fails as it would in the app), never imports project settings, renders each template with an **empty context** and copies `static/` into `preview/static/`. P3 rendered with Django 5.2.20 (and 4.2.30) in throwaway environments outside the project.
- Pages with several states show a **state switch** at the top of the relevant area. Add `#<state>` to the URL to open a state directly, e.g. `dashboard.html#payment`, `advisory.html#ecommerce`, `ingestion.html#review`.
- `preview/_audit.js` and `preview/_audit_runner.js` are the verification helpers described in the [completion report](P3_COMPLETION_REPORT.md).

## Inventory

| Preview | Template | States |
|---|---|---|
| `homepage.html` | `marketing/homepage_prototype.html` | Revised after owner review: a hero with a synthetic report sheet, a file-to-finding pipeline, the anatomy of one estimate with house rules, an offerings index and an advisory band |
| `offering-detail.html` | `marketing/offering_detail_prototype.html` | LogiFlex: hero, features, `#pricing` (Free vs Advanced plans, comparison, cross-sell to Freight Advisory), FAQ accordion, CTA |
| `freight-advisory.html` | `marketing/freight_advisory_prototype.html` | Freight Advisory: hero (who it's for), how an engagement works, `#engagement` (three engagement models, scope, request-a-quote CTA), outcomes |
| `ecommerce-advisory.html` | `marketing/ecommerce_advisory_prototype.html` | E-commerce Advisory: same structure as Freight Advisory |
| `pricing.html` (proposed route `/pricing/`) | `marketing/pricing_prototype.html` | Central pricing. Header with two routes; `#self-service` (LogiFlex plans and comparison); `#advisory` (two custom-quote service cards on navy, quote steps); FAQ |
| `report.html` (public link "Sample report") | `reports/report_prototype.html` | The same synthetic advanced report |
| `auth.html` | `prototypes/auth_pattern_prototype.html` | Login (failed attempt), register, recover, check email, verify link (password), invalid link |
| `account-settings.html` | `prototypes/account_settings_prototype.html` | Saved confirmation, profile (first and last name; verified email read-only), password change, close account |
| `dashboard.html` | `dashboard/dashboard_prototype.html` | Returning, first-time (empty), loading (skeleton), payment issue |
| `ingestion.html` | `ingestion/upload_wizard_prototype.html` | Rebuilt on the P5A contract: datasets, versions, upload, upload error (400, proposed 413), select worksheet, confirm mapping, mapping error (400), validation pending, review, review blocked, processing failed, ready, action conflict (409) |
| `report.html` | `reports/report_prototype.html` | Executive summary, data quality, spend trend, carrier, lane, delivery, charges, anomaly, opportunities, AI (plus unavailable), free-vs-paid example, PDF ready/generating/failed |
| `opportunities.html` | `opportunities/opportunity_list_prototype.html` | Filters, high/moderate/insufficient cards, pagination, evidence dialogs |
| `advisory.html` | `advisory/advisory_inquiry_prototype.html` | Freight and e-commerce intake paths, field error, optional sharing consent, confirmation |
| `error-400/403/404/500.html` | `400.html` … `500.html` | Live root error pages (contract v1: no context) |
| `home.html` | `core/home.html` | Live temporary landing page |

## Coverage against the P3 brief

| Brief item | Where | Status |
|---|---|---|
| **Public** home | homepage | Delivered |
| LogiFlex | offering-detail | Delivered |
| Freight Advisory | freight-advisory | Delivered |
| E-commerce Advisory | ecommerce-advisory | Delivered |
| Pricing / comparison | pricing, plus pricing sections on offering-detail, freight-advisory and ecommerce-advisory | Delivered to the hybrid pricing architecture (DS-12). $49 is a provisional prototype price. Allowances, refund terms, engagement models and quote bases await approval (P8 / owner). |
| Sample report | report | **Partial:** links to the synthetic advanced report; no public variant without the app shell |
| **Identity** login | auth#login | Delivered as a pattern prototype |
| Registration | auth#register | Delivered |
| Verification | auth#verify, #confirm, #invalid | Delivered |
| Recovery | auth#recover → check email | **Partial:** the set-new-password screen (`password_reset_confirm`) is not drawn |
| Settings | account-settings | Delivered |
| **Dashboard** first-time | dashboard#first-time | Delivered |
| Returning | dashboard#returning | Delivered |
| History | dashboard#returning, "Your datasets & reports" table; ingestion#history and #dataset | Delivered for datasets and versions on the P5A routes. **Partial:** no filters, and the history context lists dataset names only (see HANDOFF, P7C item 7). |
| Free diagnostic | dashboard card + report free-vs-paid example | **Partial:** no standalone free-diagnostic report view. Owner decision: build it as a second state of the report template (advanced sections replaced by the upgrade prompt) or as its own page. |
| Purchased report | report | Delivered |
| Next actions | dashboard#returning | Delivered |
| **Ingestion** upload | ingestion#upload, #upload-error | Delivered on the P5A contract |
| Worksheet | ingestion#select-sheet | Delivered |
| Mapping | ingestion#mapping, #mapping-error | Delivered: all 41 backend fields and choices, semantic confirmations, hidden `revision` |
| Validation | ingestion#pending, #review, #review-blocked | Delivered: raw, accepted and excluded counts; exclusions apart from overlapping issues; hidden `review_token`; exclusion acceptance |
| Capability coverage | ingestion#review, #ready | Delivered: supported, structure-only and unavailable, never shown as 0 |
| Processing fail / ready / conflict | ingestion#failed, #ready, #conflict | Delivered |
| **Report** executive summary, data quality, KPIs | report | Delivered |
| Carrier, lane, delivery, charges | report | Delivered |
| Anomaly | report | Delivered |
| Opportunities | report + opportunities | Delivered |
| AI | report | Delivered, plus the unavailable fallback |
| Upgrade | report free-vs-paid example, pricing | Delivered |
| PDF state | report PDF export switch | Delivered (ready, generating, failed) |
| **Opportunity intelligence** | opportunities | Delivered |
| **Advisory** inquiry with consent and confirmation | advisory | Delivered |
| **States** empty | dashboard#first-time | Delivered |
| Loading | dashboard#loading | Delivered |
| Progress | ingestion#pending, report#generating | Delivered |
| Validation | ingestion#mapping-error and #review, advisory email, auth login | Delivered |
| Partial success | ingestion#review and #ready (26 records excluded, acceptance required) | Delivered |
| Failure | ingestion#failed, #review-blocked, report PDF failed | Delivered |
| Insufficient data | opportunities card 3, report fuel KPI | Delivered |
| Access denied | error-403 | **Partial:** root page only. In-app denial follows P4, where signed-in customers without access get a generic 404. |
| Payment restriction | dashboard#payment | Delivered |

## Journeys to walk through

1. **New prospect:** homepage → LogiFlex → Compare Free and Advanced (`#pricing`) → Start free → auth (register → check email → verify link).
2. **Cross-sell:** pricing or LogiFlex `#pricing` → "Found an opportunity worth acting on?" → Freight Advisory → `#engagement` → Request a quote → advisory#freight.
3. **First upload:** dashboard#first-time → ingestion (upload → select worksheet → confirm mapping → validation pending → review → ready). Reports come after P5B.
4. **Returning customer:** dashboard#returning → report → opportunities → evidence dialog → Discuss with Freight Advisory.
5. **Advisory prospect:** homepage → E-commerce Advisory → Request → advisory#ecommerce → submit → confirmation.
6. **Something goes wrong:** ingestion#failed, report PDF failed, dashboard#payment, auth#invalid, error-404.

## Synthetic data

One fictional workspace, "Rhodes Freight Co.", with user "Alex Rhodes" and email `alex@rhodesfreight.example` (the reserved `.example` domain). Figures agree across views: 1,310 rows received, 1,284 valid, $1,842,300 spend, seven opportunity candidates with an estimated $118K–$156K annualized. The homepage now draws on the same workspace: opportunity 01 (Chicago → Dallas, $46K–$61K) and opportunity 02 (Carrier B accessorials, $12K–$19K). Each figure carries the synthetic tag. Advisory intake bands are placeholders pending owner approval.
