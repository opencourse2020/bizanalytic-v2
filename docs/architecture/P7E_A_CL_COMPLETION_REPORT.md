# P7E-A-CL · Completion report

**Start here.** 2026-12-26, closed out 2026-12-27 · Claude Code, one session · specification only, nothing implemented

**P7E-A-CL-FINAL COMPLETE — OWNER APPROVALS RECORDED AND SPECIFICATIONS RECONCILED**

"Complete" refers to the documents. Two results stay visible until they are repeated:

- **A1 evidence richness: FAIL.** A purchased report still has less content than the sample.
- **Real provider checkout: UNVERIFIED.**

## 1. What you need to know

1. **Approved:** 14 decisions (P7E-D-01 to P7E-D-14) and nine exceptions (E-01 to E-09), several with conditions. They are in the [decision table](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#5-owner-decisions).
2. **Still pending:** P7E-D-15 (shipment numbers for missing costs and open deliveries), E-10 (whole dollars), and some [parts of the example report](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#47-parts-of-the-example-that-are-not-approved-yet) that no approved method produces.
3. **Customers who buy a report today get less than the sample shows.** For the same Dataset B, the sample has 12 opportunity findings and a modeled plan. The purchased report has neither. Payment, access protection and delivery work in the sandbox.
4. **The new report has [three levels](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#45-one-report-three-levels-of-detail):** a one-page summary, a complete analysis by topic, and a technical appendix.
5. **It can lead with a real conclusion.** For Dataset B: average cost went up by $31.93 per shipment (+12.72%) from January to June. The whole change is in the basic freight charge. The cause is unknown.
6. **A rise in the average does not prove that prices rose.** The proposed Dataset C shows a 20.00% rise although no carrier changed a price.
7. **Old reports stay safe,** because the new content goes into its own versioned block.
8. **Before any code:** P7D had to be accepted and merged into develop. Both were [done](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#61-prerequisites) on 2026-12-27, after this closeout. P7E code still needs its own authorization.

## 2. Documents

| Document | Content |
|---|---|
| [Architecture and scope](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md) | A1 check, launch scope, versions, freeze boundaries |
| [Methods and intelligence](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md) | Formulas, rules, wording, order, hand-calculated values |
| [Validation and handoff](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md) | Visibility, availability, tests, exceptions, **decisions**, implementation order |

## 3. Work packages

| Package | Status | Result |
|---|---|---|
| A1 Purchased workflow | Done. **Verdict FAIL** | Path works. Content does not match the sample. Real provider checkout **UNVERIFIED** |
| A2 Scope | Done | Twelve audit capabilities matched with 17 design IDs |
| A3 Methods | Done, approved with conditions | M01 to M10, with values for A, B and a proposed Dataset C |
| A4 Architecture | Done, approved with conditions | Separate block `intelligence-1`, report revision 5, version table, checkout order |
| A5 Synthesis | Done, approved with conditions | 19 fixed rules. External AI deferred |
| A6 Contracts | Done, approved with conditions | Findings, opportunities and actions as separate lists, shown together by topic |
| A7 Privacy and availability | Done, approved with conditions | Visibility matrix, pre-purchase list, purchase snapshot |
| A8 Validation and handoff | Done | 43 tests specified, 10 exceptions (9 approved), 15 decisions (14 approved), 14 steps |

## 4. Launch scope

| Approved for launch | Deferred |
|---|---|
| Monthly and first-to-latest changes | Price and mix split |
| Existing volume bridge and shares | Exposure scenarios, forecasts, yearly figures |
| Monthly charge components | Cost and service matrix |
| Carrier, lane and matched-price facts | Carrier and lane contributions (evaluated first at Gate 1) |
| Flagged charges with private shipment references | Total of flagged amounts, invoice numbers |
| Fixed-rule conclusions, three ordered lists | Procurement advice, customer materiality settings, external AI |
| Section availability before purchase | |

## 5. Verified and proposed

| Verified in this phase | Specified only, not built or tested |
|---|---|
| Purchase path for A and B, from upload to PDF, with simulated payment | All new methods, rules, wording and order |
| Eight requests from another customer: all 404 | Version numbers and contracts |
| Unchanged opportunity rules give 10 findings for B and 2 for A without a model | Creating them on the purchase path |
| Values for A and B recalculated from the source files without application code | Expected findings and actions for A, B and C |
| Monthly changes, bridge and shares for Dataset C confirmed with the unchanged engine | First-to-latest and component values for C: hand calculation |

## 6. Tests actually run

On an isolated PostgreSQL container, since removed. Synthetic data, no Redis, no external AI.

| Test | Result |
|---|---|
| Disposable purchase-path script | 3 passed |
| Disposable script: register without a model | 2 passed |
| `tests/test_p8a_commerce.py` | 20 passed |
| `tests/test_p6b_references.py`, two selected cases | 2 passed |
| `tests/test_p7d_projection.py`, `tests/test_p5b_metrics.py` | 25 passed |

**Not run:** full suite, hosted CI, browser tests, real provider checkout. No product code changed.

## 7. Baseline and compliance

| Check | Result |
|---|---|
| Baseline | `76c49385d58cad97ac9d55609ace2ebf78e41bb7`, the head of `integration/p7d-commercial-report` |
| Worktree and branch | `.claude/worktrees/p7e-a-cl-ca5161`, `claude/p7e-a-cl-ca5161` |
| Local edits before this phase | None |
| Files changed | These four new documents, a dated section at the end of `DECISIONS.md`, and one short entry each in `PROJECT_STATUS.md` and `HANDOFF.md` |
| Source, tests, contracts in force, samples, infrastructure | Unchanged |
| Reference files | SHA-256 values match the available manifests. Nothing regenerated |
| Commit, push, merge, publication | None in this phase. The owner authorized the integration afterwards, on 2026-12-27 |
| Local test setup, added on owner request | `.runtime/local` (ignored) and `.claude/launch.json`. The simple-page previews are there too. Not part of the deliverables |
| Secret files, other worktrees, shared Redis | Secret files and shared Redis not accessed. Audit and design worktrees read only |
| Feature freezes | Both active outside the nine approved exceptions |

**Sources:** the phase prompt, the independent audit, the design package at `e38440c`, and the code and contracts at the baseline. Locations are in [architecture §2](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#2-sources-and-evidence-tags).

## 8. Review amendments

The review file `P7E_A_C_REVIEW.md` was not found in the project folders, the shared notes folders, Downloads, Documents or Desktop. This table therefore follows the five amendment numbers in the owner's document, not the section numbers of the review.

| # | Amendment | Where it is now | Future tests | Remaining gate |
|---:|---|---|---|---|
| 1 | Checkout: evidence before reuse, old orders unchanged, retries, no waiting inside a transaction | [Architecture 5.8](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#58-checkout-preparation) | V18, V23 | Repeat A1 at I3 and I12 |
| 2 | Versions: allowed combinations, old pins, digest, aliases, rollback | [Architecture 5.3](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#53-versions) | V19 to V21, V39 | Writer off until both formats are approved |
| 3 | Evidence: endpoint and neighboring shares, extremes before the ten, averages and counts per carrier | [M02](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#m02), [M04](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#m04), [M06](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#m06), [M07](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#m07) | V07, V10, V35 | Gate 1 |
| 4 | Methods and wording: Dataset C, shipment counts, charge categories, order of S01 to S04, unusual charges on both sides | [Dataset C](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#73-what-dataset-c-must-prove), [M08](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#m08), [rules](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#33-rule-catalog--synthesis-1), [edge cases](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#74-failure-and-edge-cases) | V04, V06, V09, V11 | Logistics review |
| 5 | Availability and privacy: snapshot, mismatch cases, safe retry, storage options | [Availability](P7E_A_CL_VALIDATION_AND_IMPLEMENTATION_HANDOFF.md#2-section-availability-before-purchase), [private references](P7E_A_CL_ARCHITECTURE_AND_SCOPE.md#56-private-references) | V22, V25 | Storage choice, retention policy, refund rules |
| – | Report design (P7E-D-14) | [Three levels](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#45-one-report-three-levels-of-detail), [topics](P7E_A_CL_METHOD_AND_INTELLIGENCE_SPECIFICATION.md#46-topics-and-destinations) | V26, V32, V33, V36 to V43 | Gate 1, Gate 2 |

## 9. Checks for this closeout

| Check | Result |
|---|---|
| Decisions and exceptions | 14 approved, 1 pending; 9 approved, 1 pending. Same in the detailed table and `DECISIONS.md` |
| Links, headings, tables and JSON examples in the changed parts | Checked by script |
| Figures for A and B | Recalculated from the source files, from unrounded averages |
| Carrier and route tables of the eight-page example | Match the source file for Dataset B |
| P7D and develop | Both on origin at the recorded commits. 15 ahead, 0 behind. Both hosted checks passed |
| **Not performed** | Test suite, sandbox run, provider checkout, reader test, logistics review. All new tests are planned only |

## 10. Open points

| Point | Effect |
|---|---|
| Purchased reports have no register (A1) | **Release gate** |
| Real provider checkout not tested | **Release gate** |
| P7E-B1-CL not authorized | Blocks P7E code. P7D itself is accepted and merged |
| No defined way to reach rows after the first ten | Owner decision before I2 |
| Two PDF layout faults in P7D | Fix before release |
| Storage, retention and deletion of private references | Storage blocks I7. Policy blocks production use |
| Review and refund handling for a mismatch | Blocks launch |
| Logistics review of the wording; reader test | Block final acceptance |
| P7E-D-15, E-10 and the parts of the example without a method | The approved defaults apply until decided |

**Readiness for P7E-B1-CL:** the documents are ready. P7D is accepted, merged and checked on develop. P7E-B1-CL still needs its own authorization.

Work stops here.
