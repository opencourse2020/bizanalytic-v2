# P7D commercial report visual review

**Assignment:** P7D-CL-FINAL Stage B · Claude Code · 2026-12-24
**Reviewed files:** the two internal pdf-2 candidates in `docs/samples/p7d-review-1/`, from backend `1488ab6b97641e7a52e5158a99ea7765b63d4c53`. Both hold synthetic data.

## Verdict

**The numbers can be trusted. The PDF layout is not yet at the standard of a paid report.** Every value matches the stored report and every link works. The PDF still reads as an evidence listing: the conclusions come after the tables, headings are left alone at the bottom of pages, and internal codes are printed. The web report has no broken pages, stranded headings or internal codes, because it is laid out separately. It does keep the same stored order (V3) and wording (V6, V11).

I recommend that Codex makes corrections R1–R7 before a pdf-2 report is shown to a customer. None of them removes content. Nothing was changed in the renderer, the candidates or the public sample.

## How it was reviewed

| Item | Dataset A | Dataset B |
|---|---|---|
| Data | 359 accepted of 360, USD 68,932, partial coverage | 1,080 accepted, USD 287,915 |
| Pages | 24 | 43 |
| Pages rasterised and looked at | **24 of 24** | **43 of 43** |
| Checksums against the manifest (JSON and PDF) | Match | Match |
| Internal links, unresolved | 87, 0 | 169, 0 |
| Language metadata, tagged | `en-US`, untagged (D9) | `en-US`, untagged (D9) |

Pages were rendered with PDFium and viewed four to a sheet, at a size where all body text was legible. Text extraction was used only for the consistency check below. No claim of tagged-PDF accessibility or compliance is made. No print on paper and no screen-reader reading of the PDF was done.

## HTML, JSON and PDF consistency

Each stored value was looked up in the rendered web page and in the PDF text of the same candidate.

| Checked | A | B | Missing in HTML | Missing in PDF |
|---|---|---|---|---|
| Displayed values and coverage texts (KPIs, tables, months, opportunities) | 42 | 136 | 0 | 0 |
| Evidence lines | 549 | 1,133 | 0 | 0 |

The register lists the same findings and amounts in the same order in all three. An automated test now asserts this for the web page and the JSON.

## What works

- **KPI dashboard** (page 3): six measures on one screen, each with its eligible population and status. Dataset A says "Insufficient evidence" for cost per mile and on-time rate; it never prints zero.
- **Financial honesty:** the $40.00 credit keeps its minus sign, partial coverage stays beside its value, and no portfolio total is given.
- **Charts:** bars start at a visible zero line. Months without data say "Unavailable" and draw no bar.
- **Tables:** header rows repeat after a page break. Long lane names wrap and are not cut.
- **Evidence:** each F-number opens the right entry.
- **Page numbers, header and footer** are on every page. The bookmark panel has 24 entries.
- **Typography and brand** are consistent: one font family, one heading colour, readable body text. Every amount shows its currency or unit.
- **Synthetic data is labelled** on the cover and in the header.

## Findings

Severity: **High** hurts a paying reader's trust or understanding. **Medium** slows reading. **Low** is polish.

