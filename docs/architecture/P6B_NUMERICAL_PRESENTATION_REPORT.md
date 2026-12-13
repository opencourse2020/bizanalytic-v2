# P6B numerical presentation correction

The local correction branch `codex/p6b-numeric` starts at the verified P6B governance revision `0196dc70eaa116e2affd8b7a4e9947a154e17397`. Revision 3 formats new diagnostic and advanced reports at assembly. The F7 Dataset B sample remains the accepted public pair. Its separately generated replacement candidate requires supplementary owner acceptance.

## Root cause and correction

The old report formatter converted inputs to Decimal, generally kept up to six fractional places and appended the raw unit. The appendix explicitly requested `exact=True`, which formatted the full P6A decimal string. Other paths inserted counts, coverage, basis points and booleans directly into text. Monthly endpoints and absolute deltas shared a unit, even when the delta was between two rates. Opportunity detail values and analytical numerator/denominator pairs lacked presentation units. The web template and PDF renderer both consumed these same strings.

Revision 3 replaces this formatter with a unit-aware policy. The report builder supplies the unit at each use site. Exact calculations, metric definitions, optimization, opportunity rules and the P6A projection stay in their existing services. The source fingerprint test compares the full persisted evidence for all four stages before and after report generation. The public projection retains the report-1 structure. Private technical evidence remains behind its existing authorization boundary. [Numerical presentation standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md)

## Dataset B before and after

Long original decimals are abbreviated here. Verification used the complete source values.

| Measure | Accepted presentation | Candidate presentation |
|---|---|---|
| Gross observed freight charges | 287915.000000 USD | $287,915.00 |
| Financial coverage | 0.999074… fraction | 99.91% |
| F5 · eligible shipment cost | 266.835032… USD | $266.84 |
| F6 · cost per mile | 2.708793… USD /mile | $2.71/mile |
| Cost per pound | 0.266835 USD /pound | $0.2668/lb |
| Shipment-based carrier HHI | 0.166666… index 0–1 | 0.1667 |
| F11 · top carrier share | 0.166666… fraction | 16.67% |
| F13 · top lane share | 0.055555… fraction | 5.56% |
| F15 · completion rate | 0.947222… fraction | 94.72% |
| F16 · on-time rate | 0.857282… fraction | 85.73% |
| F17 · delivery-pair coverage | 0.947222… fraction | 94.72% |
| Negative reported adjustment | -40.000000 USD | −$40.00 |
| Conditional feasible baseline | 2301.2500 USD | $2,301.25 |
| Conditional modeled cost | 2201.2500 USD | $2,201.25 |
| Signed conditional difference | 100.0000 USD | $100.00 |
| Service target / qualification | 9000 / 8000 bps | 90.00% / 80.00% |
| January to February on-time rate | 0.858824 to 0.853801, change -0.005022 fraction | 85.88% to 85.38%, change −0.50 percentage points |

The $100.00 difference applies only to the hypothetical allocation and its assumptions. Unknown transition costs, feasibility qualifications and the unavailable portfolio aggregate remain visible.

## Artifact reconciliation

| Artifact | F7 or historical SHA-256 | Candidate SHA-256 |
|---|---|---|
| [B advanced JSON](../samples/p6b-numeric-candidate/B/report.json) | `ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1` | `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7` |
| [B advanced PDF](../samples/p6b-numeric-candidate/B/report.pdf) | `ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147` | `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54` |
| [A diagnostic JSON](../samples/p6b-numeric-candidate/A/diagnostic.json) | `a19481f118b6ecb3684ed24903ccbd097d365ddc9ef47b6aa546e03ef35995c8` | `b80c749f6d874c8ddfbbbfad2ab0dd3e0c2f5b15f438bc5935b0e35889b956a2` |

The candidate B JSON is 120,796 bytes and the PDF is 121,811 bytes on 35 A4 pages. The PDF byte length and text wrapping reflect the revised labels. Each copy retains the same six-month scope, 1,080 accepted shipments, 1,079 financially eligible shipments, synthetic marker, rule-based interpretation, 22 sections and 234 entries.

Compared with the historical documents, 338 B advanced entry lines and 56 B diagnostic entry lines changed. The B scope adds thousands separators. A has 87 changed advanced lines and 16 changed diagnostic lines. Differences consist of currency and unit placement, display precision, thousands grouping, shares and coverage, percentage points, basis-point conversion, quantity and ratio-operand labels, explicit missing statuses and human-readable feasibility or verification flags. Section and entry order, headings, narrative interpretations, recommendations, financial classifications, assumptions, limitations, citations and identities are preserved. The comparison matched every corresponding numeric token on the changed lines within the applicable display resolution, allowing for rounding already present in the old six-place text.

## Reference and PDF verification

- The synthetic pipelines use the original CSVs, configurations and expected evidence summaries. The reference tests independently total eligible CSV charges and verify the published F7 hashes, both historical PDFs rendered from their sealed documents, private-route exclusions and absence of private identifiers in the sample. New and historical revision pins have distinct identities. Historical documents can still be retrieved through authorized reads.
- The reference tests compare HTML entry content with the generated backend document. An independent PDF text scan matched all 1,498 B text items and 783 A text items, including header fields, section and entry titles, lines and citation labels. The count of numbers with more than six decimal places fell from 16 to zero in B and from three to zero in A.
- For B, all 106 PDF links resolved to the pages containing the corresponding JSON target titles, across 133 unique anchors. For A, all 60 links resolved across 73 anchors. Both PDFs use internal destinations exclusively. Visual inspection of all 54 rendered pages found no new blank pages, overlapping footers or visible clipping. The existing appendix-heavy design remains a P7D concern.
- Fixtures under [the candidate directory](../samples/p6b-numeric-candidate/) include both diagnostics and both advanced JSON/PDF pairs, allowing full reproducibility checks. The F7 files remain in [the accepted reference directory](../samples/p6b-v1/B/). The frontend continues consuming the accepted pair until the owner approves a replacement.

## Final local regression

Using the locked CPython 3.13 environment and isolated backend PostgreSQL configuration, `uv run --locked --env-file .env pytest -q --tb=short --show-capture=no` passed **255 tests in 136.46 seconds** with `P6B_EXPORT_REFERENCES=0`. All 230 baseline cases ran alongside 25 new cases. The run reproduced every candidate artifact byte-for-byte. The new tests cover rounding boundaries, units, currency, small nonzero values, missing states, evidence preservation and historical access. During verification a test variable shadowed the synthetic CSV input. Renaming it restored the independent CSV check and the complete suite passed.

`uv lock --check` resolved 38 packages. `ruff check .` and `ruff format --check .` passed for the project, with 138 formatted Python files. Django `check`, `makemigrations --check --dry-run` and `migrate --check` passed. The tests ran with the interpretation provider disabled or an offline test double. The numerical portion of CR-03 is implemented and locally verified. Broader P7D design and supplementary F7 acceptance remain open.

## Supplementary owner approval

F11–F13 approve Numerical Presentation Standard revision 3 and the corrected Dataset B pair. The public release source is `docs/samples/p6b-v2/B/`. The original F7 artifacts are retained under `docs/samples/p6b-v1/B/` for historical verification. Both feature freezes remain active. Earlier review gates above are historical.
