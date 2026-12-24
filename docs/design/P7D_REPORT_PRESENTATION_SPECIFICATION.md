# P7D report presentation specification

P7D-CL-FINAL · Claude Code · branch `frontend/p7d-reports-opportunities`. First written on `3f7a369`; updated 2026-12-23 after reconciliation with develop `27d49d4` and the owner's decisions P7D-D1–D12. Nothing here changes report assembly, evidence selection, formulas, report-1, pdf-1 or the public sample pair.

This document covers the authorized report-1 document on the web (WP3), the CR-01–CR-10 implementation and dependency matrix, the review of the current PDF and a refinement specification for Codex (WP4). The analytical journey is in the [analytical UX specification](P7D_ANALYTICAL_UX_SPECIFICATION.md). Backend requests are in the [backend handoff](P7D_BACKEND_HANDOFF.md).

Sources: [report generation contract](../contracts/REPORT_GENERATION_CONTRACT.md), [Numerical Presentation Standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md) (revision 3), the CR list in the [P6B completion report](../architecture/P6B_COMPLETION_REPORT.md), D-058 and D-059.

## 1. What the web report consumes

The page reads only what `reports:detail` supplies: `document` (the immutable report-1 snapshot), `presentation` (its sealed projection, revision 4 only), `report_id`, `download`, `advisory_url` and `workspace`. The same template also renders a bare `document` (the P6B test and the public sample shape).

