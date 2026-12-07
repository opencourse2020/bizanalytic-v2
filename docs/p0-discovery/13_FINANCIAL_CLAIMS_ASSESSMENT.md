# 13 · Financial claims and reproducibility

**Recommendation.** Withhold the combined annual savings claim. The inspected methods produce historical differences, scenarios and review candidates. None of the inspected public figures establishes a verified customer saving. Separate the decision to investigate from the decision to book a benefit.

[Source key and revision](05_V1_ANALYTICS_CATALOG.md) · [Arithmetic tests](06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md) · [LP witnesses](08_OPTIMIZATION_VALIDATION.md) · [Proposed opportunity record](proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md)

## Evidence classes

**Computed** means calculated on an input frame when that path succeeds. The review used synthetic inputs only. **Scenario** means a counterfactual under assumptions. **Proxy** means a statistical deviation valued with an assumption. **Generated** means model-written narrative, without a guarantee of grounding. **Illustration** means authored sample content, even when it claims a solver or savings basis. **Unsubstantiated** means the underlying evidence, customer cohort, license or benchmark was unavailable. A correct addition verifies arithmetic only. Price offers are separate commercial statements.

## Runtime ledger

| ID and basis | Current baseline, alternative and unit | Recurrence, costs and overlap | Decision |
|---|---|---|---|
| FIN-01 · O104–229, scenario | Rounded carrier-share weighted base versus minimum expected base per shipment, difference × upload count. Only optimal status feeds total. | Assumes one month and multiplies by 12. No rate tiers, tenders, transition cost or penalties. Competes with repricing and carrier-specific invoice changes. | Mathematically possible under explicit coefficients. LP09 changes sign under fixed demand. Require matched rate card, constraints, acceptance and sensitivity. |
| FIN-02 · O332–475, computed proxy | Positive excess of lane base-plus-accessorial rate over fleet shipment median × mean miles × lane count. | Labels the entire file monthly and scales ×12. Assumes median attainable, no cost of consolidation, no delay risk. Same shipments can appear in FIN-01, 03 and 04. | Signal for contract review. No revenue, defensible variable cost or proof of negative margin. |
| FIN-03 · O678–764, assumption | Driver rate excess × miles or absolute standardized service deviation × $50 × n/20. Dispersion contributes zero. | Assumes one month, complete recovery and ×12. No risk adjustment, training costs, causal diagnosis or penalty ledger. Fuel and base exposures can overlap. | Investigate work allocation. No coaching ROI, realized loss or personnel judgment. |
| FIN-04 · O805–937, computed proxy | For a high outlier, actual screened amount minus group median. Low flags add zero. | Period gaps ×12. No contractual entitlement, confirmed error, recovery probability, dispute cost or recurrence test. | Retain as an invoice queue. Recognize a confirmed credit once and price future prevention separately. |
| FIN-05 · O963–1015, V2556–2567, aggregate | Sum of four annual amounts, defaulting missing or failed parts to zero. Stored fields feed T/reports/full_report.html:70–82 and health_check.html:128–134. | Missing and nil are indistinguishable. Same invoice can fund several independent hypotheses. A one-time refund and future negotiated avoidance can reference the same charge. | Suppress until the baseline, interaction, time horizon, missing components and net costs are reconciled. |
| FIN-06 · R248–307,421–480, L917–1300, generated | Action values, financial-impact strings, savings explanations and predictions can be written independently of stored totals. | No observed currency, date, factual reference, scope or reconciliation validator for these strings. | Allow only approved numeric references. Reject new amounts and unsupported explanations. |

**Synthetic recurrence witness.** The 20-row window is January 1–20. A $70 lane screen becomes $840. The 200-row window spans January 1–28. The $8,500 lane gap and $500 invoice gap become $102,000 and $6,000. The code would sum these two components to $108,000 if others contributed zero. This is a conditional reconstruction, not a run of the full pipeline. T060 is a high Near-lane charge inside the same lane screen. At the fixed reference rate, removing its $500 premium also reduces the lane gap by $500. Counting both would claim that portion twice. Neither window establishes twelve comparable months.

## Sample and marketing ledger

Line references use the [evidence key](05_V1_ANALYTICS_CATALOG.md). The two stored PDFs are `bizanalytic/static/consulting/freight-spend-audit-sample.pdf` (3 physical pages) and `bizanalytic/static/consulting/ecommerce-shipping-audit-sample.pdf` (4 physical pages). Page references below use physical PDF order. Claims were reconciled from local report text and tables. No account, payment, external tariff or customer record was accessed.

### FreightOps illustrative reports

T/freightops-report-template.html is the reference for the following line numbers. T/freightops-report.html repeats these blocks one line later. T/freight-health-check.html:329–375,395–423 repeats headline and selections. V79–121 connects sample views. The fixed statements cannot be attributed to the chart source or a particular solver run.