| # | Finding | Where | Severity | Owner |
|---|---|---|---|---|
| V1 | Citation labels repeat the number: "F1 · F1 · Gross observed freight charges" | Every citation. A5, A14–A18; B7, B8, B25–B31 | High | Renderer |
| V2 | Headings stand alone at the bottom of a page, away from their text | A8, A16, A17, A22; B5 ("Monthly shipment count", chart on B6), B14, B15, B27, B28, B33, B39, B42 | High | Renderer |
| V3 | The conclusions come late. The Executive Assessment starts on B7, after four pages of tables. The Management Action Plan is on B30 of 43 | A5, A17; B7, B30. The web page has the same order, with links to both sections directly under the KPIs | High | Renderer order |
| V4 | Internal codes are printed: "scenario_total", "observed_total", "unquantified · unquantified", "insufficient_evidence", "not_triggered" | Register A4, B6, B7. Evidence A13, B21, B36–B39 | High | Register: renderer. Evidence lines: stored text, so new reports only |
| V5 | The contents page has no page numbers and no Opportunity register, and gives 24 entries equal weight. The register is also missing from the bookmarks | A2, B2 | High | Renderer |
| V6 | The Executive Assessment states no figure. It says, for example, "Coverage determines which freight decisions the evidence can support" | A5, B7 | High | Owner: the interpretation contract is frozen |
| V7 | Entries are plain lists of lines with equal weight and no labels, such as "Unavailable", a date, "Detected" | A6–A24, B8–B43 | Medium | Renderer |
| V8 | Tables and charts break badly: one carrier alone on B4, one finding alone on B7, one chart split over A3 and A4 | A3, A4; B4, B7 | Medium | Renderer |
| V9 | A table without rows shows only its header (no lanes in Dataset A) | A3 | Medium | Renderer |
| V10 | Value and coverage share a cell ("$51,424.00 · 180 of 180 eligible"), so columns are hard to compare. Numbers are left-aligned | A3, B3, B4 | Medium | Renderer |
| V11 | Look-alike items. Four "Unusual freight charge" rows are identical, and four "Observed freight increase" rows don't name their months. Eight cited entries are all titled "Gross observed freight charges" without their carrier or lane | B6, B7; B26, B27, B40–B42 | Medium | Projection. The web page has the same limit |
| V12 | The evidence appendix starts mid-page, isn't called an appendix, and no running header names the current section | A18, B31 | Medium | Renderer |
| V13 | Two thirds of the cover is empty. It doesn't say who the report is for, that it is private, or that the interpretation is rule-based | A1, B1 | Medium | Renderer |
| V14 | Place and carrier names are lower-case normalised labels ("flint bay, aa, US") | Throughout | Low | Backend labels |
| V15 | Singular and plural: "1 rows", "1 observations", "−1 shipments" | A13, A19, B19 | Low | Stored text, new reports only |
| V16 | Repetition: B10–B14 list the same carriers and lanes again that are in the tables on B3 and B4 | B3, B4, B10–B14 | Medium | Renderer |
| V17 | Chart bars look almost equal, because the months differ little and bars start at zero. The caption "Relative to zero" doesn't explain this | A3, A4; B5, B6 | Low | Renderer caption |
| V18 | "Delivery-pair coverage 0.00% · Partial coverage" reads as a contradiction | Dataset A evidence | Low | Backend status wording |

## Dataset B: why 43 pages, and what to do first

| Pages | Content | Reader |
|---|---|---|
| 1–2 | Cover and contents | All |
| 3–7 | Dashboard, tables, charts, register | Executive |
| 7–8 | Scope and Executive Assessment | Executive |
| 8–25 | Measured evidence | Analyst |
| 25–31 | Six interpretation sections and the Action Plan | Executive and manager |
| 31–43 | Appendix with 59 cited entries | Auditor |

About a third of the length is the appendix. Another part is repetition: five pages of measured evidence list carriers and lanes that the tables on pages 3–4 already compare (V16). The length is acceptable for a complete evidence record. The problem is that an executive has to pass 17 pages of measures to reach the actions. **No content should be removed now.** The repeated carrier and lane lines carry their own coverage and limits, so they should become compact rows (R9), not disappear. Improve order, navigation and layout first, then measure the length again.

## Corrections proposed to Codex

All of these are presentation only. They keep every line, qualification and evidence reference.

| # | Correction | Fixes |
|---|---|---|
| R1 | Print the citation title alone. It already begins with the F-number | V1 |
| R2 | Keep every heading with the lines after it, and keep short entries whole | V2 |
| R3 | Order by section `type`: dashboard, Executive Assessment, register, Action Plan, tables and charts, other interpretation, measured evidence, appendix | V3 |
| R4 | Use the register's labels: `priority_label` and `display`. Print a basis in words, and "No amount claimed" once when there is none | V4 |
| R5 | Contents in three groups (Summary, Analysis, Evidence) with page numbers. Add the register to the contents and the bookmarks | V5 |
| R6 | Start the appendix on a new page under "Appendix · Evidence", and name the current section in the page header | V12 |
| R7 | Keep each chart whole, avoid a single row on the next page, and print one sentence for an empty table | V8, V9 |
| R8 | Coverage in its own column, or only where it is partial. Right-align numbers | V10 |
| R9 | Print each entry's value, period, coverage and status as one labelled row, also for the repeated carrier and lane evidence. This should shorten the report without removing anything | V7, V16 |
| R10 | Cover: workspace or dataset name, "Private", interpretation origin | V13 |

R3, R5 and R6 were already in the [refinement specification](P7D_REPORT_PRESENTATION_SPECIFICATION.md#6-pdf-refinement-specification-for-codex) (§6.2, §6.6) and are not in this pdf-2. New rendering of already sealed pdf-2 reports would change their bytes, so Codex should decide between revising pdf-2 before its first real use and a pdf-3.

If R3 is accepted, the web page should follow the same order, so that both versions stay aligned (CR-10). That is a small template change on my side.

**Needs a contract change, not a layout change:** V11 needs a period and an entity name on each register finding and on each cited entry title, in a later presentation version. Stored reports stay as they are.

**For the owner:** V6. Naming the main figures in the Executive Assessment would do the most for commercial value, and it changes the frozen interpretation contract. The dashboard above it carries the figures today.
