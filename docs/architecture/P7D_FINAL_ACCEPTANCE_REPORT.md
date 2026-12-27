# P7D Stage B final acceptance package

The combined candidate is published for owner review on `integration/p7d-commercial-report`. The executive assessment, opportunity register and management actions now precede the detailed tables in both channels. The archive and accepted public sample retain their original bytes. Final phase acceptance and any merge require the owner's decision.

## Provenance and verification

| Revision | Exact commit | Evidence |
|---|---|---|
| Develop baseline | `27d49d43c19a486a61c7199292759c77a6046c85` | [Foundation](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51300987459) |
| Stage A backend | `1488ab6b97641e7a52e5158a99ea7765b63d4c53` | [Foundation](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51565649814) |
| Claude frontend implementation | `46d8e28d657f8b4aeb1522ea5a48cadc0f4f4736` | [Foundation](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51580773487) |
| Published frontend handoff and integration parent | `83534297ae92af92f1f516d0af2ac223e038d379` | [Foundation](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51581387372) |
| Combined report implementation and A/B exports | `874cc442a487d16d4c1fe62ca62560d82cee2e54` | [Foundation passed, 551 tests in 180.12 s](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51620320411) |
| Final combined implementation, including the all-lanes variation label | `d591f7a659ddb9a05d806e2f31cef71115b02698` | The acceptance-package successor on the same branch runs the complete implementation in hosted CI. [Branch run history](https://github.com/opencourse2020/bizanalytic-v2/actions?query=branch%3Aintegration%2Fp7d-commercial-report) |

The published frontend head already contained the backend. The integration branch starts at that head and preserves its existing merge ancestry. The final delivery receipt gives the exact documentation-inclusive HEAD and its run URL. Browser evidence is local and independent of Foundation.

## Backend disposition

| ID | Combined outcome |
|---|---|
| B-01 | Browser receives the authorized commercial status page. JSON negotiation, terminal navigation and worker-driven state remain covered. |
| B-02 | Preparation uses the exact dataset version and existing delivery/allowance state. Purchase and diagnostic offer presentation belong to P8C. |
| B-03 | Failed-state retry uses the server's lifecycle predicate. |
| B-04 | Private tools display numerical labels using the authoritative formatter. See C4. |
| B-05 | Report-1 revision 4 carries its sealed presentation-1 dashboard, comparisons, series and opportunity register. |
| B-06 | Both renderers read versioned section types and share the executive-first reading order. |
| B-07 | The server constructs scenario-1 from bound fields and applies the existing validator and signed review. |
| B-08 | Exact Decimal conversion and field-specific limits preserve percentage semantics and reject unsupported precision. |
| B-09 | Reviewed selections use canonical group IDs and readable labels across pages. Total capacity variations display “All lanes”. |
| B-10 | Quote, contract and hypothesis remain backend-owned choices. |
| B-11 | Page sizes 10/20/30 and a versioned private draft preserve selections and validate the whole plan. |
| B-12 | A finding links to its pinned execution and case with scoped return navigation. C5 covers unavailable support. |
| B-13 | Authorized HTML report remains accessible following PDF failure. The error response retains HTTP 503. |
| B-14 | Citation titles and stable fact targets are preserved. The PDF renders each F-number once. |
| B-15 | Findings retain their financial classification, formatted amounts, coverage and overlap. |
| B-16 | Customer interpretation detail excludes private source maps and pins. |

## Commercial report disposition

| ID | Combined result | Evidence |
|---|---|---|
| CR-01 | Six KPIs, explicit eligibility and limitations | A3, B3, structured HTML dashboard |
| CR-02 | Assessment immediately follows KPIs | A3, B3. Optional numerical Key Findings proposal below |
| CR-03 | Revision-3 numerical standard used in report and tool display | Reference pipeline and C4 |
| CR-04 | Monthly charts preserve signs, gaps and denominators | A6, B8–9, browser chart tests |
| CR-05 | Carrier and lane comparisons retain selection counts and coverage | A5, B6–7 |
| CR-06 | Named register retains classifications, conditional amounts and overlap warning | A4, B4–5 |
| CR-07 | Management actions appear before detailed analytics | A4, B5 |
| CR-08 | Section-local citation order and exact evidence targets survive reordering | Browser citation checks and 337 internal PDF links |
| CR-09 | Technical appendix starts on its own page with compact evidence entries | A20, B33 |
| CR-10 | Shared web/PDF reading order and sealed values verified | Browser tests, PDF outlines, JSON round-trip and KPI reconciliation. Independent design sign-off pending |

## Frontend interface requests

| ID | Disposition | Customer or contract effect |
|---|---|---|
| C1 | Implemented | Invalid group or plan submission rebinds the submitted fields, including submitted offer and variation rows. |
| C2 | Implemented | Form and formset validation produces readable individual messages in the guided error summary. |
| C3 | Implemented | Review resolves directional lane labels from every selected cohort, including off-page selections. Network-wide variations identify all lanes. |
| C4 | Implemented | Percent of baseline, reviewed percentage thresholds, KPI operands and opportunity amounts consume authoritative display formatting. Exact evidence remains available for inspection. |
| C5 | Implemented | The finding is authorized first. A missing scoped execution yields the generic unavailable state. Incorrect pins or invalid case indices are rejected. Cross-workspace requests remain scoped. |
| C6 | Deferred | A future additive projection could supply a verified entity label and period beside each repeated register/citation title. Requires a versioning decision and source mapping before implementation. |
| C7 | Implemented | Review repopulates saved variation fields. Share and target variations convert stored basis points to editable percentages. |
| C8 | Assessed and deferred | The evidence builder orders by priority, rule and finding ID. Stable tie order across generations can change which findings enter a capped register. Changing that requires a separate selection-policy decision. |
| C9 | Implemented | Invalid optimization pagination returns a customer-readable HTTP 400. Completed screenings expose the server-built `guided_url`. |

## Acceptance and remaining decisions

1. **Owner acceptance.** Review the two internal pairs and the visual evidence. Claude's requested follow-up is a focused reading of the revised PDFs and corresponding HTML order. No public substitution is proposed.
2. **Optional Key Findings.** A separately identified deterministic panel could repeat up to three already authorized facts, with display value, coverage, limitations and a direct local evidence link. Define a stable selection rule for available and unavailable results before approval. Keep the eight interpretation sections and provider output intact. The existing six-KPI dashboard already exposes the figures.
3. **Remaining phase boundaries.** P8C owns offer and advisory presentation. Tagged PDF accessibility, capacity and production operational verification retain their P9/P10 gates. External AI, production commerce and production notifications remain gated.

The original P7D review pair was verified against all four hashes in its manifest. Public Dataset B retains SHA-256 `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7` (JSON) and `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54` (PDF). The source comparison preserves both feature freezes, P8A, P8B, the historical PDF renderer and the existing PR #7 ancestry.

[PDF corrections R1–R10 and renderer audit](P7D_PDF_REFINEMENT_REPORT.md) · [Regression evidence](P7D_COMBINED_REGRESSION_REPORT.md) · [Revised report files, hashes and screenshots](../samples/p7d-review-2/README.md)
