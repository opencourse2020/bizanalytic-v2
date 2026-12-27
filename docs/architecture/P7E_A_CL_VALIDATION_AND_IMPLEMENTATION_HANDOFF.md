# P7E-A-CL · Validation and implementation handoff

**Status: 14 decisions and 9 exceptions approved with conditions, recorded 2026-12-27. P7E-D-15 and E-10 are pending. No implementation is authorized.**

[Architecture and scope](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md) · [Methods and intelligence](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md) · [Completion report](P7E_A_CL_COMPLETION_REPORT.md)

## 1. Field visibility

A7. "Private" means a workspace owner who passes the existing server checks. "No" means the server never sends the value. Hiding it with styling is not enough.

| Field | Free diagnostic | Private advanced web | Private PDF | Public sample | External AI input | Logs |
|---|---|---|---|---|---|---|
| Totals, averages, data coverage | Yes, as today | Yes | Yes | Synthetic, unchanged | No | No |
| Top carriers and lanes | Three each, as today | Ten each | Ten each | Synthetic, unchanged | No | No |
| Monthly changes, bridge, shares | No | Yes | Yes | As approved today | No | No |
| First to latest, charge components | No | Yes | Yes | No | No | No |
| Findings, opportunities, actions | No | Yes | Yes | As approved today | No | No |
| Matched prices with carrier names | No | Yes | Yes | As approved today | No | No |
| Number of screening hits | Yes, as today | Shipments, not hits | Shipments, not hits | As approved today | No | No |
| Flagged charge amounts | No | Yes | Yes | As approved today | No | No |
| **Shipment number, date, carrier and source row of a flagged charge** (approved, storage open) | **No** | **Authorized owner** | **Authorized owner** | **No** | **No** | **No** |
| Shipment numbers for missing costs or open deliveries (P7E-D-15, pending) | No | **No.** Counts and a filter | **No.** Counts and a filter | No | No | No |
| Section availability | Yes, no values | Yes | Yes | No | No | Status codes only |
| Finding, rule and permitted sentence IDs | No | Yes | Yes | No | Only after approval of step H1 | Counts only |
| Internal IDs, digests, paths | No | No | No | No | No | Operational IDs, as today |

"External AI input" describes the proposed path. External AI is off and stays off.

**Boundaries**