| Field | Used for | Never used for |
|---|---|---|
| `kind` | "Advanced report" / "Diagnostic" chip, PDF availability note | Access decisions (the server's `download` flag decides the PDF link) |
| `title`, `subtitle`, `scope` | Identity heading and meta cards | — |
| `dataset_version` | "Version N" | — |
| `synthetic`, `sample_version` | "Synthetic data" chip | — |
| `interpretation_origin`, `interpretation_reason` | Origin chip and mapped explanation | Showing provider names or raw codes |
| `sections[].title` | Numbered contents and section headings | — |
| `entries[].title`, `lines[]` | Entry heading and escaped display lines | Parsing numbers, building charts or tables |
| `entries[].ref` | Anchor id, verbatim | — |
| `entries[].citations[]` | F-number links to `#target` | — |

Lines are display strings under the Numerical Presentation Standard. The frontend never parses, sums, rounds, re-orders or re-labels them.

## 2. Web report structure (implemented)

| Region | Component | Behaviour |
|---|---|---|
| Identity | `components/report/identity.html` | Kind chip; "Synthetic data" or "Private · fixed snapshot"; `h1#report-title`; period and currency, records, dataset version, format; "Download PDF" only when the server sets `download` and a `report_id` exists; immutability note naming report-1. The diagnostic says "It has no PDF and no interpretation section." |
| Interpretation origin | `components/report/origin.html` | Renders only when the document has an origin. Labels: AI-assisted interpretation, Rule-based interpretation, Development test output. Reason codes map to the P6A/P6B customer sentences; unknown codes get a neutral sentence |
| Contents | `components/report/contents.html` | `details#report-contents`, open by default. Sticky rail beside the report at ≥1200 px (below the 66 px top bar); a bordered disclosure on narrower screens; hidden in print |
| Sections | `components/report/section.html` | `section#report-section-N` with a number; entries as cards in a responsive grid; `h3` carries `entry.ref` with `tabindex="-1"`; lines as a list; "Back to contents" per section |
| Citations | inside `section.html` | `<a class="bz-cite" id="cite-S-E-C" href="#target" aria-label="Evidence F1">`. Following one marks the evidence entry and, with scripts, reveals "Back to the reference" pointing at the exact citation. Without scripts the entry keeps "Back to “section”" and "Back to contents" |
| Closing | in `p6b/detail.html` | "Acting on this report": verify coverage and terms; figures are observed or conditional, none is a realized saving; link to Freight Advisory. No price, no upsell, not printed |
| States | `components/report/unavailable.html` | queued, running, failed, pdf_unavailable, unavailable. An empty section list shows "This report has no sections" |

Diagnostic/advanced separation is the document's: the diagnostic has 6 sections, no citations, no origin and no PDF route (404). Nothing is hidden with CSS to restrict access.

Verified on real routes with synthetic data: advanced report 22 sections, 64 citations, 0 unresolved anchors (292 in-page links in the server HTML); PDF 200 `application/pdf`; diagnostic PDF 404; no horizontal scroll at 375 px.

## 3. Structured report components (live since Stage B)

These read `presentation` (presentation-1) and print its `display` text. Reports sealed earlier have no projection and show their stored sections only.

| Component | CR | Behaviour |
|---|---|---|
| `report/dashboard.html`, `report/kpi_grid.html` | CR-01 | Six KPIs with coverage, status, method and limitations, then links to the main sections |
| `report/compare_table.html` | CR-05 | Carrier and lane tables. States how many groups are shown and omitted. Coverage is printed where it is incomplete |
| `report/bar_chart.html` | CR-04 | Bars between the backend's `zero_scale` and `scale`. Missing months draw no bar; gaps are listed below. Values are always text |
| `report/opportunity_register.html` | CR-06 | Findings in stored order with classification, priority, amount basis and limits. Never summed |
| `report/section.html`, `report/contents.html` | CR-02, CR-07, CR-08, CR-09 | Stable ids, grouped contents, citation titles, introductions by section type |

## 4. CR-01–CR-10 implementation and dependency matrix

### 4.1 Numbering

The owner's P7D-CL-FINAL assignment (2026-12-23) renumbers part of the list approved in P6B. The newer numbering is used from here on. The older documents keep theirs as history.

| P6B list and P7D documents of 2026-12-17 | Owner numbering now |
|---|---|
| CR-02 Dataset-specific key findings | CR-02 Executive summary |
| CR-04 Carrier and lane comparison tables | **CR-05** Carrier and lane tables |
| CR-05 Monthly expenditure and service charts | **CR-04** Analytical charts, widened to cost, carrier, lane, service and time |
| CR-08 Separate technical evidence appendix | **CR-09** Technical appendix |
| CR-09 Reduce repetitive narrative | Part of **CR-09**: consolidate only where every qualification stays intact |
| — | **CR-08** Evidence and traceability |

CR-01, CR-03, CR-06, CR-07 and CR-10 keep their numbers.

### 4.2 Matrix

This is the Stage A matrix, kept as history. The current state is the [CR completion matrix](P7D_FINAL_FRONTEND_REPORT.md#cr-01cr-10-completion).

| CR | Objective | Web | PDF | Decision | Waits for |
|---|---|---|---|---|---|
| CR-01 | Executive KPI dashboard | Built, waiting: `kpi_grid`; needs extra fields for the approved six KPIs | §6.3 | D5 | B-05 |
| CR-02 | Executive summary | Partial: "Executive Assessment" renders as delivered | §6.3 | D7, presentation only | B-05, B-06 |
| CR-03 | Numerical presentation | Web done: revision-3 lines shown verbatim | Done upstream | Preserve | None |
| CR-04 | Analytical charts | Built, waiting: `bar_chart` with data table; signed values not supported yet | §6.5 | D4 | B-05 |
| CR-05 | Carrier and lane tables | Built, waiting: `compare_table` | §6.4 | D4 | B-05 |
| CR-06 | Opportunity register in the report | Local tool done; in the report, delivered lines only | Table in pdf-2 | D4 | B-05 |
| CR-07 | Action plan | Partial: "Management Action Plan" renders as delivered | Table in pdf-2 | D7; conditional sequencing only, no invented owners or deadlines | B-05 |
| CR-08 | Evidence and traceability | Web done: exact F-number targets, back links, keyboard focus. Evidence titles in link names wait | §6.6 | D3 | B-14 |
| CR-09 | Technical appendix | Partial: numbered and navigable; grouping waits | §6.2 | D7 | B-06 |
| CR-10 | HTML and PDF experience | Web done as the accessible alternative; alignment review after pdf-2 exists | §6 | D8, D9 | pdf-2 candidate |

## 5. Review of the earlier PDF (pdf-1)

The pdf-2 candidates are reviewed in the [visual review](P7D_COMMERCIAL_REPORT_VISUAL_REVIEW.md).

Reviewed `apps/reports/pdf.py` (154 lines) and the public pair `docs/samples/p6b-v2/B/report.pdf` (35 pages, 121,811 bytes). Counts come from the file bytes. The pages were also read visually in Chromium's PDF viewer, loaded in memory from `/sample-report/download.pdf` with nothing saved; pages 1, 5, 8, 20 and 30 are in `screenshots/p7d/22`–`26`.

| Area | Finding |
|---|---|
| Structure | One flowing story: title, subtitle, scope, dataset line, then every section heading and entry as paragraphs. No cover, no contents page, no page breaks between parts |
| Navigation | 106 internal citation links resolve. No document outline (`/Outlines` absent), so no bookmarks. No links back from evidence to the citation |
| Page furniture | Header "BIZANALYTIC / LOGIFLEX" and "PRIVATE FREIGHT ANALYSIS" or "SYNTHETIC PUBLIC SAMPLE"; footer "report-1 / pdf-1" and "Page N" with no total |
| Tables and charts | None. Carrier, lane and monthly evidence are line lists |
| Accessibility | Untagged: no `/StructTreeRoot`, no `/MarkInfo`, no `/Lang`. Title, author and subject metadata are set. Reading order follows the story, which is linear |
| Typography | Vera and Vera Bold; 28/16/10/9.5 pt; teal section headings. `pdf_text` raises on any glyph the font lacks, which fails the whole PDF (the route then returns a plain-text 503) |
| Determinism | `invariant=True` and a build lock: identical input gives identical bytes. This protects the sample hashes |
| Size | The sample's 22 sections hold 1,133 lines; the last section (authorized interpretation evidence) holds 443 of them |
| Page 1 (visual) | The cover is the start of the content: title, three meta lines, then "Interpretation scope" and "Executive Assessment" on the same page. The executive assessment's first entry is a row of F-number links with no values |
| Pages 4–6 (visual) | Carrier and lane blocks alternate a measure line with its coverage line ("Gross observed freight charges · $47,069.00", then "180 of 180 eligible · Available") six times per carrier. A table with a coverage column would roughly halve this (CR-05). Partial coverage is visible ("179 of 180 eligible · Partial coverage") and must stay beside its value |
| Page 8 (visual) | Each indexed investigation repeats the same caveat line ("Investigate only. Skew, missing attributes and service terms may explain variation.") — a CR-09 candidate. Lane labels print as raw location tuples ("alder crossing, aa, US to dawn point, bb, US") |
| Page 20 (visual) | Each interpretation section repeats the same five sub-headings (Evidence, Interpretation, Hypothesis for validation, Recommendation, Validation and responsibility) with one or two lines each; citations are teal F-number links on their own line |
| Page 30 (visual) | Appendix entries list values without labels ("Unavailable", "Detected", "2027-01-01 to 2027-01-31") and repeat the portfolio caveat in every entry. The signed "Cost change · −$100.00" keeps its sign. No running header names the section, so a reader mid-appendix cannot tell where they are |

## 6. PDF refinement specification (for Codex)

### 6.1 Versioning and identity

- Implement refinements as a new `pdf-2` renderer. Keep the `pdf-1` renderer for every sealed snapshot whose `pdf_version` is `pdf-1`. A stored report never changes its PDF.
- Keep `invariant=True` and the build lock.
- Do not regenerate or overwrite `docs/samples/p6b-v1/` or `docs/samples/p6b-v2/`. Their hashes stay: `p6b-v2/B/report.json` `74d716d7…66b1b7`, `report.pdf` `29bc532a…daeb54`. A refreshed public sample is a new directory and needs owner approval (D-059).

### 6.2 Document order (CR-09)

1. Cover: title, subtitle, scope, dataset version, origin label, "Private freight analysis" or "Synthetic demonstration".
2. Contents page with section numbers and page numbers.
3. Executive dashboard (§6.3).
4. Analysis sections.
5. Interpretation sections.
6. Technical evidence appendix on a new page, labelled "Appendix".

Order comes from B-06 section types, never from title matching.

### 6.3 Executive dashboard page (CR-01)

One page from the B-05 KPI projection: the six approved KPI boxes (D5) with backend display text, status and coverage, plus a three-line limitation block. No value appears that is not in the projection.

### 6.4 Comparison tables (CR-05)

Tables from B-05 comparisons. Repeat the header row on page breaks. Right-align numbers. Print the selection disclosure under each table. Lane labels keep direction.

### 6.5 Charts (CR-04)

Vector horizontal bars from the integer `scale`, each followed by its data table. Unavailable points get a text marker, not a zero-length bar. Signed values need a visible zero line and a backend-supplied direction. Use a single colour with direct labels, so meaning does not depend on colour.

### 6.6 Navigation (CR-08, CR-10)

- An outline entry per section and appendix (`canvas.bookmarkPage` and `addOutlineEntry` from `afterFlowable`), opened to level 1.
- "Page N of M" in the footer.
- Each cited evidence entry gets a "Back to F-n reference" link to its first citing paragraph.
- Keep every anchor name verbatim from `entry.ref`.

### 6.7 Accessibility (CR-10)

- Set `/Lang` to `en-US` and keep the title, author and subject metadata; show the document title in the viewer.
- pdf-1 emits no tags (no `/StructTreeRoot` or `/MarkInfo` in the sample). The locked ReportLab 5.1.3 sets `/Lang` through the canvas `lang` argument. Its catalog lists `StructTreeRoot` and `MarkInfo` as allowed keys, but I found no structure-tree builder in the open-source package. **Codex to confirm** whether tagging is achievable with it. **Decided (D9):** an untagged PDF is provisionally accepted, with the web report as the accessible alternative, navigation and language metadata. No tagged-PDF or compliance claim is made.
- Add a running section name in the page header, so a reader mid-appendix knows where they are.
- Label every appendix value line from the backend (the PDF shows bare "Unavailable" and "Detected"); authorized as presentation-only refinement (D7, CR-09).
- Keep body text at least 9.5 pt and the contrast of the current palette (ink `#14253d`, teal `#116562` on white).

### 6.8 Robustness

Glyph coverage: render unsupported characters through a documented replacement policy, or fail before saving the report, so a stored report never produces a PDF error later. The web 503 for a renderer error should be an HTML page with the same message as `report/unavailable` state `pdf_unavailable` (B-13).

### 6.9 Acceptance checks for pdf-2

- pdf-1 snapshots render byte-identically to before.
- The p6b-v2 pair hashes are unchanged.
- The outline has one entry per section; every internal link resolves; "Page N of M" is correct.
- Identical input gives identical bytes twice.
- No new figure appears that is not in the snapshot or the B-05 projection.

## 7. Owner decisions for the report

The four questions raised on 2026-12-17 are answered.

| Question | Decision |
|---|---|
| KPI set for the dashboard | D5: the six KPIs listed in [B-05](P7D_BACKEND_HANDOFF.md#b-05-structured-report-presentation-projection) |
| Executive summary, action plan and repetition under the freeze | D7: presentation-only refinement; no new conclusions, and every qualification stays |
| Untagged PDF or a tagging renderer | D9: untagged provisionally accepted |
| Refreshed public sample | D10: internal review candidates only; the approved p6b-v2 pair stays public |
