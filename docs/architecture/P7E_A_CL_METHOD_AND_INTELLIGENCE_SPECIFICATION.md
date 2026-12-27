# P7E-A-CL · Method and intelligence specification

**Status: approved by the owner with conditions, recorded 2026-12-27. Nothing is implemented.** The wording still needs a logistics review before final acceptance. Conditions are in the [decision table](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#5-owner-decisions).

[Architecture and scope](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md) · [Validation and handoff](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md) · [Completion report](P7E_A_CL_COMPLETION_REPORT.md) · [Evidence tags](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#2-sources-and-evidence-tags)

## 1. Rules shared by all methods

| Topic | Rule |
|---|---|
| Arithmetic | Decimal, 38 digits, as in the engine. Calculate on exact values and round once, for display only, with the [numerical standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md) |
| Charge | The confirmed inclusive total, zero or above. This is the existing definition of a usable charge |
| Zero | A recorded zero is a value and counts |
| Missing | Null with a reason. Never zero, never estimated |
| Credit | A recorded negative total. Not usable, not missing, counted separately |
| Rates | Always shown with both counts |
| Existing minimums | Three observations and 80% coverage, from [thresholds-1](../contracts/OPPORTUNITY_RULE_REGISTRY.md). No new minimum is introduced |
| Ties | Exact value, then the stable entity key. Never database order |

### 1.1 The comparable-month gate

Methods M02 and M05 and every trend sentence use one gate. A month passes when all of these hold:

1. The declared period covers the whole month.
2. **No charge is missing.** Every accepted shipment has a usable charge or a recorded credit.
3. The charge basis is confirmed as inclusive.
4. It has at least three usable charges.

The credit is excluded from the average, shown on its own, and both counts are disclosed (usable and accepted).

**What is new:** condition 2 separates credits from gaps. The approved direction is strict about missing data. A credit is not missing data. The engine's existing volume bridge does not make this distinction, and it stays as it is.

| Dataset | Strict: every shipment has a usable charge | **Approved: none missing, credits allowed** |
|---|---|---|
| A | No month passes: 30 charges are missing each month | Same |
| B | January fails because of one $40.00 credit. The period result starts in February: +10.75% [P] | All six months pass. January to June: +12.72% [P] |

This is decision P7E-D-03, approved. **Why a gate matters:** in Dataset C, dropping a single February charge turns a 20.00% rise into 12.00% (section 7.4).

## 2. Methods

| ID | Name | Status |
|---|---|---|
| [M01](#m01) | Monthly change | Existing, select |
| [M02](#m02) | First to latest month | **New** |
| [M03](#m03) | Volume and unit bridge | Existing, select |
| [M04](#m04) | Carrier, lane and mode shares | Existing, select |
| [M05](#m05) | Monthly charge components | **New** |
| [M06](#m06) | Carrier scorecard | Existing, select |
| [M07](#m07) | Lane facts and matched prices | Existing, select |
| [M08](#m08) | Data gaps and credits | Counts exist; classification **new** |
| [M09](#m09) | Flagged charges and references | Amounts exist; mapping **new** |
| [M10](#m10) | Importance and order | **New** |

### M01

**Monthly change** · existing `comparisons[].changes`

- **Rule:** copy the stored absolute and percentage change for cost per shipment, gross charges, shipments and on-time rate. No recalculation.
- **Period:** the latest 12 comparisons, as in the report today.
- **Status:** `available` if both months pass the gate, otherwise `partial`: values shown, no trend sentence. A zero starting value has no percentage ("Zero baseline"). A missing month gives no comparison.
- **Limits:** months have different lengths and are not normalized. The file cannot prove that a month is complete.

### M02

**First to latest month** · new

| Aspect | Rule |
|---|---|
| Formula | `u = gross charges / usable charges`. Change `= u(latest) − u(first)`. Percent `= 100 × change / u(first)` |
| Endpoints | The first and latest months **in the displayed window** that pass the gate. Both are always named |
| Eligibility | At least three calendar months from first to latest, no calendar gap, same currency and charge basis, positive starting value |
| Months that fail the gate | An endpoint moves inward to the next month that passes, and the omitted month is named. A failing month in between stays listed. It does not affect the endpoint result, but it blocks "every month" wording |
| Share shift between the endpoints | `share(latest) − share(first)` per carrier, lane and mode. Reported beside the change; it does not block the result. **This is not the M04 figure**, which compares neighboring months. Denominators, unlabeled shipments and ties follow [M04](#m04) |
| Two months only | `not_applicable`, because M01 already says it |
| Output | Both averages with both counts, change, percent, largest endpoint share shift per dimension, omitted months, status, reasons |
| Links | The monthly evidence entries of both endpoints |
| Limits | A difference between two months. Not a yearly rate, not a forecast, not a like-for-like price change |

### M03

**Volume and unit bridge** · existing `comparisons[].bridge`

- **Rule:** copy the two stored parts. Volume is the change in shipments times the earlier average. The rest is "cost per shipment and mix".
- **Strict condition, unchanged:** every shipment in both months has a usable charge. Dataset B has no bridge for January to February for this reason.
- **Naming:** the second part is never called price.
- **Failure:** no bridge means `not_supported` with `charge_not_usable`. The report says which months are affected.

### M04

**Carrier, lane and mode shares** · existing `comparisons[].mix`

- **Rule:** report the largest absolute share change per dimension **between two neighboring months**, in percentage points, with the two months named.
- **Denominator:** all accepted shipments of the month. The engine keeps shipments without a label as their own group, so shares add up to 100%. The unlabeled group is shown as "Not identified" and is never called a carrier or a route.
- **New or missing group:** its share is 0% in the other month.
- **Ties:** if several groups have the same largest shift, the report gives the number of groups. It does not pick one as the driver.
- **Neighboring months and endpoints can differ.** A share that rises and then falls back has a large M04 shift and a small M02 shift. "The same share each month" needs M04 to be zero in every comparison. An endpoint shift of zero is not enough.
- **Limit that must stay:** each dimension is checked alone. Equal carrier shares and equal lane shares do not prove that the same carriers ran the same lanes. In Dataset B both are constant, but carrier-by-lane shares move by up to 0.56 points [F].
- **Failure:** a dimension above 100 groups in a month, counting the unlabeled group, has no stored mix. That dimension is `not_supported` for M02 and M04. The others continue.

**Dataset C, shares in percent of shipments** [P]

| | January | February | March | Largest neighboring shift (M04) | Endpoint shift (M02) |
|---|---:|---:|---:|---:|---:|
| Carrier P | 75.00 | 50.00 | 40.00 | −25.00 | **−35.00** |
| Carrier Q | 25.00 | 50.00 | 40.00 | +25.00 | +15.00 |
| Carrier R | 0.00 | 0.00 | 20.00 | +20.00 | +20.00 |
| Lane 1 | 75.00 | 50.00 | 60.00 | −25.00 | **−15.00** |

### M05

**Monthly charge components** · new

| Aspect | Rule |
|---|---|
| Question | Which part of the recorded charge changed? |
| Components | Base, fuel and accessorial. `other` gets its own line if mapped. A field that was never mapped is "Not supplied" |
| Population | Shipments in the month with a usable total **and** a zero-or-above value for every mapped component. The same shipments are used for the total and every part |
| Eligibility | The customer confirmed an inclusive total and distinct components. Base and at least one other component are mapped. The month passes the gate. Every usable charge has all mapped components |
| Formula | Per month and component: `sum(component) / shipments`. Remainder per shipment: `total − sum(mapped components)` |
| Reconciliation | Per shipment first, then per month: parts plus remainder must equal the same total exactly |
| Double counting | Components explain the total. They are never added to it |

| Status | Condition | What the report may say |
|---|---|---|
| `available` | Every remainder is exactly zero | Which component changed and by how much |
| `partial` | Every remainder is zero or above, and at least one is positive | Show the parts and a "Not itemized" line. No conclusion about which part explains the change |
| `unreconciled` | Any remainder is negative | "The separate charges don't add up to the total." No amounts by component |
| `not_supported` | Not mapped, not confirmed, a value missing on a usable charge, or a component is negative | Name the reason |

- **Contribution:** the change of each component between the M02 endpoints, in currency per shipment. With zero remainders, the component changes add up to the total change. No percentage contribution is given, because parts can move in opposite directions.
- **Interpretation limit:** this locates the change in the bill. It does not show that a rate was raised. Dataset C shows why: all three averages rise in February although no carrier changed any price.
- **Tolerance:** none. Every shipment must reconcile exactly before a change is assigned to a component (P7E-D-04, approved). Pilots count how many files and shipments fail by 0.01 or less, so the owner can revisit the rule with evidence. The failure is always shown, never absorbed.

### M06

**Carrier scorecard** · existing metrics per carrier

- **Rule:** one row per carrier: shipments, share of shipments, gross charges, cost per shipment, cost per mile, on-time deliveries with both counts, late count, open shipments, average delay, accessorial share. Open shipments are the stored count with a known status minus the stored count delivered. Dataset B: 12, 7, 12, 7, 12 and 7 [F].
- **Selection:** ten carriers by gross charges over **all** rows, with the existing `ranked()` function. The stored group table is not used, because it keeps only the first 100 carriers in key order.
- **Lowest and highest first, table second.** Extremes are calculated over **all** eligible carriers before the ten rows are chosen. An extreme outside the ten is still named, with the note that it is not in the table. `ranked()` returns only the ten and the group count, so I2 needs the full calculation.
- **A carrier may be named in a sentence** only with at least three usable charges, or three measured deliveries for service, and 80% coverage. Otherwise the table shows the figure and its counts only.
- **Never:** a score, a grade, a color for good or bad, or a service judgment without a customer target. Unnamed carriers are counted on their own line.

### M07

**Lane facts and matched prices** · existing metrics and matched groups

- **Lane row:** direction, shipments, gross charges, cost per shipment, cost per mile, on-time counts, number of carriers. Ten lanes by gross charges over all rows, with the total number of lanes.
- **Matched prices:** groups of comparable shipments with at least two carriers. For each group: lowest and highest carrier average, both names, both counts, and whether it contains a flagged charge. Every group is counted. The full calculation in [optimization/screening.py](../../apps/optimization/screening.py) already returns gross charges, average and count per carrier for every group. The current helper in [reports/services.py](../../apps/reports/services.py) keeps only the gap, the shipment count and the number of carriers. **M07 must keep the averages and counts per carrier.** The stored list stops at 100 groups, so it is not enough for a large file.
- **Named summary:** "lowest in x of y groups" counts only groups where each named carrier has at least three shipments. A tie counts for no one and is reported as a tie.
- **Always beside it:** terms are not confirmed as equal, and one flagged charge can distort an average. In Dataset B the largest gap is $67.10 with flagged charges and $43.70 without them [F].
- **Never:** a gap multiplied by volume.

### M08

**Data gaps and credits** · counts exist, classification new

- **Rule:** for each input, count shipments that lack it: charge, carrier, lane, delivery times, distance, comparable group. Each accepted shipment falls into **exactly one** charge category:

| Category | Condition | Wording |
|---|---|---|
| `charge_missing` | No total recorded | "have no recorded charge" |
| `credit` | Total below zero | "is a credit, listed separately" |
| `charge_recorded` | Total of zero or above | "have a recorded charge" |

- **Check:** the three categories add up to the accepted shipments.
- **Charge basis is a separate warning.** It is one confirmation for the whole dataset, not a property of a shipment. If it is not confirmed, the categories stay as they are, no charge is usable, and the report says: "We don't know if these amounts include everything."
- **Dataset B:** 1,079 usable, 0 missing, 1 credit of −$40.00 [F]. **Dataset A:** 269 usable, 90 missing, 0 credits [F].
- **Consequence:** the current sentence "Resolve missing inclusive charges…" is wrong for Dataset B. See exception [E-09](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#4-freeze-exceptions).

### M09

**Flagged charges and references** · amounts exist, mapping new

| Aspect | Rule |
|---|---|
| Source | Stored `screening.findings`. The screen and both limits stay unchanged |
| One entry per shipment | Group method hits by source row. Keep the list of methods and each method's limit |
| Amounts | Recorded charge, middle charge (median) of the comparable group, their signed difference and the number of shipments in the group. Shown once per shipment |
| Side | Above or below the usual range, listed and counted separately. Never netted |
| Order | Absolute difference, descending, then source row. Ten shown, with the full count |
| Private reference | For flagged shipments only, in the private web report and private PDF of an authorized owner: shipment number, shipment date, carrier, source row, dataset version. Findings use an alias. Where the reference is stored is [open](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#56-private-references) |
| No invoice number | The report says "Invoice number not supplied" |
| Failure | A source row that no longer resolves in the pinned version stops the report. No screened group gives `not_supported`, which differs from "no unusual charges" |
| Limits | Something to check. Not an error, an overcharge or a recoverable amount |

**No total.** Adding the differences needs proof that each shipment counts once, plus an exception to the no-sum rule. It is deferred. For Dataset B, adding all method hits would give $2,493.00, against $1,268.50 for the four shipments [F]. That gap is the reason for the caution.

### M10

**Importance and order** · new

Tiers use the structure of the evidence. There is no score, no weight and no ranking by money.

| Tier | A finding belongs here if it is observed, passes its method's gate, and… |
|---|---|
| **1 · Decide** | It is a blocking data gap; or cost per shipment moved in the same direction in every compared month; or one carrier holds all identified volume, or more than a share limit the customer declared; or a target declared by the customer was missed |
| **2 · Check** | It concerns identified shipments, carriers or records, or shows a pattern without a direction or target |
| **3 · Know** | It is neutral or reassuring, for example stable volume or evenly split carriers |
| **Not assessed** | The evidence is missing. Listed with the reason, never placed last without comment |

- **Blocking data gap:** charges are recorded for fewer than 80% of shipments (the existing coverage limit), or no charge basis is confirmed.
- **Order inside a tier:** a fixed list, then the stable key. Data gap, cost change, carrier dependency, flagged charges, delivery, carrier prices. Accessorials and lanes are not findings of their own. They appear in the cost and carrier topics.
- **The order of findings is not the order of topics.** Findings use this list. Topics on the page have a fixed order ([section 4.6](#46-topics-and-destinations)).
- **Modeled plans are never findings.** They appear only as a marked example in the carrier topic, with the effect on service beside the cost.

**Smallest change that counts.** A change that shows as less than $0.01 per shipment counts as no change (P7E-D-08, approved). This sets the **direction only**. It never says that a change matters. The report always shows the amount **and** the percentage, and never uses "significant". The test uses the [numerical standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md), never a figure rounded for the summary.

| Option for P7E-D-08 | Dataset B: monthly 1.55% to 3.64%, period 12.72% | Comment |
|---|---|---|
| **Display precision only (approved)** | Tier 1 | Invents no limit. May promote a small steady rise |
| Period change of at least 1% or 2% | Tier 1 | Simple, but the number is a business judgment |
| Period change of at least 5% | Tier 1 | May hide a slow rise |
| Limit declared by the customer | Depends | Best long-term answer. Deferred with materiality settings |

## 3. A5 · How conclusions are produced

### 3.1 Three approaches

| | 1. Current interpretation | **2. Fixed rules on evidence** | 3. Hybrid with a constrained model |
|---|---|---|---|
| States what the data shows | No. Prepared sentences without figures | Yes | Yes |
| Can invent a number | No | No | Only if validation fails |
| Same input, same text | Yes | Yes | No, unless the result is sealed |
| External data transfer | None by default | None | Yes |
| Approval needed | None | Method, wording and version | All of that, plus provider, privacy and cost |
| Weakness | True for almost every customer | Limited number of sentences | Harder to test. Value unproven |

**Recommendation:** launch with option 2. Keep option 1 for reports already sealed. Option 3 is deferred (P7E-D-11). The interface stays open for a later, separately authorized evaluation of reasoning that is tied to evidence, not only of rephrasing.

### 3.2 Rules for every sentence

- A rule fires only if every prerequisite is `available`, for the same period and population. Missing evidence is "unavailable", which differs from "false".
- Figures are inserted as formatted by the server, each with an evidence link.
- Two facts may stand side by side. The report never says one caused the other.
- Words that need a limit ("small", "similar", "significant", "poor") are not used. Show both values instead.
- "Unchanged" means exactly zero, or invisible at the displayed precision.
- If no rule applies, say what was checked. No general advice.
- **Plain words.** The customer text uses the words in [section 4.5](#45-one-report-three-levels-of-detail). Technical terms appear only in the records at the end.
- Say "charge" or "cost" when the average moved. Say "price" only for a price on an invoice or a quote, because the average also moves when the shipments differ.
- **Recorded, not paid.** The file shows recorded charges. The report never says "you paid" or "you pay".
- **Forbidden as claims:** savings, recoverable, overcharged, caused by, because of, forecast, yearly equivalents, industry comparison, below standard, carrier fault.

### 3.3 Rule catalog · `synthesis-1`

Braces mark server-formatted values. The wording is what the customer reads, subject to the logistics review (P7E-D-07). The catalog is extensible: a new rule gets a new ID and a new version.

**Cost and volume**

**Order for S01 to S04.** They exclude each other. The first match decides:

1. **Gate.** Fewer than two comparisons, or a month that fails the gate: none of the four fires. The report shows "We can't tell yet if your costs went up" and the **actual** reason, from the table below.
2. **S04** if every change is invisible at the displayed precision.
3. **S01** if every change is visible and above zero.
4. **S02** if every change is visible and below zero.
5. **S03** in every other case, including a mix of visible and invisible changes.

| Reason code | What the customer reads |
|---|---|
| `too_few_months` | "You need at least three months to see a trend. Your file has {n}." |
| `month_missing` | "There are no shipments for {month}." |
| `month_partial` | "{month} is not a full month in your file." |
| `charges_missing` | "The cost is missing for {n} shipments in {months}." |
| `too_few_charges` | "{month} has only {n} usable charges." |
| `basis_unconfirmed` | "We don't know if the amounts in your file include everything." |

Several reasons can apply. All are listed.

| Rule | Fires when | Wording | Otherwise | Allowed inference and counterexample |
|---|---|---|---|---|
| **S01** Rising · M01, M02 | Step 3 above | Headline: "Average cost went up by {change} per shipment." Text: "From {first} to {latest}, the average recorded charge went from {a} to {b} ({percent}). It went up every month." | Step 1 to 5 above | A steady direction. Not a forecast. *One fall in twelve months switches it off* |
| **S02** Falling · M01, M02 | Step 4 above | Headline: "Average cost went down by {change} per shipment." Text as S01, with "went down every month" | As S01 | Never "you saved" |
| **S03** Up and down · M01, M02 | Step 5 above | Headline if changes go in both directions: "Your average cost per shipment went up and down." If visible changes go one way and other months are unchanged: "Your average cost per shipment went {up or down} in some months and stayed the same in others." Text: "It was {a} in {first} and {b} in {latest} ({change}, {percent})." | As S01 | *Dataset C rises, then falls* |
| **S04** Unchanged · M01 | Step 2 above | "Your average cost per shipment stayed at {a}." | As S01 | Says nothing about single lanes |
| **S05** Shipment counts · M01, M03 | One of S01 to S04 fired and shipment counts are known | Same count each month: "Your file has {n} shipments in every month." Otherwise: "Your file has {n1} shipments in {first} and {n2} in {latest}." The stored bridge appears only as a table in the details, headed "How the change in total charges splits up": "More or fewer shipments, at the earlier average" and "Cost per shipment and different shipments" | No bridge: counts only, and the reason | Counts are facts. **They explain nothing about the average and rule out nothing.** The bridge splits the total by arithmetic, not by cause. *Dataset C: shipments and average cost rise with no price change* |
| **S06** Shares · M04 | Mix stored for carrier and lane in every compared month | Every neighboring shift is zero, in the details: "Every carrier and every route had the same share of your shipments each month. The carriers used on single routes can still have changed." Otherwise, in the finding: "You also used different carriers or routes, so these months can't be compared directly." | "We couldn't check if you used different carriers or routes." Names the dimension that is unavailable | Neighboring shifts, never the endpoint shift. *A share that rises and falls back still counts as a change. Dataset B: combinations move by 0.56 points* |
| **S07** Components · M05 | M05 `available` at both endpoints | One part changed: "The whole change is in the {part}: from {a} to {b} per shipment. {Others} stayed at {values}." Several: "Per shipment, the basic freight charge changed by {x}, fuel by {y} and extra fees by {z}." Always: "What we don't know: why it changed. Your carriers may have changed their prices, or your shipments may have been different." | "Your file doesn't show which part of the cost changed." | Where, not why. With a share shift, S06 must follow. *Dataset C: base rises with mix alone* |
| **S08** Budget level · M01 | S01 fired and the latest month is above the period average | In the details: "The average of all months is {avg}. The {latest} average is higher, at {b}. Keep this in mind if you plan a budget." | Silent | A comparison. Not a prediction |

**Carriers, lanes and charges**

| Rule | Fires when | Wording | Otherwise | Allowed inference and counterexample |
|---|---|---|---|---|
| **S09** Matched charges · M07 | At least two comparable groups with two eligible carriers | "{carrier} had the lowest average charge on {x} of your {y} routes. {carrier2} had the highest on {z}." In the details: "We don't know if the carriers offered the same service." With flags: "The unusual charges are part of these averages," with a link to them. "Route" is allowed only if each group is one route. Otherwise: "groups of similar shipments" | "We couldn't compare what your carriers charged." | Worth a like-for-like quote. Not a saving. *A new carrier with one shipment is not named* |
| **S10** Charge beside service · M06, M07 | S09 fired and both named carriers have eligible service | "{carrier} was on time for {a} of {b} deliveries, {carrier2} for {c} of {d}." | "We don't know how often each carrier was on time." | Two facts. Not "better value" |
| **S11** Dependency · M06 | One carrier holds all identified volume and carrier coverage is at least 80% | "Your file shows {carrier} for all {n} shipments. If they can't drive for you one day, you may have no backup." | More than one carrier: silent. The carrier table is in the details | Concentration only. *Two labels may be one company* |
| **S12** Lanes · M07 | At least two identified lanes | Table in the details only: each route with its lowest and highest carrier average | "We couldn't tell your routes apart." | Description. No ranking of efficiency |
| **S13** Flagged charges · M09 | At least one flagged shipment, on either side | "{n} charges look unusual." If both sides occur: "{h} are above the usual range and {l} are below." One entry per shipment: reference, date, carrier, route, recorded charge, typical charge for similar shipments, difference with its sign, number of similar shipments. High: "This does not prove a billing error. There may be a good reason, such as a special service." Low: "Check if something is missing from this charge." | Screened, none: "No charge looked unusual among the {n} we could check." Not screened: "We couldn't check for unusual charges." | A reason to look. Ordered by the **size** of the difference, whichever side. *Two hits on one shipment are one charge. A charge $94 below comes before one $44 above* |
| **S14** Late deliveries · M06 | At least three measured deliveries, 80% coverage, no target declared | "{late} of {n} deliveries were late, typically by {median}." "What we don't know: whether this is a problem for you. That depends on what you promised your customers." | None late: "All {n} deliveries with recorded times were on time." Too few: "We don't know if deliveries were late." | A level. No fault. *Purchased reports cannot collect a target today* |
| **S15** Open shipments · M06 | Status recorded for at least 80%, some not delivered | "{n} shipments still show as in transit. Start with the {m} from {first month}." Then how to find them: "In your file, filter {month} for shipments in transit with no delivery time." No shipment numbers (P7E-D-15 is open) | Silent if none | Late, lost or never updated. The data cannot say |
| **S16** Accessorials · M06 | Accessorials confirmed as distinct, total above zero | In the details of the cost finding only: "Extra fees: {amount} in total, on {n} of {m} shipments." | Not supplied: say so | Recorded charges. A fixed fee is a question, not a finding |

**Data and reliability**

| Rule | Fires when | Wording | Otherwise | Allowed inference and counterexample |
|---|---|---|---|---|
| **S17** Blocking gap · M08 | Charges recorded for fewer than 80% of shipments, or charge basis not confirmed | Headline: "We can't tell yet if your costs went up." Missing charges: "The cost is missing for {n} of your {total} shipments: {n1} in {month1}, {n2} in {month2}… In your file, filter for rows with no cost." Basis: the `basis_unconfirmed` sentence above | Silent. A smaller gap appears in S18, and the affected months are not assessed | The trend is unknown, not flat. *Four credits in a file are not a gap* |
| **S18** Reliability · M08 | Always, one line | Nothing missing: "Every shipment in your file has a recorded amount." Credits: add "{k} is a credit of {amount}. We show it separately, so {eligible} of {accepted} charges are in the average." Gaps: "Only partly. We know the cost of {n} of your {total} shipments." | Charge basis not confirmed: say so instead | How complete the charges are. Not that they are correct, and not that they were paid. *Every charge can be present and still be wrong* |
| **S19** Nothing stands out | No finding in tier 1 or 2 | "We found nothing that needs your attention first." Then list what was not assessed | At least one finding in tier 1 or 2: silent | Nothing found in the checks that ran. Not "all is well". *A file without delivery times can hide late shipments* |

### 3.4 Future hybrid path, not proposed for activation

The rules stay the authority. A model may only choose or rephrase what a rule already permitted.

| Control | Requirement |
|---|---|
| Step H1: select | Input: finding IDs, rule IDs, tiers, permitted sentence IDs. **No values, names or text from the customer.** Output: sentence IDs only, inside the approved order |
| Step H2: rephrase | Separate approval. Input: the permitted sentence with numbered placeholders. Output must contain the same placeholders exactly once. The server inserts the values afterwards |
| Never sent | Rows, shipment or source references, carrier, lane, workspace or dataset names, amounts, file names |
| Validation | Strict structure; only known IDs; no digits or currency signs in returned text; forbidden-word check; every condition still present |
| Fallback | Any failure or timeout discards the whole answer and uses the fixed text. One attempt |
| Origin | The report states whether fixed rules or AI-assisted wording were used. The chosen result is sealed |
| Offline evaluation | Synthetic data only. No numeric or reference errors, no forbidden claims, and a blind review by a logistics professional that prefers it to the fixed text |
| Activation | Owner approval of provider, privacy, retention and budget under D-057, a switch to turn it off, and a new version |

### 3.5 Old interpretation versions

- Reports up to revision 4 keep their eight sections, wording and validation. `claims-1` and the related versions are not edited.
- New advanced reports still pin a completed interpretation, because the purchase guard compares it. Its general sentences are not shown as conclusions.
- This is a new narrative source next to the approved one, so it needs the P6 version review with human evaluation (D-056). See [E-04](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#4-freeze-exceptions).

## 4. A6 · Findings, opportunities and actions

Three separate lists in the data, each with its own order, **shown together by topic** ([section 4.5](#45-one-report-three-levels-of-detail)). A template never re-orders them. Text arrives ready to display and is escaped as text.

### 4.1 Business finding · `findings-1`

| Field | Meaning |
|---|---|
| `id`, `rules`, `family` | Identity, the rules that fired, the fixed family |
| `tier`, `order` | Importance and position, from M10 |
| `topic`, `destination` | Where the finding is explained, from [section 4.6](#46-topics-and-destinations) |
| `title`, `observation` | What happened, with figures |
| `meaning` | What it changes for a decision. May be null, never filled with a general sentence |
| `unknown` | What the evidence does not show |
| `period`, `entities` | Named months, carriers, lanes, or aliases of flagged shipments |
| `evidence_refs` | At least one. Every figure in the text resolves to one |
| `opportunity_refs`, `action_refs` | Links to the other lists |
| `members` | Grouped evidence, all still listed |

```json
{
  "id": "finding-1", "rules": ["S01", "S05", "S06", "S07", "S08"], "family": "cost_change",
  "tier": 1, "order": 1,
  "topic": "cost", "destination": "topic-cost",
  "title": "Average cost went up by $31.93 per shipment",
  "observation": "From January to June 2026, the average recorded charge went from $250.98 to $282.91 (+12.72%). The whole change is in the basic freight charge. Fuel stayed at $25.00 and extra fees at $10.00 per shipment.",
  "meaning": null,
  "unknown": "Why it changed. Your carriers may have changed their prices, or your shipments may have been different.",
  "period": {"start": "2026-01-01", "end": "2026-06-30"}, "entities": [],
  "evidence_refs": ["int-cost-first-latest", "int-component-base-2026-01", "int-component-base-2026-06", "analytics-month-1", "analytics-month-5"],
  "opportunity_refs": ["opportunity-group-1"], "action_refs": ["action-1"], "members": []
}
```

### 4.2 Opportunity · `opportunity-view-1`

| Field | Meaning |
|---|---|
| `id`, `title`, `register_refs` | A group and every register finding behind it |
| `topic`, `destination` | From [section 4.6](#46-topics-and-destinations), by rule |
| `kind` | `observed`, `conditional` or `modeled` |
| `classification`, `amount`, `amount_basis` | Copied unchanged from the register |
| `strength`, `approved_priority` | Copied unchanged, shown with their approved labels |
| `limits` | Beside the amount, never elsewhere |
| `service_effect` | Required for a modeled cost. Without it, the amount is not shown |
| `finding_refs`, `action_refs` | Links |

- **Place:** each group is shown in its topic. A modeled plan is a marked example at the end of the carrier topic, never a finding of its own.
- **Grouping:** by rule and subject. The four monthly increases form one group in date order, and their amounts stay separate. A modeled cost and its service effect form one group.
- **The register does not change.** The records at the end show every entry in the approved order, with approved names, amounts and priorities, and a link to its topic.
- **No totals** across opportunities. No register available: "No opportunity check was run for this report", not an empty list that looks like a good result.

```json
{
  "id": "opportunity-group-5", "topic": "carriers", "destination": "topic-carriers",
  "title": "Example: share 10 shipments between two carriers", "kind": "modeled",
  "register_refs": ["opportunity-finding-1", "opportunity-finding-8"],
  "classification": "conditional_reduction", "amount": "100.0000", "amount_basis": "scenario_total",
  "strength": "moderate", "approved_priority": "medium",
  "service_effect": {"before": "100.00%", "after": "90.00%"},
  "limits": ["Ten example shipments for January 2027 only.", "Switching costs are unknown, so a net benefit isn't established."],
  "finding_refs": ["finding-4"], "action_refs": []
}
```

### 4.3 Recommended action · `actions-1`

| Field | Meaning |
|---|---|
| `id`, `order`, `group` | `first`, `then`, `if_confirmed` |
| `task` | One practical check |
| `role` | A suggested function, not a person |
| `needs` | `own_records`, `outside_party` or `management_decision` |
| `depends_on` | Actions that must come first |
| `outcome` | What the customer will know afterwards. **Never a financial benefit** |
| `finding_ref`, `evidence_refs` | Required. An action without a finding is not allowed |

```json
{
  "id": "action-1", "order": 1, "group": "first",
  "task": "Take one invoice from January and one from June, with the same carrier and the same route. If the price is different, ask the carrier why.",
  "role": "Finance lead", "needs": "own_records", "depends_on": [],
  "outcome": "You know if this carrier changed its price on this route.",
  "finding_ref": "finding-1", "evidence_refs": ["int-component-base-2026-01", "int-component-base-2026-06"]
}
```

### 4.4 Selection rules

1. **Headline:** the first tier 1 finding. If there is none, the first tier 2 finding. If there is none, S19. A blocking data gap is always first.
2. **Principal findings:** up to **four** from tiers 1 and 2, in M10 order. The headline finding counts as one of them. Fewer if fewer qualify. If more qualify, the summary says how many more there are and links to the full analysis. **Every finding is explained in its topic**, whether or not the summary names it. Tier 3 facts appear only in the topics.
3. **First actions:** up to three.
   - First: the action that closes a blocking gap. Without a gap: the headline finding's action.
   - Then: one action per remaining finding. Own records come before outside parties, and outside parties before management decisions. Ties follow finding order.
   - An action waiting for another one goes to "then", not into the first three.
   - A second action from the same finding is used only if fewer than three findings have one.
4. **Data completion:** the approved register keeps its "low" label. The action list may still put it first, with this note: "Other checks depend on it."
5. **Reliability line:** S18, always visible near the headline.
6. **Omitted sections:** each has a reason from the [availability contract](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#2-section-availability-before-purchase).

**Difference from the design prototype, approved with P7E-D-08.** The prototype starts with the four invoices. These rules start with the cost rise, because it affects every shipment, while the four charges are 0.80% of gross charges [F]. This changes the expected answer to "What do I do first?" in the reading test.

### 4.5 One report, three levels of detail

**Owner decision P7E-D-14, approved as amended, 2026-12-27.** It replaces the earlier one-page draft. The owner had called the current report too detailed, scattered and hard to read, and asked for the details to be grouped by topic. The approval covers the whole paid report, on the web and as PDF. It adds no freeze exception.

**Goal:** a logistics manager can understand a problem, see the evidence, decide what to check and know the limits, **without leaving the topic**.

| Level | Content | Limits |
|---|---|---|
| **1 · Management summary** | The most important supported change, or the blocking gap, with dates and basis. Then the first task. Up to four principal findings and three actions. Limits that affect a decision. A link from each finding to its topic, and **one visible link to the full analysis** | One PDF page. At most 600 words; aim for 150 to 220. Fewer findings when fewer qualify |
| **2 · Detailed analysis** | One main section per business question. The answer first, then figures, comparison basis, business meaning, next step and caution together. Every supported analysis is here, also those the summary leaves out | No fixed page count and no cap on tables or sentences. No repeated prose, no separate task list. A short headline may appear again for orientation |
| **3 · Technical appendix** | The opportunity register in its approved order, methods, definitions, calculation basis, evidence codes, technical records | Last. Each entry links to its topic. Every display limit is explained, with the way to get the rest. Nothing needed for a decision is only here |

All three levels belong to one purchase. The free diagnostic stays separate on the server.

**Measured on Dataset B**

| | Words | Main parts |
|---|---:|---|
| Report today [X] | about 12,400 | 26 sections |
| Eight-page example reviewed by the owner | about 2,500 | 1 summary, 5 topic pages, 2 appendix pages |

The example shows the approved **organization**. Its wording, page count, figures and optional calculations are not requirements.

**Rules**

- **One main place per topic.** A second topic that needs the same evidence gets a short link, not a copy.
- **Tables sit beside their explanation.** Long tables repeat their headings on each page.
- **Limits stay visible.** A caution about money or service stands beside the figure, on every level where the figure appears.
- **Amounts follow the [numerical standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md),** for example $31.93 and $25.00. Whole dollars on the summary would need exception [E-10](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#4-freeze-exceptions), which is **pending**.
- **Web:** direct links, details that open in place, a view with everything open, and a link back.
- **PDF:** the first page stands alone. Topics follow in the same order as on the web, with page numbers, working links and the appendix last.
- **Both formats** carry the same facts, warnings and order.
- **Hidden is not protected.** Details are part of the paid report. They never go into the free diagnostic.
- **Guard against growth:** because level 2 has no length limit, test V32 checks that nothing is explained twice.

**Words**

| Not in levels 1 and 2 | Use |
|---|---|
| Lane | Route |
| Gross charge, inclusive charge | Recorded charge, cost |
| Paid, you pay | Recorded |
| Median, matched cohort | Typical charge, similar shipments |
| Base freight | Basic freight charge |
| Accessorial | Extra fees |
| Flagged, screened | Unusual, checked |
| Volume, mix | Number of shipments, different carriers or routes |
| Conditional reduction, scenario | Example with made-up prices, or with the prices you entered |
| Coverage | "We know the cost of 269 of your 359 shipments" |

"Price" is used only for an invoice, a quote or an agreed rate.

### 4.6 Topics and destinations

The server assigns every finding, opportunity group and action to one topic with this fixed table. The destination names are stable, so links keep working. Topics always appear in this order, whatever the order of the findings.

| Topic | Destination | Reader's question | Findings (rules) | Register rules |
|---|---|---|---|---|
| Cost | `topic-cost` | What changed on my freight bill? | Cost change (S01 to S08), extra fees (S16) | OPP-02, OPP-04, OPP-09 |
| Charges | `topic-charges` | Which charges should I check? | Flagged charges (S13), one entry per shipment | OPP-05 |
| Delivery | `topic-delivery` | Which deliveries need attention? | Late and open shipments (S14, S15) | OPP-07 |
| Carriers | `topic-carriers` | How do carriers compare? | Dependency (S11), matched charges and service (S09, S10), modeled example | OPP-01, OPP-03, OPP-06, OPP-08 |
| Routes, inside Carriers | `topic-routes` | Which routes deserve a closer look? | Route facts (S12). Its own link in the navigation. **Not a fifth finding in the summary** | – |
| Limits | `topic-limits` | What prevents a conclusion? | Blocking gap (S17), reliability (S18), nothing found (S19), everything not assessed | OPP-10 |
| Appendix | `appendix-register`, `appendix-evidence` | – | – | All, in register order |

- **An action** goes to the topic of its finding.
- **A gap that affects one topic** is explained in that topic: the missing input, the number of shipments, the consequence and the fix. Topic Limits then lists it with a link. A blocking gap also leads the summary.
- **A topic without evidence stays in the navigation** and says why nothing can be concluded.
- **An unknown rule** stops the report. It is never placed silently.

**What stays together.** Everything in a row is shown in that topic, where the evidence supports it:

| Topic | Keep together | Source |
|---|---|---|
| Cost | Totals per month, usable counts, credits, average per shipment, monthly changes, basic freight, fuel, extra fees. Where the change appears, kept apart from what caused it | M01 to M05, M08 |
| Cost | A check against January and June invoices for similar loads | Task only. Choosing a pair is [not approved](#47-parts-of-the-example-that-are-not-approved-yet) |
| Charges | Per shipment: reference, date, carrier, route, recorded charge, typical charge, signed difference, size of the comparison group, invoice check. High and low cases marked. Why the comparison alone proves no billing error | M09; reference under E-03 |
| Delivery | Measured, on time, late and open counts, with their denominators. Typical delay. How to filter the file and what to follow up first. A missing update is not called late or lost | M01, M06 |
| Delivery | One common deadline, such as "24 hours" | [Not approved](#47-parts-of-the-example-that-are-not-approved-yet). Late means later than the time planned for that shipment |
| Carriers | Charges for comparable shipments, shipment counts, on-time results, open shipments, limits of the comparison, the next quote check | M06, M07 |
| Carriers | Modeled example, only with valid inputs: cost and service side by side, assumptions, unknown switching costs | Register, approved plan |
| Routes | Charges, lowest and highest carrier, service, and a link to each unusual charge on the route | M07, M09 |
| Limits | Each missing input: number of shipments, consequence, fix | M08, availability |

**Where each current section goes.** All 26 headings of the Dataset B web report [X]:

| Current heading | New place |
|---|---|
| Executive KPI dashboard; Executive Assessment | Summary |
| Management Action Plan; Acting on this report | First tasks in the summary, the rest in their topics |
| Financial Intelligence; Freight measures; Monthly comparisons; Negative financial adjustments | Cost |
| Unusual charges; Indexed charge investigations | Charges, merged into one entry per shipment |
| Service Intelligence | Delivery |
| Carrier Intelligence; Carrier expenditure; Matched carrier comparisons; Prescriptive Intelligence; Optimization evidence | Carriers. Model records go to the appendix |
| Lane Intelligence; Lane expenditure | Routes, inside Carriers |
| Comparative evidence | Split between Cost, Carriers and Routes |
| Further analytical measures | The topic of each measure. Measures without a topic go to the appendix |
| Interpretation scope; Report basis | Limits, if they affect a decision. Otherwise the appendix |
| Opportunity register; Opportunity Intelligence; Opportunity evidence | Appendix, with a link to each topic. The general sentences of Opportunity Intelligence are replaced by the rules |
| Authorized interpretation evidence | Appendix |

### 4.7 Parts of the example that are not approved yet

The eight-page example shows some things that no approved method produces. P7E-D-14 does not approve them. They stay out until the owner decides.

| Shown in the example | What is missing | Until then |
|---|---|---|
| An invoice pair to start with: $193 on January 1 and $223 on June 1, same carrier and route | A rule for choosing the pair, and a source for single shipments that are not flagged | The task says which carrier, route and months to match, without choosing shipments |
| All 18 routes in one table, ordered by average charge | M07 shows ten routes, ordered by total charges | Ten routes, the total number, and how to get the rest |
| "Start there" for the route with the highest average | A level alone is no reason to act. S12 allows no ranking | Facts and a check of the service terms |
| Open January shipments per carrier (4, 3 and 3) | A count by month **and** carrier is not a stored measure | Count per month, and how to filter the file |
| "Every usable charge included $25" | A check that every shipment has the same fuel charge | The average per shipment |
| "The 24-hour promise" | A check that every shipment has the same planned time | "Later than planned" |
| Whole dollars in tables | E-10, pending | Standard format |

## 5. Results for three datasets

These are expected results of the proposal, worked out by hand. No product code produced them.

### 5.1 Principal findings

| | A · incomplete | B · rich | C · changing volume and mix |
|---|---|---|---|
| Headline | **We can't tell yet if your costs went up.** | **Average cost went up by $31.93 per shipment.** From January to June, $250.98 to $282.91 (+12.72%) | **Your average cost per shipment went up and down.** It was $125.00 in January and $140.00 in March (+$15.00, +12.00%) |
| 1 | Tier 1 · Data gap (S17) | Tier 1 · Cost change (S01, S05 to S08) | Tier 2 · Cost change (S03, S05 to S07), with different carriers and routes |
| 2 | Tier 1 · One carrier, Aster Ridge (S11) | Tier 2 · Four unusual charges, all above the usual range (S13) | – |
| 3 | – | Tier 2 · 146 late and 57 open shipments (S14, S15) | – |
| 4 | – | Tier 2 · Carrier charges and service (S09, S10), with the example plan if there is one | – |
| Not assessed | Cost trend, charge components, lanes, on-time delivery, matched prices, flagged charges, each with its reason | Cause of the rise in base freight; delivery against a target | Delivery, matched prices, flagged charges |
| In the details | Costs known per month | Extra fees, $10,790.00 (S16); six carriers, 180 shipments each; 18 routes | Extra fees on 14 of 15 shipments; three carriers; the only comparable group has a carrier with one shipment, so no price comparison |
| Reliability | 269 of 359 shipments have a usable charge | 1,079 of 1,080 charges are in the average (179 in January, 180 in June). One credit of $40.00 is shown separately | All 15 shipments have a recorded charge |

Dataset A has only two findings. That is the correct result for a thin file, and the list is not filled up.

### 5.2 First actions

| | A | B | C |
|---|---|---|---|
| 1 | Find the 90 missing costs: 30 in each month. Filter the file for rows with no cost | Find out why the cost went up: compare a January and a June invoice, same carrier and route | Compare January and March for the same carriers and routes |
| 2 | Check if you really use only one carrier | Check 4 unusual charges against the invoices, starting with $707.00 | – |
| 3 | Add more details to your next file | Find out what happened to 57 open shipments, starting with the 10 from January | – |
| Then | Compare monthly costs again | Ask two carriers for a written price for the same service; decide how many late deliveries are acceptable | – |

The third action for Dataset A closes the other data gaps. The rules allow it because there are fewer than three findings.

### 5.3 Opportunities

| | Today, purchased | Register generated without a model [X], shown in the proposed order |
|---|---|---|
| A | None | Two groups: missing evidence (approved priority "low"), then carrier dependency ("investigate") |
| B | None | Ten findings in four groups: monthly increases (4), unusual charges (4), delivery (1), accessorials (1) |
| B with a modeled plan | None | A marked example in the carrier topic: $100.00 lower modeled cost, with on-time delivery falling from 10 of 10 to 9 of 10 |

A hypothetical plan therefore no longer comes before an observed cost rise. In the reference report it is finding 1 of 12.

## 6. Hand-calculated values: Datasets A and B

Recalculated from the source files with plain decimal arithmetic, without application code. The script is in the A1 evidence folder.

**Dataset B, per month** · average cost is [S]; components are [P]

| Month | Shipments | Usable | Gross | Cost per shipment | Base | Fuel | Accessorial | Remainder |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| January | 180 | 179 | $44,925.00 | $250.98 | $215.98 | $25.00 | $10.00 | $0.00 |
| February | 180 | 180 | $45,979.00 | $255.44 | $220.44 | $25.00 | $10.00 | $0.00 |
| March | 180 | 180 | $47,552.00 | $264.18 | $229.18 | $25.00 | $10.00 | $0.00 |
| April | 180 | 180 | $48,386.00 | $268.81 | $233.81 | $25.00 | $10.00 | $0.00 |
| May | 180 | 180 | $50,149.00 | $278.61 | $243.61 | $25.00 | $10.00 | $0.00 |
| June | 180 | 180 | $50,924.00 | $282.91 | $247.91 | $25.00 | $10.00 | $0.00 |

| Dataset B check | Expected | Tag |
|---|---|---|
| Monthly percentages | 1.78%, 3.42%, 1.75%, 3.64%, 1.55% | [R] |
| January to June, exact | 50,924/180 − 44,925/179 = $31.93, 12.72% | [P] |
| February to June (strict alternative) | $27.47, 10.75% | [P] |
| Bridge, February to June pairs | Volume $0.00; rest $1,573.00, $834.00, $1,763.00, $775.00. January to February: none | [R] |
| Flagged shipments above the middle charge | $425.50, $416.00, $383.00, $44.00. Seven hits, four shipments | [S] and [R] |
| Largest flagged charge | $707.00 − $281.50 = $425.50 | [S] |
| Deliveries | 1,023 measured: 877 on time, 146 late. 57 open, not counted as late | [F] |
| Matched groups | 18. Aster Ridge lowest in 17, Fjord Vale highest in 15. Four groups contain a flagged charge | [R] |
| On-time rate, those two carriers | 85.12% and 86.13% | [R] |

**Dataset A, per month**

| Month | Shipments | Usable | Missing | Average of recorded charges [S] | Components |
|---|---:|---:|---:|---:|---|
| January | 120 | 90 | 30 | $248.54 | Not supplied |
| February | 120 | 90 | 30 | $255.87 | Not supplied |
| March | 119 | 89 | 30 | $264.44 | Not supplied |

The engine stores changes of 2.95% and 3.35% [R]. The gate blocks a conclusion, so M02 and M05 are `not_supported`.

## 7. Proposed Dataset C and edge cases

Dataset C covers what Dataset B is too regular to test: changing volume, changing mix, a new carrier and zero-value components. It is defined here as a table. No generator was written.

### 7.1 Input

All rows: USD, inclusive total, distinct components, truckload, dry, 1,000 lb, 100 miles, whole months January to March 2026. No delivery data. Lane 1 is North to South, lane 2 is East to West.

| Month | Lane | Carrier | Shipments | Total | Base | Fuel | Accessorial |
|---|---|---|---:|---:|---:|---:|---:|
| January | 1 | P | 3 | 100 | 80 | 15 | 5 |
| January | 2 | Q | 1 | 200 | 160 | 30 | 10 |
| February | 1 | P | 3 | 100 | 80 | 15 | 5 |
| February | 2 | Q | 3 | 200 | 160 | 30 | 10 |
| March | 1 | P | 2 | 90 | 70 | 15 | 5 |
| March | 2 | Q | 2 | 210 | 160 | 40 | 10 |
| March | 1 | R | 1 | 100 | 100 | 0 | 0 |

Amounts are per shipment.

### 7.2 Expected values

| | January | February | March |
|---|---:|---:|---:|
| Shipments | 4 | 6 | 5 |
| Gross charges | 500 | 900 | 700 |
| Cost per shipment | 125.00 | 150.00 | 140.00 |
| Base, fuel, accessorial per shipment | 100.00, 18.75, 6.25 | 120.00, 22.50, 7.50 | 112.00, 22.00, 6.00 |
| Change in cost per shipment | – | +25.00 (20.00%) | −10.00 (−6.67%) |
| Bridge: volume, rest | – | +250, +150 | −150, −50 |
| Carrier share shift, largest | – | 25.00 points | 20.00 points |

January to March: +15.00, 12.00%. Components: base +12.00, fuel +3.25, accessorial −0.25, total +15.00. The unchanged engine, run read-only on these rows, returned the same monthly changes, bridge and carrier shares [R]. M02 and M05 values are hand calculations [P].

### 7.3 What Dataset C must prove

**In February, cost per shipment rises by 20.00%, and yet no carrier changed any price.** Two more shipments went on the dearer lane: three instead of one. The cheaper lane stayed at three. A report that said "prices rose" would be wrong. The correct output states the change, states that the number and the shares of shipments also changed, and stops there.

**Two different percentages must stay apart.** 20.00% is the change from January to February, at unchanged prices. 12.00% is the change from the first to the latest month. The report always names the months beside each one.

### 7.4 Failure and edge cases

| Case | Input | Expected |
|---|---|---|
| One missing charge | One February lane 2 charge is blank | Usable 5 of 6. The recorded average becomes 140.00, and the change reads 12.00% instead of 20.00%. Month fails the gate, no trend, no bridge |
| Credit | Add a January row with total −40 | One credit, 0 missing. January still passes. Average stays 125.00. The bridge is absent |
| Known zero | March, carrier R: fuel 0 and accessorial 0 | Counted as zero. March stays `available` |
| Component missing | One March fuel value is blank, total present | M05 `not_supported` for March. The total average is unaffected |
| Remainder | One March lane 2 row: 160 + 40 + 5, total 210 | Remainder 5 on that row. `partial`, shown as "Not itemized", no conclusion |
| Overlap | Same row: 160 + 40 + 20, total 210 | Remainder −10. `unreconciled`, no component amounts |
| Offsetting errors | One row +5 and one row −5 | `unreconciled`. Row-level checking prevents a false match |
| Zero start | First average is 0, later 10 | Absolute change shown, percent unavailable ("Zero baseline") |
| Calendar gap | No February shipments | No comparison, no M02 |
| Partial month | Declared period starts on January 10 | January fails the gate. The endpoint moves to February and January is named |
| Two months | January and February only | M02 `not_applicable` |
| Rounding order | 1,000.10 / 3 against 1,000.00 / 3 | $0.03. Rounding first would give $0.04 |
| Two methods, one shipment | 100 to 107 in steps of 1, and 300 | Middle charge 104. IQR limit 112.00, MAD limit 114.38. One flagged shipment, difference 196, two methods. Never 392 |
| Low and high flags | 10, 101 to 107, and 300 | Two shipments: 196 above, then 94 below. Ordered by size, listed separately, never 102 |
| Too few comparable shipments | Seven in a group | Not screened. Not "no unusual charges" |
| Equal charges | Nine identical charges | Not screened, zero spread |
| Tie | Two carriers with equal averages in a group | Counted as a tie, no name |
| Many groups | 101 carriers | Ten shown, 101 counted, lowest and highest over all 101 |
| Extreme outside the ten | The carrier with the highest average is 11th by gross charges | Named as the highest, with the note that it is not in the table |
| Many matched groups | 101 comparable groups with two carriers each | All 101 counted. Averages and counts per carrier from the full calculation |
| Share reversal | A carrier goes from 50% to 70% and back to 50% | M04 shift 20 points, M02 shift 0. S06 says that shares changed |
| Tied shifts | Dataset C, January to February: P −25.00 and Q +25.00 points | Both reported. No single driver |
| Unlabeled shipments | 2 of 10 shipments have no carrier | Shares use 10. "Not identified" has 20% |
| Dimension unavailable | 101 carriers and 5 lanes in one month | Carrier shares `not_supported`, lane shares available |
| Basis not confirmed | 10 recorded charges, basis unknown | 10 `charge_recorded`, 0 usable, separate warning. The categories still add up |
| Gate reasons | A partial month and a missing charge in another month | Both reasons listed. S01 to S04 silent |
| Mixed visibility | Changes of +$2.00 and +$0.004 | S03, not S01 |
| New carrier | One shipment | In the table with its count. Never named in a sentence |
| Long or hostile label | 160 characters with markup | Escaped as text, not cut without notice |

## 8. Methods evaluated and deferred

| Method | Dependency | Why later |
|---|---|---|
| Carrier and lane contributions | M02, M04 and monthly groups over all rows | **Evaluated first at Gate 1** among the optional additions. Shows whether a rise is general. Audit prototype: all 6 carriers and 17 of 18 lanes rose [P] |
| Price and mix split | Contributions at carrier-by-lane level | Needs an approved formula for new and lost groups. Would correctly explain Dataset C |
| Cost and service matrix | Matched groups with delivery pairs | Nine or ten deliveries per carrier and group in Dataset B are too few for a judgment |
| Total of flagged amounts | M09 and a no-sum exception | Easily read as money to recover |
| Exposure scenario, forecast, annualized figures | Customer plan | Outside the approved product |
