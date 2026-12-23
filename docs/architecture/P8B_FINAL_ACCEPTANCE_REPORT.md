# P8B final acceptance

The owner accepted PD-09 and FR-CON-001/002 implementation, P8B-P01–P08 and P8B-G01–G07. Name and email are required by default. Qualification answers are optional. Pilot rates, USD spend bands and monthly order bands remain provisional. Historical band codes retain their meanings. The staff queue records responsibility, follow-up, transitions and closure reasons, with a revision check and append-only workflow events.

The unchecked consent box names the exact metadata scope: report identifier, type and creation date. An authorized workspace owner must opt in for an exact report. Staff display requires additional permission and rechecks current report access. P7D may prefill the ID through the named inquiry route; that act grants no access. Support-managed consent withdrawal is a prerequisite for production. Self-service withdrawal and broader sharing require separate authorization.

## Verification

The final local rerun passed 497 PostgreSQL tests in 221.20 seconds, including the 11 focused advisory cases. All three native browser tests passed in 29.99 seconds. Verification also passed dependency lock, Ruff lint and formatting, Django initialization, migration drift and applied migrations, and the non-eager Redis/Celery worker smoke. The tests cover concurrent form replay, altered payloads, invalid tokens, CSRF, staff access and assignment, stale edits, consent-free submissions, foreign reports, loss of access and notification failures. Form expiry uses Django timestamp verification with a 3,600-second maximum. The focused suite exercised invalid tokens; it did not separately time-travel an expired token. [Commands and initial evidence](P8B_COMPLETION_REPORT.md)

The approved Dataset B SHA-256 values matched the adapter constants: JSON `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7` and PDF `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54`. The inventory preserves both frozen engines and P8A/P7C implementations. PR #7 retained its historical target and P7D retained its independent worktree.

## Implementation inventory

- `DECISIONS.md`
- `HANDOFF.md`
- `PROJECT_STATUS.md`
- `apps/advisory/__init__.py`
- `apps/advisory/admin.py`
- `apps/advisory/forms.py`
- `apps/advisory/migrations/0001_initial.py`
- `apps/advisory/migrations/__init__.py`
- `apps/advisory/models.py`
- `apps/advisory/services.py`
- `apps/advisory/templates/p8b_advisory/inquiry.html`
- `apps/advisory/templates/p8b_advisory/received.html`
- `apps/advisory/urls.py`
- `apps/advisory/views.py`
- `config/settings/base.py`
- `config/urls.py`
- `docs/architecture/P8B_COMPLETION_REPORT.md`
- `docs/contracts/P8B_ADVISORY_CONTRACT.md`
- `docs/contracts/P8B_FRONTEND_HANDOFF.md`
- `docs/product/P8B_OWNER_DECISIONS.md`
- `tests/browser_p8b.py`
- `tests/p7a_urls.py`
- `tests/test_p8b_advisory.py`
- `tests/test_public_adapter.py`