| ID and source | Claim | Independent test and disposition |
|---|---|---|
| FIN-07 · 743–760,1147–1159 | $42,680 annual = $18,240 allocation + $12,100 lanes + $8,160 coaching + $4,180 invoices | Addition agrees. Inputs mix annualized assumptions and unverified invoice recovery. No joint scenario, implementation expense or period justification. |
| FIN-08 · 773–776,879–885, also T/about-us.html:444–445 and aboutus.html:577–578 | Shift 35% of a carrier's work at $96 less/load. $18,240/year and 47% → 54% service. | $18,240/$96 requires 190 moves/year. At 36 observed loads and 35%, 12.6 theoretical moves × $96 × 12 = $14,515.20 if monthly and all eligible. Applying 56.0% versus 41.7% to 12.6 out of 127 improves the fleet by about 1.42 points, short of seven. The stated 1.78 multiplier matches **odds**. Probability ratio is 1.34. No reproducible LP certificate. |
| FIN-09 · 783–785,1057,1151–1152 | −$84 contribution per load, 12 loads, $12,100 annual, three lanes elsewhere. 28 outbound vs 11 inbound implies $1,632/month. | 12×84=$1,008 and ×12=$12,096, close to the rounded headline for one lane. Three-lane bridge absent. The flow difference is 17. $1,632 implies $96/trip, or 240 mi/trip at $0.40/mi. Empty movement, revenue and avoidable expense are unverified. |
| FIN-10 · 792–794,982–986,1155–1156 | $0.52 vs $0.38 per mile, 2.3 SD, $380/month, $4,560/year for one driver and $8,160 for two | $380×12 agrees. $0.14/mi would need about 2,714 miles/month. Additional $3,600 lacks a complete bridge. No cause, gallon data, actual training effect or costs. |
| FIN-11 · 1088,1107–1133,1159,1173 | Four of 127 invoices, $4,180 headline and $3,180 action | 4/127 rounds to 3.1%. Differences $380 + $500 + $1,816.34 + $484 = **$3,180.34**. Headline exceeds the rows by $999.66. Action agrees to whole dollars. A median difference is no proof of overbilling. |

### Freight Spend Audit illustration

K/freight/sample.html:92–133,161–177 and freight PDF pp. 1–3 describe 142 Q3 shipments, four carriers and eight lanes. The HTML displays a subset of invoice rows.

- **FIN-12.** $14,200 + $11,520 + $8,400 + $4,300 = **$38,420**. The fourth amount has no complete workpaper in the sample. No net benefit or implementation costs are shown.
- **FIN-13.** A $96 difference agrees with $1,078−$982. A 40% shift of the cited 31% share of 142 quarterly loads gives about $6,761.47/year even if all such loads qualify and four identical quarters recur. The stated $14,200 requires about 148 moves/year. Applying the displayed 72.4% vs 41.3% difference to that share gives +3.86 points, short of 58% → 67%. The 1.75 multiple here agrees with a probability ratio. The $96 is a per-switched-load difference, not a demonstrated fleet-wide average drop.
- **FIN-14.** The six p. 3 differences $1,672 + $440 + $480 + $420 + $380 + $448 sum to $3,840. Six of 142 rounds to 4.2%. $11,520 is three times $3,840, with no disclosed bridge from a Q3 observation. Fourfold extrapolation would also need evidence. The displayed $1,490 vs $1,042 gap is about 43%, while $1,560 vs $1,180 is about 32%, below the claimed 36% lower bound.
- **FIN-15.** Three lane shipments at $2.47/mi and a proposed price above $2.10/mi cannot determine an $8,400 contribution improvement without distances, payer role, revenue, avoidable expense, demand response and alternatives. Capacity of a proposed backup carrier is unverified.

### E-commerce Shipping Audit illustration

K/ecommerce/sample.html:106–218 and parcel PDF pp. 1, 2 and 4 show 24,000 packages for Q3–Q4 and also reference 48,000 annual volume. The period of each count must be specified before multiplying.

| ID | Assertion | Independent assessment |
|---|---|---|
| FIN-16 | $31,200/year = $14,400 carrier + $9,600 packaging + $7,200 surcharge | Addition agrees. 4,320×($7.20−$4.10) = **$13,392**, $1,008 below the first claim. Unit difference is about 43%. 3,000×$3.20 = $9,600 if every package escapes the charge and costs do not rise. |
| FIN-17 | $5.70 → $3.40 across 21,360 packages, $7,200 partial or $49,128 elsewhere | $2.30×21,360 = $49,128. $7,200 implies 14.66% applicability, without a stated eligible set. A switch away from this carrier can remove those same fees. No verified volume tier, contracted price or residual eligible count. |
| FIN-18 | Surcharge schedule and address savings of $15,000+ | Counts × unit rates agree for 21,360×5.70=$121,752, 24,000×1.84=$44,160, 5,520×3.20=$17,664, 840×18=$15,120, 1,200×4.50=$5,400, 360×16=$5,760 and 480×5.50=$2,640. These counts fit 24,000, not a proven annual period. At the stated $15,120 annual exposure and $50–100/month tool expense, even 100% prevention nets at most $13,920–14,520 before implementation. |
| FIN-19 | 55% in Zones 5–8. $9.14 vs $5.47. Carrier advantage 28–40%. Second site saves $18,000–24,000/year. | Share sum agrees. Displayed weights and prices imply about $9.10 vs $5.56. The displayed carrier table spans about 25–32% differences. Exact mix, rates and rounding are missing. At 48,000×55%×34%×($9.14−$5.47), a simple unadjusted transfer gives $32,941.92. No bridge to the claimed range, local demand model, inventory, fixed-site or handling costs. |

