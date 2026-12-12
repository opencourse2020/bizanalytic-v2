# Public website route and context contract · P7A

Status: **owner-approved 2026-12-12** (P7A acceptance, D2 routing contract and D4 indexing architecture). Codex implements it. Codex owns URL configuration, views, settings, indexing controls and content persistence. Nothing here is routed until Codex adds the adapter. If Codex needs different names, paths or context keys, the templates follow in one small change, coordinated through HANDOFF.md.

The templates resolve every link with `{% url "name" as var %}`. An unrouted name renders as a missing link, never as a 500 and never as a dead `href`. The executable version of this contract is the harness URLconf [`tests/p7a_urls.py`](../../tests/p7a_urls.py), exercised by [`tests/test_p7a_public.py`](../../tests/test_p7a_public.py). The harness is for tests and review only; it is not project routing.

## Routes

All public routes are GET and HEAD only (`require_safe`), need no sign-in, use no database for anonymous visitors except where noted, and render inside `layouts/public.html`, never the workspace shell.

| Page | URL | Name | Template | Context beyond the standard request context | Missing or unavailable state |
|---|---|---|---|---|---|
| Homepage | `/` | `core:home` (exists) | `public/home.html` | none | — |
| LogiFlex | `/logiflex/` | `public:logiflex` | `public/logiflex.html` | none | — |
| Freight Advisory | `/freight-advisory/` | `public:freight_advisory` | `public/freight_advisory.html` | none | Inquiry CTA falls back to Contact until P8B |
| E-commerce Advisory | `/ecommerce-advisory/` | `public:ecommerce_advisory` | `public/ecommerce_advisory.html` | none | Same |
| Pricing | `/pricing/` | `public:pricing` | `public/pricing.html` | none in P7A; P8 may supply approved prices | "$49 one-time purchase", shown as provisional. What one purchase covers is a P8A decision. |
| Sample report | `/sample-report/` | `public:sample_report` | `public/sample_report.html` | `sample_report`, later | Today the template renders only the pending state (no figures, no PDF link) whatever the context holds. Rendering the sample is a follow-up once the P6B shape is fixed. |
| About | `/about/` | `public:about` | `public/about.html` | none | Founder or company facts appear only after owner-approved copy |
| Blog index | `/blog/` | `public:blog_index` | `public/blog_index.html` | `articles`, list, may be empty | Empty list: "No articles published yet" |
| Blog article | `/blog/<slug:slug>/` | `public:blog_article` | `public/blog_article.html` | `article` | Unknown or unpublished slug: 404 from the view. (The harness also serves the two drafts, marked `noindex`, so they can be reviewed.) |
| Contact | `/contact/` | `public:contact` | `public/contact.html` | none | No approved address or endpoint: states how to reach us through what exists |
| Privacy | `/privacy/` | `public:privacy` | `public/privacy.html` | none | "Policy in preparation" until owner-approved text |
| Terms | `/terms/` | `public:terms` | `public/terms.html` | none | Same |

Existing routes the public templates link to: `accounts:login`, `accounts:register`, `accounts:logout` (POST with CSRF), `workspaces:home`.

Future route kept apart from the marketing pages: `advisory:inquiry` (P8B intake, GET form and POST submission, query `?service=freight|ecommerce`). The advisory pages link to it automatically once it resolves. Until then their CTAs go to Contact.

## Shared context

| Key | Type | Required | Meaning |
|---|---|---|---|
| `request`, `user`, `csrf_token` | Django | yes | Standard context processors, already configured |
| `public_site.indexable` | bool | no | `True` only in production after release authorization. Absent or false: every public page emits `noindex, nofollow` |
| `public_site.canonical_origin` | str | required in production | An explicitly configured HTTPS origin, for example `https://example.com`, no trailing slash. Absent: the canonical URL falls back to the validated request host, which is for development and review only |
| `public_site.contact_email` | str | no | An owner-approved public address. Absent: no address is shown |

A context processor is the simplest home for `public_site`. Defaults keep development and staging non-indexable without any setting.

## Page context

**`sample_report`** (P6B). The canonical sanitized synthetic sample from P6B-C-ADJUSTMENT. Until Codex publishes its shape, the page renders only the pending state. Minimum fields the presentation needs, to be confirmed against the P6B contract:

- provenance: synthetic flag, interpretation origin (`fallback` only), dataset description and period;
- the eight canonical interpretation sections with their backend-supplied labels and F-number references;
- coverage, limitations and financial classifications as the backend states them;
- `pdf_url`, present only when a public sample PDF exists.

It must not carry workspace or owner identifiers, private source maps, provider aliases or `fake` provider output.

**`articles`** (blog index). A list of mappings: `slug`, `title`, `excerpt`, `category` (str or `None`), `status` (`"published"` or `"draft"`), `published_on` (date or `None`). Production lists published articles only. Order newest first.

**`article`** (blog article). The fields above plus `meta_description` (str), `related` (`"logiflex"`, `"freight"` or `"ecommerce"`) and `body_template` (str). The body is a Django template in `templates/blog/articles/` written by the frontend and autoescaped like any template. No stored HTML is rendered and no `|safe` is used. The simplest content source is a small in-code registry of article metadata maintained by Codex. A CMS is out of scope.

## Indexing controls (owner-approved 2026-12-12, Codex implements)

1. **Indexing is disabled by default.** `public_site.indexable` is true only in production, after release authorization. Absent or false, every public page emits `noindex, nofollow`.
2. **Canonical origin.** Production configures an explicit HTTPS canonical origin (`public_site.canonical_origin`). Production never derives canonical URLs from the request host.
3. **`X-Robots-Tag: noindex` outside production.** Every non-production environment sends this header on all responses. It is required, not optional, and it backs up the page-level meta tag.
4. **Sitemap exclusions.** `/sitemap.xml` exists only when indexable. It lists the public routes above, excluding:
   - unpublished (draft) articles;
   - the sample report while it shows the pending state;
   - privacy and terms while their legal text is pending.
   The templates already force `noindex` on these pages, whatever the site flag: draft articles, `public/sample_report.html`, `public/privacy.html` and `public/terms.html`. Each override is removed when the approved content arrives.
5. **`/robots.txt`.** It is `Disallow: /` unless indexable. Otherwise it allows the public pages and disallows `/account/`, `/workspace/` and `/admin/`.
6. **Staging access protection (P10).** Staging must sit behind access control, for example authentication or an IP allowlist, before it holds anything not meant for the public. `noindex` keeps pages out of search results. It does not stop anyone from opening them.
7. **`robots.txt` is not a security control.** It is a public request that well-behaved crawlers may honour. It neither authorizes nor protects anything, and it can reveal the paths it names. Private pages stay protected by authentication and authorization, never by `robots.txt` or `noindex`.

## Requested adapter (one small change)

1. Point `core:home` at `public/home.html` and update the `"BizAnalytic V2"` assertion in `tests/test_foundation.py`, which the production homepage no longer contains.
2. Add the `public` namespace with the eleven routes above as `TemplateView`s, blog views reading the registry, and `Http404` for unknown slugs.
3. Add the `public_site` context processor with the defaults above.
4. Add the indexing controls above: `robots.txt`, the sitemap behind the indexing flag with its exclusions, and the non-production `X-Robots-Tag` header. Staging access protection follows in P10.
5. Later, P6B: supply `sample_report`; P8B: add `advisory:inquiry`.
