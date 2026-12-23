# P7D report presentation specification

P7D-CL · Claude Code · branch `frontend/p7d-reports-opportunities` from `3f7a369`. Local work for owner review. Nothing here changes report assembly, evidence selection, formulas, report-1, pdf-1 or the public sample pair.

This document covers the authorized report-1 document on the web (WP3), the CR-01–CR-10 implementation and dependency matrix, the review of the current PDF and a refinement specification for Codex (WP4). The analytical journey is in the [analytical UX specification](P7D_ANALYTICAL_UX_SPECIFICATION.md). Backend requests are in the [backend handoff](P7D_BACKEND_HANDOFF.md).

Sources: [report generation contract](../contracts/REPORT_GENERATION_CONTRACT.md), [Numerical Presentation Standard](../contracts/NUMERICAL_PRESENTATION_STANDARD.md) (revision 3), the CR list in the [P6B completion report](../architecture/P6B_COMPLETION_REPORT.md), D-058 and D-059.

## 1. What the web report consumes

The page reads only what `reports:detail` already supplies: `document` (the immutable report-1 snapshot), `report_id`, `download` and `workspace`. The same template also renders a bare `document` (the P6B test and the public sample shape).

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

## 3. Adapter-dependent report components (built, unwired)

These need structured values with raw value, unit, coverage, status and backend display text side by side. They are not wired because report lines must not be parsed. They render only from the proposed shapes in [B-05](P7D_BACKEND_HANDOFF.md#b-05-structured-report-presentation-projection).

| Component | CR | Proposed input |
|---|---|---|
| `report/kpi_grid.html` | CR-01 | `kpis[] {label, display, status, status_label, coverage_display, ref}` |
| `report/compare_table.html` | CR-04 | `{caption, columns[{label, unit_label}], rows[{label, ref, cells[{display, status}]}], shown, available, omitted, note}`; always prints "N shown of M identified, K omitted" |
| `report/bar_chart.html` | CR-05 | `{title, unit_label, points[{label, display, scale 0–100, status}], note}`; bar length is the backend `scale`; unavailable points draw no bar; the data table is always present |

## 4. CR-01–CR-10 implementation and dependency matrix

Status words: **Web done** means implemented on the web report in this branch. **Ready, blocked** means a reviewable component exists but waits for a backend adapter. **Spec only** means this document specifies it and Codex owns the code.

| CR | Objective | Priority | Web (P7D) | PDF | Dependency | Owner of next step |
|---|---|---|---|---|---|---|
| CR-01 | One-page executive dashboard | Critical | Ready, blocked: `kpi_grid` | Spec only (§6.3) | B-05 KPI projection; owner choice of the KPI set | Codex (projection), owner (KPI list) |
| CR-02 | Dataset-specific key findings | Critical | Partial: "Executive Assessment" and the citations render as delivered | Unchanged | Report assembly is frozen; any new findings text is a backend change under the freeze | Owner decision |
| CR-03 | Financial and percentage formatting | High | Done upstream (revision 3); the web shows lines verbatim and adds `tabular-nums` | Done upstream | None | — |
| CR-04 | Carrier and lane comparison tables | High | Ready, blocked: `compare_table` | Spec only (§6.4) | B-05 comparisons with backend labels and selection disclosure | Codex |
| CR-05 | Monthly expenditure and service charts | High | Ready, blocked: `bar_chart` with data table | Spec only (§6.5) | B-05 series with integer `scale` | Codex |
| CR-06 | Prioritized opportunity register | High | Done in the local tool (`p5d/detail`, finding cards, priority, overlap). In the report, opportunity evidence stays as delivered lines | Unchanged | A register inside the report needs B-05 `opportunities[]`; commercial mode keeps opportunities inside the advanced report only | Codex |
| CR-07 | Management action plan with roles and horizons | High | Partial: "Management Action Plan" renders as delivered | Unchanged | Roles and horizons are new content; owner must approve the vocabulary; backend supplies it | Owner, then Codex |
| CR-08 | Separate technical evidence appendix | High | Partial: sections are numbered and navigable; the evidence appendix is the last section | Spec only (§6.2) | B-06 section-type metadata (`summary`, `analysis`, `interpretation`, `appendix`) so the order is the backend's | Codex |
| CR-09 | Reduce repetitive narrative | Medium | Not addressed: the frontend must not drop or merge delivered lines | Not addressed | Report assembly change under the freeze | Owner decision |
| CR-10 | PDF navigation and accessibility | High | Web is the accessible alternative: landmarks, headings, contents, keyboard anchors, print stylesheet | Spec only (§6) | ReportLab work in a new `pdf-2`; tagging needs an owner decision (§6.7) | Codex, owner |

## 5. Review of the current PDF (pdf-1)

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
| Pages 4–6 (visual) | Carrier and lane blocks alternate a measure line with its coverage line ("Gross observed freight charges · $47,069.00", then "180 of 180 eligible · Available") six times per carrier. A table with a coverage column would roughly halve this (CR-04). Partial coverage is visible ("179 of 180 eligible · Partial coverage") and must stay beside its value |
| Page 8 (visual) | Each indexed investigation repeats the same caveat line ("Investigate only. Skew, missing attributes and service terms may explain variation.") — a CR-09 candidate. Lane labels print as raw location tuples ("alder crossing, aa, US to dawn point, bb, US") |
| Page 20 (visual) | Each interpretation section repeats the same five sub-headings (Evidence, Interpretation, Hypothesis for validation, Recommendation, Validation and responsibility) with one or two lines each; citations are teal F-number links on their own line |
| Page 30 (visual) | Appendix entries list values without labels ("Unavailable", "Detected", "2027-01-01 to 2027-01-31") and repeat the portfolio caveat in every entry. The signed "Cost change · −$100.00" keeps its sign. No running header names the section, so a reader mid-appendix cannot tell where they are |

## 6. PDF refinement specification (for Codex)

### 6.1 Versioning and identity

- Implement refinements as a new `pdf-2` renderer. Keep the `pdf-1` renderer for every sealed snapshot whose `pdf_version` is `pdf-1`. A stored report never changes its PDF.
- Keep `invariant=True` and the build lock.
- Do not regenerate or overwrite `docs/samples/p6b-v1/` or `docs/samples/p6b-v2/`. Their hashes stay: `p6b-v2/B/report.json` `74d716d7…66b1b7`, `report.pdf` `29bc532a…daeb54`. A refreshed public sample is a new directory and needs owner approval (D-059).

### 6.2 Document order (CR-08)

1. Cover: title, subtitle, scope, dataset version, origin label, "Private freight analysis" or "Synthetic demonstration".
2. Contents page with section numbers and page numbers.
3. Executive dashboard (§6.3).
4. Analysis sections.
5. Interpretation sections.
6. Technical evidence appendix on a new page, labelled "Appendix".

Order comes from B-06 section types, never from title matching.

### 6.3 Executive dashboard page (CR-01)

One page from the B-05 KPI projection: four to six KPI boxes with backend display text, status and coverage, plus a three-line limitation block. No value appears that is not in the projection.

### 6.4 Comparison tables (CR-04)

Tables from B-05 comparisons. Repeat the header row on page breaks. Right-align numbers. Print the selection disclosure under each table. Lane labels keep direction.

### 6.5 Charts (CR-05)

Vector horizontal bars from the integer `scale`, each followed by its data table. Unavailable points get a text marker, not a zero-length bar. Use a single colour with direct labels, so meaning does not depend on colour.

### 6.6 Navigation (CR-10)

- An outline entry per section and appendix (`canvas.bookmarkPage` and `addOutlineEntry` from `afterFlowable`), opened to level 1.
- "Page N of M" in the footer.
- Each cited evidence entry gets a "Back to F-n reference" link to its first citing paragraph.
- Keep every anchor name verbatim from `entry.ref`.

### 6.7 Accessibility (CR-10)

- Set `/Lang` to `en-US` and keep the title, author and subject metadata; show the document title in the viewer.
- pdf-1 emits no tags (no `/StructTreeRoot` or `/MarkInfo` in the sample). The locked ReportLab 5.1.3 sets `/Lang` through the canvas `lang` argument. Its catalog lists `StructTreeRoot` and `MarkInfo` as allowed keys, but I found no structure-tree builder in the open-source package. **Codex to confirm** whether tagging is achievable with it. **Owner decision:** either accept an untagged PDF with the web report as the documented accessible alternative, or approve evaluation of a tagging-capable renderer.
- Add a running section name in the page header, so a reader mid-appendix knows where they are.
- Label every appendix value line from the backend (the PDF shows bare "Unavailable" and "Detected"); this is a report assembly item under the freeze (owner decision with CR-09).
- Keep body text at least 9.5 pt and the contrast of the current palette (ink `#14253d`, teal `#116562` on white).

### 6.8 Robustness

Glyph coverage: render unsupported characters through a documented replacement policy, or fail before saving the report, so a stored report never produces a PDF error later. The web 503 for a renderer error should be an HTML page with the same message as `report/unavailable` state `pdf_unavailable` (B-13).

### 6.9 Acceptance checks for pdf-2

- pdf-1 snapshots render byte-identically to before.
- The p6b-v2 pair hashes are unchanged.
- The outline has one entry per section; every internal link resolves; "Page N of M" is correct.
- Identical input gives identical bytes twice.
- No new figure appears that is not in the snapshot or the B-05 projection.

## 7. Open owner decisions for the report

1. The KPI set for the executive dashboard (CR-01).
2. Whether CR-02, CR-07 and CR-09 justify a report assembly change under the freeze.
3. Untagged PDF with the web report as the accessible alternative, or evaluation of a tagging renderer (CR-10).
4. Whether a refreshed public sample (`p6b-v3`) should follow pdf-2.
