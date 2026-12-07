# WP1 assessment baseline

Assessment date 2026-12-06. The local V1 reference at `D:/django/bizanalytic-v1` was clean on `main` at `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`. The active V2 checkout at `D:/django/bizanalytic-v2` was on `docs/p0-knowledge-extraction` at starting revision `c79468bcf6071504a37ca0cd88e29abe6ea8b36e`, with a pre-existing untracked `.idea/`. Remote URLs were verified from local configuration. [V1 repository](https://github.com/opencourse2020/bizanalytic) · [V2 repository](https://github.com/opencourse2020/bizanalytic-v2)

Evidence paths in this package are relative to the pinned V1 tree. The inspection used Git tree, blob and source searches through PowerShell. Approval-backed shell execution was required because the Windows sandbox helper failed at startup. No source execution or dependency installation was necessary for static evidence.

## Repository structure

- `config/wsgi.py` defaults to `config.settings.production`. Production and local settings extend the richer configuration whose URLconf is `config/urls.py`. Its installed project apps are profiles, LogiFlex and consulting. Production settings define database, Redis/Celery and logging configuration.
- `manage.py`, `bizanalytic/wsgi.py` and `bizanalytic/asgi.py` default to `bizanalytic.settings`, whose URLconf exposes the Django admin. `config/asgi.py` names `coelinks.settings`. These entry points require deployment confirmation before any command that initializes Django.
- Profiles owns the custom user and profile or enterprise models. LogiFlex owns customer records, marketing, billing, shipment processing and reports. Consulting owns service pages and lead flows. Templates, static assets, migrations and requirements are tracked. Django 5.2.4, allauth, Pandas, PuLP and LLM SDKs appear in `requirements/base.txt`; Celery, Stripe and scientific imports are visible in source.

Actual deployment configuration, fixtures for live plan rows, private data and third-party account state were unavailable. Source routing indicates intended reachability under the richer settings. Runtime reachability, installed dependencies, integrations and deployment remain unverified. No application tests were run. See [checkpoint verification](README.md).
