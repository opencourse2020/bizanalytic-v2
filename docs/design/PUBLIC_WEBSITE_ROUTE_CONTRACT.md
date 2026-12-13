# Public website route and context contract · P7A

**Final revision-3 checkpoint.** The public page now renders the approved corrected document and supplies its verified PDF. The accepted JSON and PDF live in `docs/samples/p6b-v2/B/`. The original F7 references and pending-page descriptions below document the earlier checkpoint. The current page retains noindex protection and sitemap exclusion. [Final acceptance evidence](../architecture/P7A_FINAL_ACCEPTANCE_REPORT.md)


The owner approved routing and indexing under P7A-D2 and P7A-D4. The integration branch mounts these routes in the project URLconf. The frontend harness continues to support isolated template review. [Actual routes](../../apps/core/public_urls.py) · [Integration tests](../../tests/test_public_adapter.py)

## Routes

All public routes are GET and HEAD only (`require_safe`), need no sign-in, use no database for anonymous visitors except where noted, and render inside `layouts/public.html`, never the workspace shell.

| Page | URL | Name | Template | Context beyond the standard request context | Missing or unavailable state |
|---|---|---|---|---|---|
| Homepage | `/` | `core:home` (exists) | `public/home.html` | none | — |
| LogiFlex | `/logiflex/` | `public:logiflex` | `public/logiflex.html` | none | — |
| Freight Advisory | `/freight-advisory/` | `public:freight_advisory` | `public/freight_advisory.html` | none | Inquiry CTA falls back to Contact until P8B |
| E-commerce Advisory | `/ecommerce-advisory/` | `public:ecommerce_advisory` | `public/ecommerce_advisory.html` | none | Same |
| Pricing | `/pricing/` | `public:pricing` | `public/pricing.html` | none in P7A; P8 may supply approved prices | "$49 one-time purchase", shown as provisional. What one purchase covers is a P8A decision. |
| Sample report | `/sample-report/` | `public:sample_report` | `public/sample_report.html` | `sample_report` | The backend supplies the approved pair when available. The template displays its pending state until Claude completes P7A-CL-FINAL. |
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

The public site context processor supplies all three keys. `PUBLIC_CANONICAL_ORIGIN` is required at production startup and validated as an HTTPS origin without user information, path, query or fragment. `PUBLIC_CONTACT_EMAIL` defaults to an empty string and accepts a valid, owner-approved address. `PUBLIC_INDEXING_ENABLED=1` is effective only in production, subject to release approval. Default, test and staging responses carry the indexing safeguards.

## Page context

**`sample_report`** is either None or the exact fields of the approved static public JSON plus `pdf_url`. Its schema includes `sample_version=public-sample-1`, `synthetic=true`, `version=report-1`, `pdf_version=pdf-1`, `kind=advanced`, `interpretation_origin=fallback` and `interpretation_reason=disabled`. Render `title`, `subtitle`, `scope` and ordered `sections`. Each section has a title and ordered entries. Each entry has `title`, text `lines`, optional local `ref` and `citations` containing `label` and local `target`. Display supplied text, financial classifications and qualifications as escaped content.

The GET/HEAD route `public:sample_pdf` at `/sample-report/download.pdf` serves the verified PDF bytes as an attachment. Both endpoints check the two F7 hashes together. Missing, unreadable or mismatched files give the page a None context and the PDF endpoint a 404. The download carries a noindex header. [Sample handoff](../samples/p6b-v1/README.md)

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

## Integration checkpoint

The project mounts the routes above plus `core:robots` at `/robots.txt` and `core:sitemap` at `/sitemap.xml`. The sitemap is available only when production indexing is enabled. The sample page, PDF, draft articles, pending legal pages and private routes are excluded. The draft registry and approved template paths live in `apps/core/public.py`. The frontend sample presentation and real-route browser review belong to Claude. [Integration report](../architecture/P7A_INTEGRATION_REPORT.md)
