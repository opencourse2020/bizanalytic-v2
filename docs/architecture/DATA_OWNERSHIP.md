# Data ownership · PD-03 and PD-10

## Identity and access

P2 authenticates an account. `AUTH_USER_MODEL` is `accounts.User`. Use `settings.AUTH_USER_MODEL` for foreign keys and `get_user_model()` at runtime. Lowercase and trim the entire email for sign-in and ordinary writes. A unique column and PostgreSQL check reject duplicates, empty values and noncanonical case or surrounding spaces. No provider-specific alias rewriting. Validate syntax in forms. BigAutoField supplies internal keys. An identifier never grants access.

In P4 give each workspace exactly one required owner. A future membership relation can extend the policy without changing dataset ownership. Store workspace scope on business records including versions, jobs, reports, opportunities and purchases. Enforce matching workspace across related objects. Keep public marketing content and independent lead inquiries outside customer scope. Record explicit permission and restrict staff access before attaching report context to a lead.

1. Resolve authenticated, active, verified identity and allowed workspace server-side. Ignore untrusted owner claims.
2. Filter by authorized workspace **before** retrieving an object, listing history, counting, exporting or changing state. Apply entitlement and action checks independently. Deny without revealing another workspace's metadata.
3. Recheck scope in services and on task execution, retries and result publication. Enqueue identifiers only. Handle revoked rights and deleted inputs safely.
4. Staff status alone grants no customer-data right. Limit admin queries, actions and downloads by purpose and permission. Audit actor, reason, workspace and outcome. P2 admin manages identities only.

## Files

Only `static/` and application static assets may feed public `STATIC_ROOT`. `PRIVATE_ROOT` separates `uploads/`, `reports/` and reserved `tmp/` processing space. Default and reports storage reject URL generation. No media route exists. Keep private roots outside all web aliases, enforce service-user permissions and disallow symlinks into public trees. Use service-owned temporary directories for future parsing and clean them on success, failure and cancellation. P2 accepts no customer uploads.

In later phases generate opaque workspace-specific storage keys on the server. After checking workspace, retention and entitlement on each request, stream an attachment through Django or a protected internal web-server location. Never trust filenames or client-supplied paths. Apply configurable deletion to originals, derived files, temporary copies, database state and backup expiry under approved policy. Retention periods remain open.

P4 onward must test two unrelated owners, anonymous access, disabled and revoked accounts, mismatched parent/child IDs, lists, guessed links, staff actions, queued retries, cached results, direct storage URLs, exports and deleted objects. Include positive controls and assert no data, counts or side effects cross scopes. P2 tests cover only the current storage and identity boundaries.
