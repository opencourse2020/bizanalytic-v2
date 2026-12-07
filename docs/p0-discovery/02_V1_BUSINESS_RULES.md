# V1 business rules

The [business-rule catalog](catalogs/business_rules.csv) gives triggers, conditions, exceptions, source locations and approval needs. The observations describe V1 source. V2 commercial and operational policies require owner approval.

## Pricing and entitlement reconciliation

`bizanalytic/templates/logiflex/stripe_pay.html:166`–436 contains displayed and alternate price blocks with $0, $5, $29, $49 and $99 values. Treat these as historical template evidence until visibility, SKU mapping and actual offers are verified. `PricingPlan` stores a decimal price plus Stripe references; its Growth and Pro choice labels mention $49 and $99. No live plan records or Stripe prices were checked. `Pricing_PageView` selects the template and passes login state. The singular checkout callable requires a plan argument absent from its URL pattern, while alternate checkout code also exists. Source anchors are `bizanalytic/logiflex/models.py:94`, `urls.py:51` and `views.py:1041`, all in the LogiFlex app.

- Growth initialization allows five lite reports and renewal/reset allows three. Both allow five advanced reports. Pro uses ten lite and 1,000 advanced. The daily plan uses a seven-day reset and adds report credits. Quarterly logic exists while the plan choice is commented out.
- Eligibility invokes quota reset with its date guard commented out. Legacy and new report paths coexist. The signed-in advanced upload debits usage before validation and its lite branch permits a missing payment earlier than it dereferences that payment.
- The callback handles checkout completion, invoice paid, payment failure and refund. Staff review pause, cancel and resume requests. External Stripe state, offer availability, upgrade and downgrade rules, duplicate-event handling and refund reconciliation remain open.
