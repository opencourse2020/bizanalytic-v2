# Accounts and workspace contract · owner-approved P4 baseline

The owner accepted this contract under P4-C-FINAL (D-029). It adds P4 routes and fields to [frontend/backend integration contract v1](FRONTEND_BACKEND_CONTRACT.md). The app-local `p4_accounts/` and `p4_workspaces/` templates provide functional markup for verification. Claude Code owns shared layouts, components and visual design. Coordinate replacing these templates through the shared handoff.

| Django route name | Path | Inputs and successful behavior |
|---|---|---|
| `accounts:register` | `/account/register/` | GET form. POST `email`, `password1`, `password2` → generic check-email page, including duplicates. |
| `accounts:verify_resend` | `/account/verify/resend/` | GET form. POST `email` → generic check-email page. |
| `accounts:verify` | `/account/verify/<token>/` | GET a signed, unexpired link to redirect to a session-bound confirmation form. An invalid or expired GET displays a generic notice. Direct POST remains supported for existing clients and validates the password and one-time nonce. |
| `accounts:verify_confirm` | `/account/verify/confirm/<uuid:confirmation>/` | GET confirmation form. POST the registration password. Invalid password, expired, superseded or replayed confirmation returns 400. A successful POST verifies the account. |
| `accounts:login` | `/account/login/` | GET form. POST email in Django's `username` field, `password`, optional `next`. Same-host redirect or `workspaces:home`. |
| `accounts:logout` | `/account/logout/` | POST with CSRF → login. |
| `accounts:password_reset` | `/account/password/reset/` | GET form. POST `email` → generic check-email page. |
| `accounts:password_reset_confirm` | `/account/password/reset/<uidb64>/<token>/` | GET validates and redirects to a token-free `set-password` URL on success. POST `new_password1`, `new_password2` → reset complete. Invalid links render `validlink=False`. |
| `accounts:settings` | `/account/settings/` | GET verified email and current display fields. POST `first_name`, `last_name` → settings. |
| `accounts:password_change` | `/account/password/change/` | GET form. POST `old_password`, `new_password1`, `new_password2` → password changed. Current session stays active. |
| `accounts:close` | `/account/close/` | GET form. POST current `password` → closure acknowledged, sign-in disabled and current session ended. |
| `workspaces:home`, `workspaces:detail` | `/workspace/`, `/workspace/<workspace_id>/` | GET or HEAD. Return an owned, active workspace. |

Use standard Django context plus `form`, `heading` and, where applicable, `next`, `validlink`, `invalid` and `detail`. Workspace views supply the authorized `workspace`. Account pages receive the active owned workspace when available. An eligible customer may use settings without one. Read its `pk`, `name` and `status` for presentation. Bound forms expose field and non-field errors. Use CSRF tokens for all POSTs. Private forms use no-store and same-origin referrer policy. Emailed verification and raw reset-token responses use no-referrer and no-store, including early CSRF failures. Django exchanges valid reset tokens for its set-password URL. Verification stores one signed token server-side, binds its clean URL to a separate session-specific handle and checks the signature, expiry, nonce and password on submission. Opening a later verification link invalidates the previous form in that session. Both verification POST routes share the existing rate-limit bucket. Never render secrets or reset tokens in page copy or use them in analytics.

Anonymous access to protected routes redirects to sign-in. A verified active customer may use account settings even when their workspace is suspended. Workspace access requires an active, verified, non-staff owner and an active workspace. Signed-in customers without access get a generic 404, including wrong identifiers. IP throttling returns 429 with `Retry-After`. Account throttling uses the normal generic login or recovery response.

## Identity, workspace and storage boundaries

Registration canonicalizes email with the existing Django user manager. Verification links expire after 24 hours and require the registration password. A resend after five minutes replaces the previous link. Password reset links expire after one hour. Email changes and support-assisted recovery of an unverified account need a future workflow. Closure requires the current password, disables access, records the request and retains records for review under a future approved retention and deletion policy.

Each workspace has one owner and the current schema enforces no more than one workspace per owner. Verification and initial workspace creation share a database transaction. Staff use explicit Django permissions for support. Business access does not flow from staff status. Future membership can grant workspace access by policy without moving workspace-owned records.

Future datasets, reports, opportunities and entitlements must have a workspace foreign key. Use `owned_workspaces`, `require_workspace` or `require_owned_object` before claiming a workspace or resolving a record. For Celery pass workspace and object identifiers plus the minimum actor or service context. On execution, reload both, verify the relationship, status and applicable authority, and handle changed access or removed records safely. P5A starts after P4 integration, hosted CI and the P5A-C prompt.

For uploads and reports, future authorized views resolve a scoped record and check its permissions and entitlement first. Then pass its trusted workspace ID, purpose and opaque UUID to `download_private_file`. The physical key is `<workspace_id>/<uuid.hex>` under the configured private root for that purpose. Keep the root and its descendants writable only by the service. Never expose the storage key as a raw path parameter or publish a storage URL. The helper streams a generic attachment with no browser cache and rejects missing or invalid records without disclosing paths.
