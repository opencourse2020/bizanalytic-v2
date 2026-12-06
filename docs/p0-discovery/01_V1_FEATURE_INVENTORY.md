# V1 feature inventory

The [feature catalog](catalogs/feature_inventory.csv) records route and symbol evidence, limitations and provisional V2 relevance. Routed features appear in the richer URLconf. Source-verified utilities may have multiple callers or alternate implementations. An unverified item needs additional evidence before assigning a production status.

| Area | Source-backed coverage |
|---|---|
| Public site | Root redirect, LogiFlex home and free landing, about and call requests, blog, newsletter, legal views and repository robots/sitemap assets |
| Accounts | Allauth signup, login, verification and reset; role-based profile paths, enterprise records and staff administration |
| Reporting | Free samples, legacy uploads, signed-in advanced uploads, parallel preprocessing paths, deterministic statistics, score and optimization utilities, narrative generation, dashboards, detail views and mail tasks |
| Commerce | Pricing templates, Stripe entry points and event dispatch, payments and receipts, quota and change requests, staff adjustments |
| Consulting | Two services with discovery, intake and sample PDF paths; verifiable lead records and staff administration |
| Operations | Django settings, app migrations, media, configured logging, background job and email tasks, reference fuel data and test stubs |

`bizanalytic/consulting/views_old.py` and older report templates remain as alternate source. Production use, abandonment and experimental rollout require owner or deployment evidence. Consulting audit generation, proposal fulfillment, LogiFlex PDF export and live offer behavior are unverified.
