# Frontend and backend contract v1 · P2 review

| Name | Route | Contract |
|---|---|---|
| `core:home` | `/` | GET/HEAD, temporary `core/home.html`, standard request context only |
| `core:live` | `/health/live/` | GET/HEAD, 200, GET returns `{"status":"ok"}`, no cache, no dependency check |
| `admin:index` | `/admin/` | Django staff administration, sign-in required |

Use `app_name:view_name` with Django reverse or `{% url %}`. Codex owns routes, permissions, views, forms, validation, page data, settings, services, backend tests and deployment. No public customer API exists yet.

Claude Code owns presentation under `templates/` and `static/`, including Bootstrap 5 integration. Use `templates/layouts/base.html` with `title`, `content` and `scripts` blocks when P3 introduces it. Place pages at `templates/<app>/<page>.html` and shared fragments under `templates/components/`. Keep root 400, 403, 404 and 500 pages independent of database and authenticated context. Use `{% load static %}` with `css/`, `js/` and `images/`. Never link to private storage directly.

Django provides `request`, `user`, `perms` and `messages` on normal rendered requests. Check `user.is_authenticated`. Email is private. There is no username or workspace context today. P4 should supply `workspace` only after authorization, with absent or null meaning no selection. Visibility never replaces backend authorization. Agree new page fields, types, optionality, states, units and examples before integration.

Use bound Django forms with labels, help text, field and non-field errors, keyboard focus and accessible error summaries. Include `{% csrf_token %}` on internal POST forms. Use safe methods for reads. Render messages with escaped text and accessible status semantics. Keep autoescaping on for all inputs, including AI output. Show generic denial and failure states without internal diagnostics.

Use labeled synthetic examples only in isolated prototypes or tests. Never populate live fallbacks with mock data. Coordinate contract changes, version, affected templates and integration tests in HANDOFF.md before changing agreed behavior.
