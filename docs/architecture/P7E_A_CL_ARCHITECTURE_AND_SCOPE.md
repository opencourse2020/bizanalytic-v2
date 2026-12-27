# P7E-A-CL · Architecture and scope

**Status: approved by the owner with conditions, recorded 2026-12-27. Nothing is implemented.** Both feature freezes stay active outside the nine approved exceptions. Conditions are in the [decision table](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#5-owner-decisions).

2026-12-26, reconciled 2026-12-27 · Claude Code · baseline `76c49385d58cad97ac9d55609ace2ebf78e41bb7`

[Methods and intelligence](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md) · [Validation and handoff](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md) · [Completion report](P7E_A_CL_COMPLETION_REPORT.md)

## 1. Summary

1. **A purchased report is poorer than the reference sample.** The purchase path works from upload to PDF, but a customer who buys a report for Dataset B receives no opportunity findings and no modeled plan. The reference sample shows 12 findings and one plan. Audit question Q3 is answered: **FAIL** on evidence richness.
2. **Put the new intelligence in its own versioned block, sealed inside new reports.** Changing the existing metric or interpretation versions would make reports that are already sealed impossible to open.
3. **The launch package is mostly existing evidence.** It adds two calculations: the change from the first to the latest month, and monthly charge components. It also adds private shipment references, three ordered lists and fixed synthesis rules.
4. **The new findings must not depend on the opportunity register,** because purchased reports do not have one today.
5. **One report with three levels:** a management summary, a detailed analysis by topic, and a technical appendix (P7E-D-14). See [one report, three levels of detail](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#45-one-report-three-levels-of-detail).

## 2. Sources and evidence tags

| Short name | Location | State |
|---|---|---|
| Prompt | `P7E_A_CL_PROMPT.md`, held by the owner | Phase assignment. Its §4 is the governing earlier scope (P7E-D-12) |
| Owner approval | `P7E_A_CL_FINAL_CONSOLIDATED.md`, held by the owner, and the owner's confirmation in this session on 2026-12-27 | Approvals, conditions and five review amendments |
| Example | `LogiFlex_Detailed_Freight_Review.pdf`, 8 pages, held by the owner | Shows the approved organization only |
| Audit | `docs/architecture/P7D_RI_CL_AUDIT_REPORT.md` and three companion files, in the P7D-RI-CL audit worktree | Uncommitted, read from disk |
| Design | `docs/design/p7d-ri/` and `docs/design/prototypes/p7d-ri/`, in the P7D-RI design worktree | Committed locally at `e38440c`, not on origin |
| A1 evidence | `p7e-a1/` in the local session notes | Disposable scripts and results, outside the repository |

These sources are cited by section, not linked, because they are outside this branch.

| Tag | Meaning |
|---|---|
| **[S]** | Sealed in the reference report |
| **[R]** | Stored by the engine, or recomputed with the unchanged engine, but not in the report |
| **[F]** | Read from the source file |
| **[P]** | Computed with a proposed method that does not exist in the product |
| **[X]** | Observed in the A1 run |

A tag never turns a value into an approved report claim.

### 2.1 Decision traceability

The prompt says the owner approved consolidated decisions OD-1 to OD-20. **That register was not found.** The search covered the audit and design folders, the handoff, status and decision files of the related worktrees, and the Markdown and text files in the Downloads folder. Only OD-1 to OD-11 have a written definition (Audit §12), and those files still list OD-3 to OD-11 as open.

This phase relies on the directions in Prompt §4. The table matches them to audit IDs only where the audit's own text says the same thing. The consolidated register may use other numbers.

**Closed by P7E-D-12, 2026-12-27.** Prompt §4 is the governing earlier scope, together with the approvals of 2026-12-27. The mappings below stay as they are. OD-12 to OD-20 are not reconstructed.

| Approved direction (Prompt §4) | Audit ID with the same content |
|---|---|
| Accept the audit; dataset-specific findings are required | OD-1, OD-2 |
| Recover existing evidence through a versioned projection | OD-3, OD-5 |
| Specify synthesis without implementing it | OD-4 |
| Verify the purchased-report workflow | OD-6 |
| Bounded launch, steps 0 to 3 | OD-7, OD-8 |
| Approve each new method separately, before code | OD-9 |
| Private shipment references for flagged charges only | OD-10 |
| Keep the strict missing-data gates | OD-11 |
| One report with an appendix; section availability; acceptance tests; no composite scores | No match. The design's own decisions 1 to 6 cover part of this |

Decisions in this package use the prefix `P7E-D-`. They are listed once, in the [decision table](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#5-owner-decisions).

### 2.2 Contradictions found and how they are handled

| Contradiction | Handling here |
|---|---|
| The design defers monthly charge components; the audit puts them in the bounded phase | Specified for launch, because the prompt asks for it. Approved with exact reconciliation (P7E-D-04) |
| The audit suggests "The increase came from price, not volume"; the prompt says flat volume does not prove a price cause | The audit sentence is rejected. The rules state shipment counts as facts and draw no conclusion from them about the average |
| The design reads flagged charges from the register (RI-01) | Read from the stored screening results instead. Purchased reports have no register |
| The audit places lane cost and service in optional step 4; the prompt lists it as existing evidence for launch | Included as facts, without lane recommendations |
| The reports say Dataset B has a "missing" charge | It is a credit of $40.00, not a gap [F]. See [method M08](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#m08) |
| The audit says carrier and lane mix did not change | True for each one alone. The carrier-by-lane combination moves by up to 0.56 points between months [F]. Wording is limited accordingly |
| `AGENTS.md` and `CLAUDE.md` describe phase P2 | Known and outdated. The phase prompt governs |

## 3. A1 · What a customer actually receives

### 3.1 Verdict

The verdict rule was fixed before the run. PASS means the customer receives the same evidence richness as the reference. FAIL means the path runs but the customer does not. BLOCKED means it cannot be run.

| Question | Result |
|---|---|
| Does the ordinary path work from upload to private web page and PDF? | **PASS** in the isolated sandbox |
| Does the purchased report match the reference sample? | **FAIL** |
| Are other customers kept out? | **PASS** |
| Does a real provider checkout in test mode work? | **UNVERIFIED.** No test keys are configured here. Payment used the project's existing offline signed-event simulation |

**Overall: FAIL.** This is a release gate, not a blocker for the specification.

### 3.2 How it was run

- A disposable script outside the repository, on a throwaway PostgreSQL container used only for this check. Synthetic datasets A and B. No Redis was needed. The script was set to fail on any call to the AI provider or on an outgoing connection through Python's standard socket helper. Neither occurred.
- The commerce sandbox was switched on **before** the upload. Every customer step was an HTTP request. The script never called the optimization, opportunity or interpretation services and never set a paid state.
- A second Dataset B run created the reference evidence through services first and then bought the report. It is a contrast only.

### 3.3 Path observed for Dataset B

| Step | Entry point | Observed |
|---|---|---|
| Upload | `ingestion:upload` | 302 |
| Mapping | `ingestion:mapping` | 302, state `review`, 1,080 raw and 1,080 accepted |
| Finalize | `ingestion:finalize` | 302, state `ready` |
| Analysis | `analytics:start` | 302, state `complete`, pinned to the same dataset version |
| Customer analysis tools | `optimization`, `opportunities`, `interpretation`, `analytics:history`, `reports:generate` | All 404 |
| Offer | `commerce:offer` | 200. Lists 19 unavailable measures by internal name |
| Free diagnostic | `commerce:diagnostic` | 200, one use recorded. Page 200, PDF 404 |
| Delivery before payment | `commerce:fulfill` | 404 |
| Checkout without provider keys | `commerce:checkout` | 503, no entitlement |
| Checkout, simulated session | `commerce:checkout` | 303, one interpretation, 0 optimization runs, 0 opportunity generations |
| Unsigned event | `commerce:webhook` | 400 |
| Signed offline event | `commerce:webhook` | 200, entitled |
| Delivery | `commerce:fulfill` | 200, completed |
| Private page and PDF | `reports:detail`, `reports:download` | 200 and 200 |
| Another customer | Report, PDF, order and offer, in both workspaces | Eight requests, all 404 |

Dataset A followed the same path: 359 of 360 records accepted, 51 unavailable measures, a 20-page PDF and the same access results.

### 3.4 Purchased report compared with the reference

| Dataset B | Purchased [X] | Reference [S] |
|---|---:|---:|
| Opportunity findings | **0** | 12 |
| Modeled plan | **None** | 1 |
| Cited interpretation facts | 45 | 59 |
| PDF pages | 29 | 39 |
| KPIs, monthly series, carrier and lane tables | Identical | Identical |
| Flagged-charge and matched-carrier sections | Present | Present |
| Main recommendation in the action plan | "Assign evidence reconciliation to the relevant functional owners." | "Evaluate the specified scenario and its binding constraints" |
| First check listed in the action plan | "Resolve missing inclusive charges before using gross as a budget baseline." | The same sentence |

- **Why there are no findings.** An opportunity generation starts only from the customer tool in [opportunities/views.py](../../apps/opportunities/views.py). The [sandbox middleware](../../apps/commerce/middleware.py) blocks that tool. Checkout preparation in [commerce/services.py](../../apps/commerce/services.py) reuses a generation if one exists, but never creates one.
- **Why there is no modeled plan.** The [orchestration contract](../contracts/COMMERCIAL_REPORT_ORCHESTRATION_CONTRACT.md) says "No optimization is initiated". A plan also needs offers that only the customer can supply. Its absence is correct.
- **The register is a different matter.** Most rules need no optimization. The unchanged rules, run without a model, produce 10 findings for Dataset B and 2 for Dataset A [X]. Nothing in the contract forbids this, but no code does it.
- **The first check is wrong for Dataset B, in both reports.** It tells the customer to find missing charges. None is missing.

**Reference sample risk.** The approved public sample also shows findings and a modeled plan. A visitor could expect both. The sample must stay unchanged, so the fix belongs in the product and in the offer page (P7E-D-02, P7E-D-10).

### 3.5 Tests run for A1

| Command, on the isolated database | Result |
|---|---|
| Disposable purchase-path script, three cases | 3 passed |
| Disposable register-without-model script, two cases | 2 passed |
| `pytest tests/test_p8a_commerce.py` (purchase, reversal, foreign workspace) | 20 passed |
| `pytest tests/test_p6b_references.py -k "reference_pipeline and 4"` (reproduces the reference files byte for byte) | 2 passed |
| `pytest tests/test_p7d_projection.py tests/test_p5b_metrics.py` | 25 passed |

The full suite and hosted CI were not run, because no product code changed.

## 4. A2 · Capability and decision matrix

This is the only capability matrix. Other documents refer to it. The design register has 17 IDs: RI-01 to RI-07, RI-10 to RI-16 and RI-20 to RI-22. The numbers in between are unused.

**Freeze:** **C** Core Intelligence (D-052) · **R** Commercial Report (P6B) · **I** interpretation review (D-055 to D-057). Methods M01 to M10 are in the [method specification](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#2-methods).

| # | Capability (Audit §13.5) | Design IDs | Customer decision | Evidence today | New work | Depends on | Version | Freeze | Proposal | Decision |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | Cost changes | RI-05, RI-13, RI-21 | Is cost rising, and by how much? | Neighboring months stored | Selection (M01); first to latest (M02) | Gate; monthly evidence | `intelligence-1` | R; C for M02 | **Launch** | D-03 |
| 2 | Volume and unit cost | RI-03, RI-04 | Did I ship more, or did a shipment cost more? | Two-part bridge and mix stored | Selection (M03, M04) | Monthly evidence | `intelligence-1` | R | **Launch** stored parts | D-06 |
| 2b | Price and mix split | – | Is it price or mix? | None | New method | 7, new formula | Later version | C, R | **Defer** | – |
| 3 | Exposure scenarios | – | What if this level holds? | None; needs the customer's plan | New method and form | Customer plan | Later version | C, R | **Defer** | – |
| 4 | Monthly charge components | RI-20 | Which part of the bill moved? | Stored per shipment only | New method (M05) | 1; mapped components | `intelligence-1` | C, R | **Launch** | D-04 |
| 5 | Carrier scorecards | RI-02 | Which carrier do I review? | Stored | Selection (M06) | Carrier labels | `intelligence-1` | R | **Launch** | D-06 |
| 6 | Cost and service matrix | – | Does a dearer carrier deliver better? | Cost part only | New method | 8; delivery data | Later version | C, R | **Defer** | – |
| 7 | Carrier and lane contributions | – | Who drove the rise? | None by month | New method | 1; monthly groups | Later version | C, R | **Defer**, evaluated first at Gate 1 | – |
| 8 | Lane cost, service, matched price | RI-02, RI-07 | Which lanes do I look at? | Stored | Selection (M07) | Lane labels; comparable groups | `intelligence-1` | R | **Launch** facts | D-06 |
| 8b | Procurement advice | – | Whom do I award? | Needs terms and quotes | New logic and input | Terms, quotes | Later version | C | **Defer** | – |
| 9 | Shipment references | RI-01 | Which record do I pull? | In the source, deliberately excluded | Private mapping (M09) | 10 | `intelligence-1` | R, D-046 | **Launch** | D-05 |
| 9b | Invoice numbers | – | Which invoice? | Not in the schema | Ingestion change | New input field | `shipment-v1` | P5A | **Defer** | – |
| 10 | Amount of each flagged charge | RI-01 | How unusual is it? | Stored | One entry per shipment (M09) | Screening result | `intelligence-1` | R | **Launch** | D-05 |
| 10b | Total of flagged amounts | – | How much is worth checking? | None | New method and a no-sum exception | 10 | Later version | C, R | **Defer** | – |
| 11 | Business synthesis | RI-10, RI-11, RI-13 | What does it mean? | Inputs only | Rule catalog `synthesis-1` | 1, 2, 4, 5, 8 to 10, data gaps | `synthesis-1`, `findings-1` | R, I, C | **Launch** | D-07 |
| 12 | Separate priorities | RI-12, RI-14 to RI-16 | What comes first? | One combined order | Three lists (M10) | 11 | `findings-1`, `opportunity-view-1`, `actions-1` | C, R | **Launch** | D-08 |
| 12b | Customer materiality settings | – | What matters to us? | None | Settings and policy | Customer settings | Later version | C | **Defer** | – |
| – | Data gaps and credits | RI-06 | Can I trust this? | Counts stored; reason not separated | Row classification (M08) | None | `intelligence-1` | R, C | **Launch** | D-03 |

"D-03" in the last column means P7E-D-03, and so on. Numbers under "Depends on" are capability numbers. All launch items are shown through report revision 5, `presentation-2` and `pdf-3`. Validation for each launch item is in the [acceptance matrix](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#3-acceptance-matrix).

### 4.1 Why this is the smallest useful package

Remove any launch item and one of the five management questions goes unanswered:

| Management question | Needs |
|---|---|
| What happened? | 1, 2 |
| How significant is it, and where? | 1, 4, 5, 8 |
| What is supported, and what is unknown? | 11, data gaps |
| What do I do first? | 9, 10, 12 |
| How do I check it? | Evidence links in every object; 9 |

**Why the rest waits**

- **Price and mix split, cost and service matrix, contributions, flagged total:** useful, but each is a new method that needs its own approval. The launch conclusions stay honest without them. Contributions (7) are evaluated first at Gate 1, because they show whether a rise is general.
- **Scenarios, forecasts, annualized figures, procurement advice:** these need customer input or lie outside the approved product.
- **RI-22, highest minus lowest carrier average:** not needed. Showing both values avoids implying a like-for-like gap.

**Boundaries.** Lane facts describe cost and service. They do not say where to award freight. A carrier scorecard lists measures side by side. It is not a score, a grade or a profitability profile.

## 5. A4 · Evidence architecture

### 5.1 Two options

| | Extend the existing versions | **Separate block (approved)** |
|---|---|---|
| What changes | `metrics-2`, `evidence-2`, then facts, projection, claims and rules | New `intelligence-1` only |
| Reports already sealed | **They stop opening** unless every reader supports both versions | Unaffected |
| Optimization, opportunities, interpretation | All need changes and re-approval | None |
| Interpretation fact limit (64) | Dataset B uses 59. New facts would push others out | Not used |
| New database tables | None, but all analyses must be repeated | None |
| Risk | High | A second calculation path. Controlled by reusing the engine's functions and by an equality test |

**Why sealed reports would stop opening.** Opening a report re-checks its sources against the current constants. [optimization/services.py](../../apps/optimization/services.py) keeps only analyses with the current evidence and metric versions. [reports/services.py](../../apps/reports/services.py) rejects a report whose interpretation versions differ from the current ones. Raising either version returns 404 for older reports. This comes from reading the code; it was not run.

### 5.2 Recommended flow

```text
Pinned shipments (dataset version)        Frozen analysis: metrics-1, evidence-1
            |                                          |
            +--------------------+---------------------+
                                 v
              intelligence-1   methods M01 to M09, no prose
                                 v
              synthesis-1      fixed rules turn evidence into findings
                                 v
              findings-1 · opportunity-view-1 · actions-1   (each with its own order, each item with a topic)
                                 v
              presentation-2   sealed in the report, revision 5
                                 v
                    Web page   and   pdf-3
```

| Step | Rule |
|---|---|
| Inputs | The pinned dataset version and the frozen analysis. The same row count and signature checks as `ranked()` in [interpretation/projection.py](../../apps/interpretation/projection.py) |
| Calculation | Pure functions in a new module, called while the report is assembled. Decimal arithmetic with 38 digits. No stored job and no new table |
| Sealing | Inside the report document, in the same transaction. The existing database trigger makes it immutable |
| Pins | The report pins gain `intelligence`, `synthesis` and the list versions, so a new version gives a new signature |
| Integrity | One SHA-256 digest over the block and the lists, stored in the document as `content_digest` ([what it covers](#53-versions)). Pins are rebuilt when a report is opened, before the document is read, so the digest belongs in the document and is checked on opening |
| Display | The server writes every sentence, label and formatted number. Web and PDF print them. They never calculate, total or re-rank |

The register stays a separate, optional source. If a generation is pinned, its findings appear in the opportunity list. If not, the findings still work.

### 5.3 Versions

| Contract | Today | Proposed for new advanced reports | Old reports |
|---|---|---|---|
| Metrics, evidence, screening | `metrics-1`, `evidence-1`, `screen-1` | Unchanged | Unchanged |
| Optimization, opportunities | `allocation-1`, `opportunities-1`, `rules-1`, `thresholds-1` | Unchanged | Unchanged |
| Interpretation | `facts-1`, `projection-1`, `consulting-1`, `interpretation-1`, `claims-1` | Unchanged and still pinned, because the purchase guard requires it. No longer shown as the main narrative | Eight sections as sealed |
| Intelligence | – | `intelligence-1`, `synthesis-1`, `findings-1`, `opportunity-view-1`, `actions-1` | Absent |
| Availability | – | `availability-1` | Absent |
| Report schema | `report-1` | `report-1`, presentation revision 5 | Revisions 1 to 4 |
| Projection | `presentation-1` | `presentation-2` | `presentation-1` |
| PDF | `pdf-1`, `pdf-2` | `pdf-3` | Their pinned renderer |
| Free diagnostic | Revision 4 | **Stays at revision 4** | Unchanged |

**Allowed combinations.** Any other combination is rejected when a report is sealed and when it is opened (404). Revisions 1 to 4 describe today's code, from reading it, not from a run.

| Product | Revision | `presentation_revision` in the pins | Projection | PDF | `intelligence` block |
|---|---:|---|---|---|---|
| Diagnostic | 1 | Absent | None | None | Must be absent |
| Diagnostic | 2, 3 | Present | None | None | Must be absent |
| Diagnostic | 4 | Present | `presentation-1` | None | Must be absent |
| Advanced | 1 | Absent | None | `pdf-1` | Must be absent |
| Advanced | 2, 3 | Present | None | `pdf-1` | Must be absent |
| Advanced | 4 | Present | `presentation-1` | `pdf-2` | Must be absent |
| Advanced | **5** | Present | `presentation-2` | `pdf-3` | Required, with a valid digest |

A diagnostic at revision 5 is always invalid.

**Opening an old report.** Expected pins are rebuilt from a **fixed table per product and revision**, never from the current constant. Revision 4 becomes such a fixed entry. Everything else stays as today: the sources are resolved again, and the pins and signature must match.

**What the digest covers.** There is one digest, the top-level property `content_digest`. It is the SHA-256 of the canonical `intelligence` block, findings, opportunity groups, actions, topic destinations and the **list of aliases** together. It does not cover the private values behind an alias, because the storage option is open ([section 5.6](#56-private-references)). Existing revisions get no digest.

**Alias checks at opening.** Every alias used in a finding is in the list, every listed alias is used, and none appears twice. A mismatch gives 404. An alias whose private value was deleted under an approved policy shows "Reference removed". The report still opens.

**Fixtures and rollback**

- Revision 5 gets its own fixture folder. The files in `docs/samples/p6b-v1`, `p6b-v2` and `p7d-review-*` keep their hashes.
- One setting per product selects the revision for **new** reports. The advanced setting stays at 4 until `presentation-2`, the web page and `pdf-3` are ready and approved. Until then, only tests create revision 5.
- Rollback test: seal a revision 5 report, set the writer back to 4, and check that the revision 5 report still opens on the web and as PDF, and that a new report is revision 4.

**Code that checks versions today and would need a controlled change**

- `resolve()` and `report_for()` in [reports/services.py](../../apps/reports/services.py). Revisions 1 to 4 are listed explicitly, and revision 4 is treated as "current".
- `PRESENTATION_REVISION` is one constant for both products. It must be set per product so the diagnostic does not change.
- `make_pdf` in [pdf.py](../../apps/reports/pdf.py) and the version check in [pdf2.py](../../apps/reports/pdf2.py).
- `metadata()` in [reports/projection.py](../../apps/reports/projection.py), which expects an exact list of sections.
- `prepare()` in [commerce/services.py](../../apps/commerce/services.py), for P7E-D-02 ([section 5.8](#58-checkout-preparation)).

### 5.4 Evidence item: field dictionary

| Field | Type | Meaning |
|---|---|---|
| `id` | text | Stable within the report, for example `int-cost-trend-latest` |
| `method`, `method_version` | text | For example `M05`, `1` |
| `origin` | `stored`, `derived` | Copied from the frozen analysis, or computed by a new method |
| `value` | decimal text or null | Exact. Never a float, never rounded |
| `display` | text | Backend-formatted by the [numerical standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md) |
| `unit`, `currency` | text | Existing registry units |
| `numerator`, `denominator` | decimal text or null | For every rate and average |
| `population` | object | Rule in words, `accepted`, `eligible`, `missing`, `credits` |
| `period` | object | `start`, `end`, `months`, `partial` |
| `entity` | object or null | `axis`, display label, `shown`, `available` |
| `status` | enum | `available`, `partial`, `not_supported`, `not_applicable`, `unreconciled` |
| `reasons` | list of codes | Required unless `available` |
| `limits` | list of codes | Qualifications that must stay visible |
| `source_refs` | list | Report-local evidence IDs that support the value |
| `visibility` | enum | `advanced` or `private_reference` |

`available` means full coverage. `partial` means shown with its coverage and without a conclusion, unless the method says otherwise. A missing value is null with a reason, never zero.

### 5.5 Draft example

Illustrative, not a final schema. Dataset B, proposed method M05 [P].

```json
{
  "content_digest": "sha256 of the block, the lists, the destinations and the aliases",
  "intelligence": {
    "version": "intelligence-1",
    "source": {"definitions": "metrics-1", "evidence": "evidence-1", "schema": "shipment-v1", "dataset_version": 1},
    "items": [
      {
        "id": "int-component-base-2026-06",
        "method": "M05",
        "method_version": "1",
        "origin": "derived",
        "value": "247.9111111111111111111111111111111111",
        "display": "$247.91 per shipment",
        "unit": "currency per shipment",
        "currency": "USD",
        "numerator": "44624",
        "denominator": "180",
        "population": {"rule": "usable total and every mapped component", "accepted": 180, "eligible": 180, "missing": 0, "credits": 0},
        "period": {"start": "2026-06-01", "end": "2026-06-30", "months": ["2026-06"], "partial": false},
        "entity": null,
        "status": "available",
        "reasons": [],
        "limits": ["gross_only", "location_not_cause"],
        "source_refs": ["analytics-base_charges", "analytics-month-5"],
        "visibility": "advanced"
      },
      {
        "id": "int-component-other",
        "method": "M05",
        "method_version": "1",
        "origin": "derived",
        "value": null,
        "display": "Not supplied",
        "unit": "currency per shipment",
        "currency": "USD",
        "numerator": null,
        "denominator": null,
        "population": {"rule": "usable total and every mapped component", "accepted": 1080, "eligible": 0, "missing": 1080, "credits": 0},
        "period": {"start": "2026-01-01", "end": "2026-06-30", "months": [], "partial": false},
        "entity": null,
        "status": "not_supported",
        "reasons": ["field_not_mapped"],
        "limits": [],
        "source_refs": [],
        "visibility": "advanced"
      }
    ]
  }
}
```

### 5.6 Private references

Approved for authorized owners in the private advanced web report and PDF, **flagged shipments only** (P7E-D-05). Flagged-shipment references do not belong in the block above. Findings point to them by alias (`flag-1`), and an alias is valid only inside one report. An exporter, log or AI input that copies an allowlist of properties then cannot include them by accident. Report assembly keeps excluding `shipment_id` from its general row query. A second query reads four fields for the flagged rows only. See the [visibility matrix](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#1-field-visibility).

**Where the values are stored is open.** It must be decided before step I7 writes any value that cannot be deleted. No retention period or deletion method has been selected (P7E-D-13).

| | A · Sealed inside the report | B · Separate record that can be deleted |
|---|---|---|
| Place | `private_references` in the report document | Own table, linked to one report, workspace and dataset version |
| Later deletion | Not possible in place. The database trigger rejects every update, and a purchase protects its report from deletion | Possible. The report keeps the alias and shows "Reference removed" |
| Same report every time | Yes | Yes, until a deletion. The digest covers the aliases, so it stays valid |
| New database table | No | Yes, one migration |
| Extra checks | None | Workspace, report and version on every read; an alias must never open another report's value |
| PDF already downloaded | Cannot be recalled | Cannot be recalled |
| Main risk | A deletion request cannot be met | A missing value looks like an error |

**Technical view, not a decision:** B keeps every policy choice open, and A does not. The shipment data itself also stays in the dataset version, so a deletion policy must cover both.

### 5.7 Limits, failure and fallback

| Situation | Behavior |
|---|---|
| More than 20,000 shipments | Existing row limit applies |
| Months | Latest 12 comparisons, as today. Trend and first-to-latest use the same window, and the report states it |
| Carriers and lanes | Ten shown, selected over all rows. Totals, ranges and counts always cover the full population |
| Flagged charges | Ten shipments shown, with the full count |
| Block size | Proposed budget of 200 KB inside the existing 1 MB document limit. The purchased Dataset B document is 118 KB today [X]. The size of the new block has not been measured |
| A finding does not fit in the summary | It stays in its topic. The summary says how many more there are |
| A method lacks evidence | `not_supported` with a reason. Other methods continue |
| Totals do not reconcile with the frozen analysis | The report is not sealed. Delivery fails and can be retried, as today |
| Unknown version when opening a report | 404, as today |
| Synthesis finds no rule to apply | Neutral statement plus what is missing. Never a general sentence |

**Reproducibility.** The same dataset version, analysis and method versions give the same block and digest. Sorting uses exact values and then a stable key, never database order.

### 5.8 Checkout preparation

Step I3, decision P7E-D-02, exception E-07. **Rules and payment behavior stay unchanged.** From reading the code, not run.

**Why today's order has to change.** `prepare()` in [commerce/services.py](../../apps/commerce/services.py) first takes the newest completed interpretation that still resolves. Only if there is none does it look at opportunity generations. An interpretation made without a generation is therefore reused, and the buyer gets no register, even after a generation exists.

**Order for a new purchase**

| # | Step | Rule |
|---:|---|---|
| 1 | Existing order for this dataset version? | Keep it **unchanged**, with its original interpretation, also if that is null. Retries use the same order. Steps 2 to 7 do not run |
| 2 | Choose the evidence | Same actor, workspace, analysis and current rule versions only. See the next table |
| 3 | Prepare the opportunity generation | With exactly the chosen executions. The unique signature makes repeated requests reuse one record |
| 4 | Prepare the interpretation | Reuse one **only if** its pins name this generation and these executions. Otherwise request a new one |
| 5 | Not ready yet? | Return "Your report is being prepared. Nothing has been charged. Try again shortly." No order and no payment session exist yet |
| 6 | Lock and check again | In one transaction: workspace authority, dataset version, analysis, generation, interpretation, and the accepted availability list. Any difference: stop and show the new state |
| 7 | Create the order | It pins the interpretation, which names the generation. One purchase per dataset version stays enforced by the database |

**Which executions**

| Found | Used |
|---|---|
| Exactly one compatible completed generation | Its pinned executions, as in the contract today |
| No generation, no execution | None. This is the **normal path** |
| No generation, exactly one compatible execution | That execution |
| No generation, several executions | None. No scenario is picked, and the reason is recorded |
| Several generations | None. The generation without a model is reused or created |

No optimization is ever started.

**State of the generation or interpretation**

| State | Response |
|---|---|
| Completed with findings | Continue |
| **Completed with zero findings** | Continue. This is a completed check: "We checked and found nothing" |
| Queued or running | Step 5 |
| Queued or running for more than five minutes | The next customer request starts a new attempt. The old attempt cannot write its result |
| Failed, or the queue was unavailable | "Preparation failed. Nothing has been charged. Try again." The next request retries |
| Dataset too large for the check | The section is `not_supported`, with the reason, before payment |

**Transactions**

- The job is sent to the queue **after** the database transaction commits (`on_commit`, as today). The request never waits inside the transaction that must send the job.
- The short wait of up to two seconds that exists today is allowed only outside a transaction.
- Two requests at the same time: both reuse the same generation and interpretation, and the database lets only one create the order. The other request continues with that order.

**Effect on an existing test.** `test_pinned_fulfillment_and_private_boundaries` in [test_p8a_commerce.py](../../tests/test_p8a_commerce.py) expects a **new** order to reuse an interpretation made without a generation. It must be split:

1. **Historical order:** created with that interpretation, or with null. It is delivered from its original pins.
2. **New order:** pins an interpretation that names a generation.

Both keep the 404 checks and the check that a pinned order cannot be changed.

**Expected results:** 2 findings for Dataset A and 10 for Dataset B without a model. 12 for Dataset B only with the same scenario and plan as the reference.

## 6. Freeze boundaries

The nine exceptions E-01 to E-09 are **approved within their exact scope**. E-10 is **pending**. An approved exception does not mean that its tests passed. They are in the [exception register](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#4-freeze-exceptions). Unchanged in any case: optimization, payment, prices, allowance, the public sample, ingestion, external AI (off) and every sealed report.

## 7. Open points

1. The five review amendments of 2026-12-27 are applied. The [completion report](P7E_A_CL_COMPLETION_REPORT.md#8-review-amendments) shows where.
2. P7D was accepted and merged into develop on 2026-12-27 (P7E-D-01). Implementation still needs its own authorization.
3. Assembly time with 20,000 rows has not been measured.
4. Storage and retention of private references are open ([section 5.6](#56-private-references), P7E-D-13).
5. Some parts of the approved example need their own decision ([list](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#47-parts-of-the-example-that-are-not-approved-yet)).