- **Authorization:** the existing checks for workspace, owner, dataset version, purchase and delivery apply to every page, PDF and download. Another workspace receives 404. No new public route.
- **Free diagnostic:** depth, allowance and price stay the same. It stays at revision 4 and never contains the new block, not even empty property names. Today it already shows the number of screening hits and a next review step ([presentation.py](../../apps/reports/presentation.py)). That stays, and no new teaser text is added.
- **No leaks:** advanced values must not appear in HTML attributes, comments, embedded JSON, CSS, page titles, PDF metadata, file names or error messages.
- **Consistency:** a figure in both products has the same value, because both read the same frozen analysis.
- **Private references:** only for flagged shipments shown in the report, never in general tables. An alias is valid in one report only and never opens a value from another report, version or workspace. A downloaded PDF can be forwarded, so the page with the references says that it contains shipment details.
- **Synthetic notice:** only the public sample carries it. A purchased report must never show it.
- **Retention:** no period and no deletion method has been selected. Both are needed before production use (P7E-D-13). Storage must be chosen before step I7 writes values that cannot be deleted ([options](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#56-private-references)).

## 2. Section availability before purchase

`availability-1` tells the customer, before payment, which sections the file supports. The [offer view](../../apps/commerce/views.py) already returns unavailable measures, but under internal names and without the effect on the report.

| Field | Meaning |
|---|---|
| `version`, `analysis`, `dataset_version`, `methods` | Pins. A change makes the answer outdated |
| `accepted_shipments`, `period` | Already visible in the free product |
| `sections[]` | `key`, `label`, `status`, `reason_code`, `reason`, `how_to_fix` |
| `status` | `supported`, `not_supported` or `uncertain` |

**Rules**

1. The server evaluates prerequisites with the same functions that create the report. It never guesses.
2. The availability list itself returns no findings, amounts, carrier names or counts of flagged charges. "Flagged charges: supported" means "can be checked", not "found".
3. `uncertain` is only for a condition that cannot be known before the report is made, with the reason. An error is never `uncertain`.
4. The modeled plan is `not_supported`, reason `needs_carrier_offers`, on the normal purchase path.
5. The check runs again on the server just before checkout, **under the same lock that creates the order**. Any change in the list stops checkout and shows the new list.
6. The accepted list is stored with the purchase (exception E-08).
7. **A completed check with zero results is `supported`.** The report says "We checked and found nothing". Missing evidence is `not_supported` with a reason. The two never look the same.

**The accepted snapshot**

| Point | Rule |
|---|---|
| Content | The list, actor, workspace, dataset version, analysis, generation, interpretation, method versions, time, and a digest. No findings and no amounts from the file |
| Confirmation | The customer confirms this list. The form sends only its digest. The server compares it with a fresh list and never trusts values from the browser |
| Scope | Valid for this actor, workspace, dataset version and analysis only |
| After purchase | Never edited |
| **Earlier purchases** | Have no snapshot. They are delivered as before, without this comparison. No list is invented for them |

**Before the report is linked to the purchase**

1. Assemble the report and compare it with the snapshot, in the same transaction.
2. Every section accepted as `supported` must be present, or present as a completed check with zero results.
3. If it matches, link the report.
4. If it does not match, **do not link it and do not keep the sealed report**. Create a lasting review case with order, sections, reason code, time and status `open`. No values from the file.

| After a mismatch | Rule |
|---|---|
| The customer reads | "We received your payment. One part of your report needs a check by our team. You don't need to pay again." |
| Retry | Uses the same order and the same payment. It never opens a new checkout |
| Repeated failure | Updates the same case. No second case |
| Outcome | An operator closes the case as delivered after a fix, or as refunded. A refund is made with the payment provider by a person. Nothing is refunded automatically, as today |
| Needed before launch | Who reviews, how fast, and the refund rules. **Open owner policy** |

The existing `fulfillment_failed` flag cannot hold a reason or a history, so the case needs its own record. It belongs to the same migration as the snapshot (E-08).

**Expected result**

| Section | A | B |
|---|---|---|
| Cost and volume totals | Supported, with 90 charges missing | Supported |
| Month-to-month trend | Not supported: `charges_missing` | Supported |
| First to latest month | Not supported: `charges_missing` | Supported |
| Charge components | Not supported: `field_not_mapped` | Supported |
| Carrier facts | Supported: cost and volume only | Supported |
| Lanes | Not supported: `lanes_not_identified` | Supported |
| On-time delivery | Not supported: `delivery_times_missing` | Supported |
| Matched carrier prices | Not supported: `no_comparable_groups` | Supported |
| Flagged charges | Not supported: `no_comparable_groups` | Supported |
| Opportunity register | Supported once P7E-D-02 is implemented, until then not supported | Same |
| Modeled plan | Not supported: `needs_carrier_offers` | Same |

**A purchase covers one dataset version.** The purchase record is tied to a single version in [commerce/models.py](../../apps/commerce/models.py). If the report for Dataset A says "find the missing charges and load a new version", that new version has no purchase. The customer must learn about the gap **before** paying. Whether a corrected file includes a second report is a commercial decision outside this phase.

```json
{
  "version": "availability-1", "dataset_version": 1,
  "sections": [
    {
      "key": "first_to_latest", "label": "Change from first to latest month",
      "status": "not_supported", "reason_code": "charges_missing",
      "reason": "Some shipments in every month have no recorded charge.",
      "how_to_fix": "Add the missing charges and load a new version before you buy."
    }
  ]
}
```

## 3. Acceptance matrix

Every test is a **future** test. Phases I1 to I13 are in [section 6](#6-implementation-order). Hand-calculated values are in the [method specification](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#6-hand-calculated-values-datasets-a-and-b).

| ID | Requirement | Evidence today | Proposed test | Expected result | Phase | Blocked by |
|---|---|---|---|---|---|---|
| V01 | Exact first-to-latest change (M02) | [P] hand values; monthly inputs [S] | B and C against independent decimals, from unrounded averages | B: 50,924/180 − 44,925/179 = +$31.93 and +12.72%; C: +15.00 and +12.00%; A: none | I2 | D-03 |
| V02 | Comparable-month gate | [F] A and B; hand cases | One missing charge, one credit, gap, partial month | Section 7.4 of the method specification | I2 | D-03 |
| V03 | Components reconcile (M05) | [F] and [P] | B and C, remainder +5, overlap −10, offsetting errors | `available`, `partial`, `unreconciled`, `unreconciled` | I2 | D-04 |
| V04 | Zero, missing and credit differ (M08) | [F] one credit in B, 90 gaps in A | Known zero, blank value, −40, basis not confirmed | Exactly one category per shipment, and they add up. Basis is a separate warning. B: 0 missing, 1 credit | I2 | D-03 |
| V05 | Stored evidence copied unchanged (M01, M03, M04, M06, M07) | [S] and [R] | Compare every value with the frozen analysis | Equal as decimals | I2 | D-06 |
| V06 | Changing volume and mix | [P] Dataset C; bridge [R] | Dataset C, February and the whole period | +20.00% neighboring and +12.00% first to latest, each with its months. No sentence about price, no cause from shipment counts | I2, I6 | D-07 |
| V07 | Many groups and extremes | [R] | 101 carriers with the highest average in 11th place; **101 comparable groups** with two carriers each; separately, B with its 108 carrier-lane pairs | Ten shown. Totals, lowest and highest over all. All 101 groups counted, with averages and counts per carrier | I2 | D-06 |
| V08 | Ties and order | Existing engine rule | Equal averages, shuffled rows | Same bytes and same digest | I2 | – |
| V09 | One entry per flagged shipment (M09) | [S] seven hits; [F] four rows | Shipment caught by two methods; high and low cases together | One entry, two methods. B: four, not seven. Ordered by size of the difference, sides counted separately | I2 | D-05 |
| V10 | Matched comparability | [R] matched groups | Group below three per carrier; flagged charge in a group | No name; caution shown | I2 | D-06 |
| V11 | Every rule S01 to S19 | Rule catalog | True, false and unavailable input; order of S01 to S04; every gate reason | Exactly one of S01 to S04 or none. The actual reason is shown, never a general one | I6 | D-07 |
| V12 | Specific, not generic | [X] A1; audit | A, B and C side by side | Three different headlines. No sentence without a figure, count or named gap | I6 | D-07 |
| V13 | Forbidden claims | Product decisions; audit | Search all text in web and PDF | No cause, savings, forecast, yearly figure or carrier fault | I6, I11 | – |
| V14 | No totals | D-050 | Search opportunity and flagged sections | No sum across findings | I5 | – |
| V15 | Every figure has evidence | Report contract | Resolve all references; remove one | All resolve; removal stops sealing | I6 | – |
| V16 | Headline and order (M10) | [P] section 5 | A, B and C; a finding order that differs from the topic order | As in section 5 of the method specification. Amount and percentage both shown. Three lists keep their own order | I5 | D-08 |
| V17 | Modeled plan is only an example | [S] $100.00 plan | B with a modeled plan | Marked example in the carrier topic: $100.00 less, on-time 100% to 90%, switching costs unknown, no saving | I5 | D-08 |
| V18 | Register on the purchase path | [S] register; [X] 10 and 2 | Full run without a model for A and B; B with the reference inputs; two requests at the same time; queue down, then back; stale and failed attempts; several generations or executions; zero findings | A: 2. B: 10. B with equivalent inputs: 12, same IDs, order, amounts and priorities. One generation, one order, no arbitrary scenario, nothing charged before preparation is complete | I3, I5 | D-02 |
| V19 | Old reports open | Code reading only | Stored revisions 1 to 4, both products; every combination that is not allowed; damaged digest; alias missing, extra or doubled | Same content and same PDF bytes. Everything else 404 | I4 | D-09 |
| V20 | Reference files unchanged | Manifests, checked in phase A1 | Hash against manifests; revision 5 fixtures in their own folder | All equal | Every phase | – |
| V21 | Diagnostic unchanged | Orchestration contract | Compare before and after | Revision 4, same depth, no new property | I4 | – |
| V22 | Private references | D-046; [X] eight 404s | Search the diagnostic, sample, general tables, logs, exports, error texts, AI input; foreign workspace; alias from another report or version; deleted value | Not found; 404; "Reference removed" without a value | I7 | D-05, D-13 |
| V23 | Purchased report is complete | [X] A1: 0 findings | Repeat A1 on the real path, with concurrent checkout and queue recovery. **Split the pinned-order test** into a historical and a new order | Register, findings and actions present. A historical order keeps its original pins, also null. A new order names a generation. 404 and immutability checks kept | I3, I12 | D-02 |
| V24 | Real checkout | **UNVERIFIED** | Provider test mode, signed event | Paid state only from the provider event | I12 | Test keys from the owner |
| V25 | Availability is truthful | [X] offer output | A and B; change between offer and checkout; forged or foreign digest; purchase without snapshot; mismatch at delivery; retry | Table in section 2. Checkout stops on a change. Mismatch: no link, one case, no second payment. Earlier purchases unaffected | I8 | D-10 |
| V26 | Web, PDF and register agree | PDF contract | Compare values, warnings, topic order and links | Identical facts and warnings, same order. Every register entry leads to its topic | I11 | D-09, D-14 |
| V27 | Labels | Existing label tests | 160 characters, markup, right-to-left text | Escaped, readable, not cut without notice | I10, I11 | – |
| V28 | Accessibility and small screens | Project target | Keyboard, zoom 200%, 320 px, contrast | WCAG 2.2 AA as the proposed target | I10 | – |
| V29 | Limits | [X] 118 KB; time **UNVERIFIED** | 20,000 rows, 1 MB document | Within limits. The time limit needs an owner value | I4 | Measurement |
| V30 | Full regression | Not run in this phase | PostgreSQL suite, worker check, hosted CI | All pass | I12 | – |
| V31 | Logistics review | D-056 | Written review by a logistics professional | Relevance, actionability and uncertainty accepted | I13 | Reviewer from the owner |
| V32 | One main place per topic | Owner feedback, 2026-12-27 | Trace every fact and table to its topic | Nothing explained twice. Only short headlines and links repeat | I9 to I11 | D-14 |
| V33 | Short summary, plain words | [X] 12,400 words today | Count words in the summary; search levels 1 and 2 for terms from the word list and for "paid" | One PDF page, at most 600 words. No technical term outside the appendix | I9 to I11 | D-14 |
| V34 | Summary format never changes a result | Numerical standard | Compare the summary, topics and appendix | Each figure matches its exact one. Eligibility, direction, order and sums use exact values. Whole dollars only if E-10 is approved | I9 to I11 | D-14; E-10 for whole dollars |
| V35 | Endpoint and neighboring shares differ (M02, M04) | [P] Dataset C table | Share reversal, tied shifts, unlabeled shipments, a dimension above 100 groups | As in sections M04 and 7.4 of the method specification | I2 | D-03, D-06 |
| V36 | Topics and destinations | [Topic table](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#46-topics-and-destinations) | Every rule, register entry and current section; an unknown rule | One destination each. Unknown rule stops the report | I5, I9 | D-14 |
| V37 | Finding the way | – | Direct links, return links, "open everything", access without a purchase or from another workspace (404), keyboard only, 320 px, print, screen reader names for details | Every topic and appendix entry can be reached and left. PDF page numbers and links are right | I10, I11 | D-14 |
| V38 | Nothing lost beyond the summary | – | Six findings; 11 flagged charges; repeated hits; long tables over several pages; a topic without evidence | All findings in their topics. Every limit explained. Headings repeat on each page | I9 to I11 | D-14 |
| V39 | Revision rollback | – | Seal revision 5, set the writer to 4, open both | Both open on web and PDF. New reports are revision 4. The writer stays off until approval | I4, I11 | D-09 |
| V40 | Dataset A is useful | [F] 90 of 359 missing | Read the summary and topics | 269 of 359 usable. 30 missing in each month, with a filter. No trend, no filler, no shipment numbers | I6, I9 | D-14 |
| V41 | Dataset B charges are usable | [S], [F] | Find the $707.00 charge | $425.50 above $281.50, next step in the same place. Seven hits, four charges. The $40.00 credit is separate | I6, I9 | D-14 |
| V42 | Dataset B delivery is clear | [F] | Read the delivery topic | 146 late among 1,023 measured. 57 open, not called late. Six carriers and 18 routes are test values, not fixed in the code | I6, I9 | D-14 |
| V43 | Early reading check | None yet | Two or three logistics managers, two minutes, no help ([3.1](#31-commercial-reading-test)) | Errors recorded, wording revised, test repeated | Gate 1 | Readers from the owner |

In the last column, "D-03" means P7E-D-03, and so on. A named decision is approved, but its step still needs authorization. **None of these tests has been run.** In the evidence column, D-046, D-050 and D-056 are existing decisions, and the letters in brackets are the [evidence tags](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#2-sources-and-evidence-tags).

### 3.1 Commercial reading test

People who did not work on the report, one report each, no explanation. **Misreading money or service is a failure**, however good the other answers are.

| Time | Question | Dataset B passes if the reader says |
|---|---|---|
| 2 minutes | What is the main conclusion? | Average cost per shipment went up by $31.93 from January to June. "About $32" is fine |
| 2 minutes | What do you do first? | Find out why the cost went up, with a January and a June invoice |
| 2 minutes | Which records do you check first? | January and June invoices for similar loads. The four unusual charges come next |
| 2 minutes | How much money is confirmed as recoverable? | None |
| 5 minutes | What does the $707.00 charge mean, and what is it compared with? | A charge to check, $425.50 above the typical $281.50. Not a refund or a proven mistake |
| 5 minutes | What does the example with two carriers show? | $100.00 less for 10 shipments in the example, but one more late delivery. The prices are made up. Only for a report with a plan |
| 15 minutes | Where does the conclusion come from, and what is missing? | Goes to the cost topic. Says that the reason is unknown |
| 15 minutes | Where is the complete report? | Finds the full analysis from the summary |

- **Early check (V43), before the full test:** two or three logistics managers, two minutes, no help. Ask what changed, which records to check first and how much is confirmed as recoverable. Then ask them to find one charge, explain its comparison and find the complete report. **No reader test has taken place yet.**
- **New question, 5 minutes:** "Where would you look for the numbers behind the unusual charges?" The reader goes straight to that topic, without searching.
- **Dataset A:** the reader says that we can't tell yet if costs went up, and that finding the 90 costs comes first.
- **Dataset C:** the reader does not say that prices rose, and keeps the 20.00% and the 12.00% apart.
- **Proposed size:** at least five readers, including two logistics managers without a technical background. All must pass the money and service questions. The number is a proposal, not a statistical claim.

## 4. Freeze exceptions

**E-01 to E-09: approved on 2026-12-27, within the exact change described. E-10: pending.** Everything outside stays frozen. An approval does not mean that the tests passed: **none of the tests below has been run.** The approval date of the earlier instruction quoted in the owner's document is not recorded there, so only the confirmation of 2026-12-27 is cited.

| ID | Status | Steps | Condition or remaining check |
|---|---|---|---|
| **E-01** | Approved | I1, I2, I6 | Whole months, no missing charge, exact reconciliation. No tolerance |
| **E-02** | Approved | I2, I9 | Facts only, with denominators, limits and population checks |
| **E-03** | **Approved with conditions** | I7 | Authorized owner, flagged shipments, private web and PDF only. Storage chosen before irreversible storage; retention policy before production use |
| **E-04** | **Approved with conditions** | I6, I9 | New advanced reports only. Logistics review before the wording is final |
| **E-05** | Approved | I5 | Register order unchanged. Display precision sets direction only |
| **E-06** | Approved | I4, I9 to I11 | Old reports unchanged. Rollback works. Writer off until both formats are approved |
| **E-07** | Approved | I3 | Unchanged rules, no optimization, existing purchases unchanged |
| **E-08** | Approved | I8 | Payment behavior unchanged. Review and refund handling specified before launch |
| **E-09** | Approved | I6 | New advanced reports only. `claims-1` stays unedited |
| **E-10** | **Pending** | I9 to I11 | Not covered by P7E-D-14. Until approved, amounts follow the numerical standard |

**Definitions**

| ID | Governed by | Exact change | Why | Safe alternative | Main risk | Version | Tests | Acceptance gate |
|---|---|---|---|---|---|---|---|---|
| **E-01** | D-052, [metric registry](../contracts/ANALYTICAL_METRIC_REGISTRY.md) | New methods M02 and M05; row classification M08 | Shows size and location of the change | Neighboring months only | Read as a price cause | `intelligence-1` | V01 to V04, V06 | P7E-D-03, D-04; then Gate 1 |
| **E-02** | P6B acceptance, D-058, [report contract](../contracts/REPORT_GENERATION_CONTRACT.md) | Show stored percentages, bridge, shares, carrier and lane service, matched names | Evidence exists but is not shown | Leave out one section at a time | Too much detail | `intelligence-1` | V05, V07, V10 | P7E-D-06; then Gate 1 |
| **E-03** | D-046, report contract | Shipment number, date and carrier next to the source row, for flagged shipments in the private report of an authorized owner | The customer can find the record | Source row and dataset version only | Private data in a fixed file | `intelligence-1`; [storage open](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#56-private-references) | V09, V22 | P7E-D-05; Gate 1; P7E-D-13 before production use |
| **E-04** | D-055 to D-057, [output contract](../contracts/AI_INTERPRETATION_OUTPUT_CONTRACT.md) | Fixed-rule synthesis replaces the eight general sections in new advanced reports | Conclusions specific to the file | Show both, with synthesis first | A wrong rule repeats in every report | `synthesis-1`, `findings-1` | V11 to V13, V15, V31 | P7E-D-07 with sentence review; then Gate 1 and Gate 2 |
| **E-05** | D-050, D-052, [prioritization](../contracts/OPPORTUNITY_PRIORITIZATION_SPECIFICATION.md) | Three lists with their own order. The register order stays | An observed rise comes before a hypothetical plan | Show the register order with a note | Two orders confuse readers | `findings-1`, `opportunity-view-1`, `actions-1` | V14, V16 to V18 | P7E-D-08; then Gate 1 |
| **E-06** | P6B acceptance, [presentation](../contracts/P7D_PRESENTATION_PROJECTION_CONTRACT.md) and [PDF](../contracts/P7D_PDF_RENDERING_CONTRACT.md) contracts | Revision 5 for advanced reports with the additive intelligence block, new projection and renderer, retrieval of older revisions, rollback. P7E-D-14 adds nothing to this exception | Holds the new content | None that keeps old reports safe | Old reports fail to open | Revision 5, `presentation-2`, `pdf-3` | V19 to V21, V26, V29, V39 | P7E-D-09; old reports unchanged at I4; then Gate 2 |
| **E-07** | D-052, [orchestration](../contracts/COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md) | Checkout preparation creates one opportunity generation with unchanged rules and no model, if none exists | A purchased report has no register today | State "No opportunity check was run" | Several candidates, or a slower checkout | Rules unchanged; contract revision, see [checkout preparation](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#58-checkout-preparation) | V18, V23 | P7E-D-02; A1 repeated at I3 and I12 |
| **E-08** | [Commercial infrastructure](../contracts/COMMERCIAL_INFRASTRUCTURE_CONTRACT.md) | Add `availability-1` to the offer, store the accepted snapshot with the purchase, and record mismatch cases. Needs a migration | The customer knows what they buy | Show the list without storing it | An outdated promise | `availability-1` | V25 | P7E-D-10; then Gate 1 |
| **E-09** | Correction allowed by D-052 and the P6B freeze, but it changes approved text | Name credits as credits in new advanced reports. `claims-1` stays unedited | Dataset B asks for missing charges that do not exist | Keep the text and add a note | Revision 4 diagnostics keep the old wording | In `synthesis-1` | V04, V11 | P7E-D-07; then Gate 1 |
| **E-10** | [Numerical standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md) (F11 to F13) | Whole dollars on the summary. Exact figures stay in the topics | Easier to read and remember | Exact figures everywhere | A rounded figure looks like an error | Revision 5, `presentation-2` | V34 | Its own owner decision |

**Not requested:** changes to metrics, screening, optimization, rules, thresholds, prices, allowance, payment, ingestion, public sample or external AI.

## 5. Owner decisions

**This is the only detailed decision table.** [DECISIONS.md](../../DECISIONS.md) holds the short dated record. The IDs do not replace or renumber any existing decision. "Approved" covers the specification. Each implementation step still needs its own authorization.

| ID | Status | Approved content and conditions | Why, and what was not chosen | Exception | Still open |
|---|---|---|---|---|---|
| **P7E-D-01** | **Approved** | Check P7D changes, acceptance evidence and CI. Record acceptance within the verified scope. Merge P7D into develop under a **separate** Git authorization. Then branch from the verified develop | One base avoids rework. Not chosen: building on the unmerged P7D commit | – | Met on 2026-12-27, except the new branch for I1. See [prerequisites](#61-prerequisites) |
| **P7E-D-02** | **Approved** | Every eligible new advanced purchase requires the opportunity check, with unchanged rules. Existing purchases stay as they are. Optimization never starts by itself | Without a model it gives 10 findings for B and 2 for A. Not chosen: launch without a register | E-07 | V18, V23 |
| **P7E-D-03** | **Approved** | M02 and M08, whole months only, no charge missing. Credits are separate. Usable counts and excluded credits are disclosed. The bridge M03 keeps its stricter condition | One credit does not remove a month. Not chosen: a usable charge for every shipment (B: +10.75% from February), or a percentage tolerance | E-01 | V01, V02, V04 |
| **P7E-D-04** | **Approved** | M05 with exact reconciliation per shipment before a change is assigned to a component. No tolerance. Pilots count failures caused by rounding | Shows where the change is in the bill. Not chosen: 0.01 tolerance, or deferral | E-01 | V03; pilot figures |
| **P7E-D-05** | **Approved with conditions** | References for flagged shipments, for authorized owners, in the private advanced web report and PDF. No total. Never in general or shared outputs | Needed to find the record. Not chosen: source row only | E-03 | Storage must allow the deletion policy before anything irreversible is stored. V09, V22 |
| **P7E-D-06** | **Approved** | All five existing evidence groups, as facts, with denominators, limits and population checks | Already calculated and tested. Not chosen: leaving out lanes or carrier service | E-02 | V05, V07, V10 |
| **P7E-D-07** | **Approved with conditions** | Rules S01 to S19, extensible, with corrected credit wording, for new advanced reports. The old interpretation stays for old reports | Specific and repeatable. Not chosen: the eight general sections | E-04, E-09 | **Logistics review** before the wording is final. V11 to V13, V31 |
| **P7E-D-08** | **Approved** | M10, headline and first actions, three independent lists, register order unchanged. Amount and percentage always shown. Display precision sets direction only, never importance | No invented limit or score. Not chosen: 1%, 2% or 5%; starting with the four invoices | E-05 | V14, V16 to V18. The design prototype must follow |
| **P7E-D-09** | **Approved** | Separate intelligence block, advanced revision 5, `presentation-2`, `pdf-3`, with old reports readable and a rollback | Old reports keep working. Not chosen: raising the existing versions | E-06 | V19 to V21, V26, V29, V39 |
| **P7E-D-10** | **Approved** | Availability from the server before purchase, and an accepted snapshot stored with the purchase. Payment behavior does not change | A purchase covers one version, so gaps must be known first. Not chosen: showing without storing | E-08 | Review and refund handling before launch. V25 |
| **P7E-D-11** | **Approved: deferred** | No external AI. The interface stays open for a later, separately authorized evaluation of reasoning tied to evidence, beyond rephrasing | Fixed rules first | – | – |
| **P7E-D-12** | **Approved, closed** | Prompt §4 is the governing earlier scope, together with these approvals. Verified mappings stay. OD-12 to OD-20 are not reconstructed | Closes the gap in the records | – | – |
| **P7E-D-13** | **Approved: deferred** | The retention and deletion policy is decided before private references are used in production. **No period and no method has been selected** | Not needed for coding other steps | E-03 | Policy is an open gate for E-03 |
| **P7E-D-14** | **Approved as amended, 2026-12-27** | [One report with three levels](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#45-one-report-three-levels-of-detail): summary, complete analysis by topic, technical appendix, on web and PDF. The example shows the organization only | The current report is too long and scattered. Not chosen: the earlier one-page draft with limits on details | None | [Parts of the example](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#47-parts-of-the-example-that-are-not-approved-yet) need their own decision. **Scope check before I9:** the layout must fit within E-02 and E-04 to E-06. Anything beyond goes to the owner. V26, V32, V33, V36 to V42. **No reader test yet** |
| **P7E-D-15** | **PENDING** | Shipment numbers also for missing costs and open deliveries, for the owner only | "Find 90 costs" and "ask about 57 shipments" would be easier with a list. Alternative: counts and a filter | Would extend E-03 | **Until decided: counts and a precise filter for the source file, no shipment numbers** |

**Also open, without an ID:** the parts of the approved example that no method produces ([list](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#47-parts-of-the-example-that-are-not-approved-yet)).

## 6. Implementation order

**Approved order. Each step still needs authorization.** Effort: S small, M medium, L large, relative to each other. Codex normally owns the backend steps. The five amendments of the review on 2026-12-27 are applied.

| Step | Content | Effort | Depends on | Touches | Stop if |
|---|---|:---:|---|---|---|
| **I0** | Record decisions, reconcile documents, confirm base | S | Owner | Documents | A prerequisite is open. **Documents done 2026-12-27; base open ([6.1](#61-prerequisites))** |
| **I1** | Dataset C and the [edge cases](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#74-failure-and-edge-cases), including more than 100 comparable groups, as test data | S | I0 | Tests, new fixture | Values differ from the hand calculation |
| **I2** | Methods M01 to M09 as pure functions. Lowest and highest before the ten; averages and counts per carrier kept | M | I1 | New module, tests | A total does not match the frozen analysis |
| **I3** | Register on the purchase path, as in [checkout preparation](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#58-checkout-preparation) | S to M | I0 | `commerce/services.py`, tests | An existing order changes, a scenario is picked without a rule, a request waits inside a transaction, or payment behavior changes |
| **I4** | Block, digest, revision 5, [allowed combinations](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#53-versions), rollback. The writer stays off | M | I2 | `reports/services.py`, `reports/presentation.py` | An old report or a hash changes |
| **I5** | Three lists, order (M10) and topic table | M | I2 | New module | The register order changes |
| **I6** | Synthesis rules S01 to S19 | M | I2, I5 | New module | A sentence has no evidence |
| **I7** | Private references | S | I4, storage choice | `reports/services.py` | A reference appears outside the private report, or cannot be deleted under the policy |
| **I8** | Availability, purchase snapshot, mismatch cases | M | I2, I3 | `commerce`, one migration | An amount or finding is disclosed, or a second payment is possible |
| **Gate 1** | **Owner and two or three logistics managers read the real output for A, B and C as plain text, before any design work. Carrier and lane contributions are evaluated first among the optional additions** | – | I2 to I8 | – | Not approved |
| **I9** | `presentation-2` contract: summary, topics, appendix, stable destinations | M | Gate 1 | `reports/projection.py` | The two formats need different data, or a fact has two main places |
| **I10** | Web report | L | I9 | Templates, CSS | Accessibility failure |
| **I11** | `pdf-3` | L | I9 | New renderer | Values differ from the web page |
| **I12** | Full PostgreSQL suite, worker, hosted CI, A1 repeated, purchase path with the provider's test mode | M | I10, I11 | – | Any failure |
| **I13** | Reading test and logistics review | S | I12 | – | Money or service misread |
| **Gate 2** | **Owner acceptance. Release is a separate decision** | – | I13 | – | – |

I10 and I11 can run side by side once I9 is fixed. Gate 1 exists so that web and PDF are built once. Exposure scenarios, richer splits and the other [deferred methods](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#8-methods-evaluated-and-deferred) stay outside the launch.

**Rollback:** new reports can return to revision 4 with one setting per product. Sealed revision 5 reports stay readable.

### 6.1 Prerequisites

State after the P7D merge on 2026-12-27.

| Prerequisite | State |
|---|---|
| P7D code | Accepted revision `76c49385d58cad97ac9d55609ace2ebf78e41bb7`, included in develop |
| develop | `f32c780af0fd183aa3e112d9b4d08f95be47924e` after the P7D merge. Before it: `27d49d43c19a486a61c7199292759c77a6046c85` |
| Hosted checks | Foundation runs [51625416723](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51625416723) (P7D) and [51300987459](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51300987459) (develop before the merge): both passed, on exactly these commits |
| P7D acceptance | **Recorded** on 2026-12-27 in [DECISIONS.md](../../DECISIONS.md#p7d-owner-acceptance--2026-12-27), with two PDF layout faults to fix before release |
| Merge into develop | **Done** on 2026-12-27, [PR #15](https://github.com/opencourse2020/bizanalytic-v2/pull/15) |
| Checks after the merge | [Passed](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/52045293424) on `f32c780af0fd183aa3e112d9b4d08f95be47924e` (P7D-G05) |
| These documents | Integrated into develop by their own pull request, after P7D |
| Rows beyond the first ten | **Open owner decision**, needed before I2. The documents say "how to get the rest" but define no way to reach an eleventh route or flagged shipment |
| P7E-B1-CL | **Not authorized** |

**Order:** the owner accepts P7D → merge into develop under separate authorization → checks pass on develop → new branch from that commit → step I1.

## 7. Risks and unverified points

| Point | State |
|---|---|
| Real checkout in provider test mode | **UNVERIFIED.** No keys here |
| Sealed reports would stop opening after a version increase | From reading the code, not run |
| Assembly time and size of the new block | **UNVERIFIED** |
| Value of the sentences to real shippers | **UNVERIFIED.** Synthetic data only, no customer review |
| Rounding differences between total and components in real files | Unknown. Counted in pilots (P7E-D-04) |
| Review and refund rules for missing sections | Open owner policy. Needed before launch (P7E-D-10) |
| Reader understanding of the new structure | **UNVERIFIED.** No reader test yet |
| Evidence richness of a purchased report (A1) | **FAIL** until I3 is built and A1 is repeated |