### Other authored and marketing claims

| ID and evidence | Evidence class and conclusion |
|---|---|
| FIN-20 · T/samplereport.html:225–240,307–352 and `bizanalytic/logiflex/utils/sample_report_data.json:8–10,67–101` | Separate illustrations. HTML gives 200 shipments, $199k, 33.5% delayed, roughly $2.01/mi and forecasts 5–8% added indirect cost and up to 12% profitability effect. $199k implies about $995/load. JSON asserts $25k–40k quarterly loss, a 50% shift of 47 loads, 29.5% delay, $198.5k new cost and about $10.2k saving. This implies about $208.7k baseline, which cannot simply be joined to the HTML. A 10% shock of $3,987.96 implies $39,879.60 exposed spend under linear pass-through. No supporting penalty, volume, price elasticity or validation series. |
| FIN-21 · `bizanalytic/templates/template.html:29–52,65–66,103–134` | Illustrative or unattributed prose. $0.41 vs $0.42/mi, $3,200 monthly losses, $2,800 recoverable, $2,500 routing, $1,200 carrier and $1,000 training imply $4,700 of listed actions if added, exceeding both headline amounts. A further $1,500 at $0.02/mi requires 75,000 affected miles. Delay, vehicle, idle, fuel and margin sensitivities lack a forecast, matched controls or distinct interventions. Authorship by an LLM is unverified. |
| FIN-22 · T/landing_free.html:139–150,181,244 and T/index.html:69 | Unsubstantiated “most” customers finding $5,000–25,000, illustrative 22% lane gap and advertised profitability. No denominator, customer outcome file, period, revenue basis or distribution. A generic peer comparison is not a verified industry benchmark. |
| FIN-23 · K/freight/service.html:66–117 and T/about-us.html:299–307, T/aboutus.html:403–410 | Unsubstantiated $2,352 mean per-lane overpayment, typical 8–15% reduction, audit firms at $100k+/year and software at $50k–200k/year. The $16k–30k/month on $200k/month is correct conditional arithmetic. No source cohort, recovery records or comparable vendor evidence. |
| FIN-24 · K/ecommerce/service.html:84–135,182–185,251 | Unsubstantiated 10–25% typical reduction, 30% carrier example, residential charge contrast and volume benchmarking. 3,000×$6.50=$19,500/month. $4 extra on 30% costs $1.20 per shipment across the book, reaching $1,200 at 1,000 loads. Separate vignettes are not evidence for each other. |
| FIN-25 · K/freight/service.html:304–326, K/ecommerce/service.html:350–383, T/about-us.html:388–412, T/stripe_pay.html:162–312, T/reports/health_check.html:269–311 | Commercial copy, not savings. Freight $2,500–5,000 or $1,500–3,000/month, parcel $1,500–3,000 or 20% of confirmed first-year savings with $5,000 cap and waiver under $2,000/year. Verify what counts as confirmed and subtract fees. Free/$49/$99, a $49 upgrade and alternate historical tiers are not proof of current entitlements. See [WP1-R05](WP1_QUALITY_REVIEW.md). |

## What would make a claim defensible

1. Fix scope, grain, real observation dates, invoice basis, currency, eligible demand and service quality. Keep observed baseline, alternative, unserved demand and rejected cases visible.
2. Estimate the **combined** scenario for each affected charge. Use a common baseline and explicit exclusions or incremental marginal effects. If overlap cannot be resolved, report candidates separately without a combined total.
3. Show gross difference, implementation, fees, recurring cost, expected service losses and period net. Split one-time credits from recurring changes. Require frequency, seasonality, ramp, retention and supported annual volume before any annual forecast. Report ranges and an adverse case. Unknown is not zero.
4. Verify against contract, invoice or operating record, then compare realized results to a volume- and mix-adjusted baseline. Retain sign-off and distinguish model output, accepted opportunity, realized benefit and cash collected.

The [synthetic overlap example](proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md) demonstrates why three plausible amounts cannot simply be added. No marketing rate, savings threshold, subscription rule or V2 financial methodology is approved by this assessment.
