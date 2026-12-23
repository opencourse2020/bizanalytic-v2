# P8B frontend handoff

Use the public named route `advisory:inquiry` with exactly one query parameter `service=freight` or `service=ecommerce` to select the service. Existing marketing, pricing and contact CTAs already resolve it. Keep the service parameter on POST. The historical mock is `templates/advisory/advisory_inquiry_prototype.html`. The working app-level templates are `p8b_advisory/inquiry.html` and `p8b_advisory/received.html`. P8C owns final advisory frontend presentation.

| Context or field | Contract |
|---|---|
| `form`, `service`, `service_label` | Django form (bound on redisplay), validated service key and human label. Render field, non-field and hidden-field errors; preserve keyboard-accessible labels, submitted values and native CSRF token. |
| `submission` | Hidden opaque server-issued field. Render the supplied value. Invalid or expired forms include a link to open a new form. |
| `name`, `email`, `company`, `details` | Max lengths 120, 254, 160 and 3,000. Current defaults require name and validated email. Respect the form's required flags. |
| `modes`, `annual_spend` | Freight only. Multiple mode choices and one provisional annual USD band. |
| `monthly_orders`, `carriers` | E-commerce only. One provisional monthly band and optional carrier text, max 200. |
| `share_report`, `report` | Available only with an eligible workspace. Unchecked checkbox and optional integer report ID. A referral may prefill `?service=freight&report=<id>`. Prefilling grants no permission. Explicit consent requires an authorized exact report. |
| Confirmation | Redirect after success. The static confirmation reveals no personal information. Refresh is safe. |

Read choice values and labels from the Django fields. Use the exact disclosure of identifier, report type and creation date. Keep the consent box optional. Provide a path to submit without sharing after a report validation error. Use ordinary form submissions without JavaScript where possible. Never add a file upload, pricing quote, response deadline, automatic report selection or client-side eligibility logic.

Verify both service CTAs, validation redisplay, mobile layout, keyboard focus order and confirmation. Handle 400 form errors, stale form conflict (409), rate limit (429) and native CSRF (403). Staff workflow remains in Django admin. P7D may link to an advisory inquiry with the exact report ID when separately authorized. The P8B backend has no dependency on the concurrent P7D checkout. [Persistence, permissions and notification contract](P8B_ADVISORY_CONTRACT.md)

Support-managed consent withdrawal is a production prerequisite. Self-service withdrawal and wider evidence disclosure require separate authorization. P8C owns final presentation. [Accepted integration](../architecture/P8B_CLOSEOUT_REPORT.md)
