# P7D commercial PDF refinement

The revised internal review package uses report-1 revision 4, presentation-1 and the pre-release pdf-2 renderer. Dataset A now runs to 22 pages and B to 39. Both put the executive assessment on page 3 and the register on page 4. The action plan begins on A4 and B5. The same reading order drives the private web report. [Candidates, reproduction and screenshots](../samples/p7d-review-2/README.md)

## Renderer eligibility

The renderer dispatch uses the report's stored PDF version. Before editing pdf-2, the audit checked the registered P7D worktrees, aggregate version counts in reachable local V2 PostgreSQL report tables, the stored report selector, archived exports, public sample bytes and the hosted Foundation configuration. No retained pdf-2 delivery was found. The frontend development database contained a pdf-1 and a diagnostic report. Hosted tests use disposable service databases. The prior pair is internal synthetic review material. The audit did not access production. Historical pdf-1 and the published sample have separate delivery paths and byte-level reference checks.

## Visual correction matrix

| Request | Change | Verification |
|---|---|---|
| R1 · citations | Emit the stored citation title once and retain its exact destination. | No duplicate F-number prefixes detected. All 119 A and 218 B link annotations target pages within their own PDF. |
| R2 · page breaks | Group a section heading with its first entry, keep short entries together and repeat table headers. | Inspected revised contact sheets for all 61 pages. Long-label regression exercises an entry taller than a page. |
| R3 · order | A shared reading order places KPIs, assessment, register and action plan before comparisons, detailed evidence and appendix. | PDF outlines and actual-route report tests at three widths verify the order. Stored section numbering and anchors survive reordering. |
| R4 · labels | Register rows use priority, classification, financial basis and condition labels. An unquantified amount displays “No amount claimed”. Selected stored evidence labels receive display-only wording. | B4–5 includes conditional and descriptive findings. The JSON retains its original classification and precision. |
| R5 · navigation | Build numbered contents and bookmarks in Summary, Analysis and Evidence groups. Register has a named entry. | Both outlines have three groups. A2 and B2 show numbered entries with destinations. |
| R6 · appendix | Start the technical appendix on a fresh page and print the active section in the running header. | A20 and B33 open the appendix. See the before-and-after appendix images. |
| R7 · charts and tables | Keep each reference chart with its scale and note. Repeat headers in split tables, constrain widow rows where practicable and provide an empty state. Long group labels can continue on another row without repeating measures. | A5 identifies empty lane groups. A6 and B8–9 show complete charts. Tall synthetic label renders successfully. |
| R8 · comparison | Right-align displayed measures and give the eligible population its own column. Where denominators differ, each measure retains its coverage label. | A5 and B6–7 show the effect, including a partial carrier population. |
| R9 · repetition | Carry all stored carrier, lane and appendix lines into two-column evidence tables. Retain periods, qualifications, original order within each entry and citation links. | Revised exports retain every stored section, entry, value and target. A20 and B33 show the first appendix rows. |
| R10 · cover | Identify dataset version, report scope, private audience, synthetic designation and actual interpretation origin. | A1 and B1 identify rule-based interpretation and their respective shipment populations. |

## Financial and visual boundaries

The archived and revised JSON objects are exactly equal after excluding the package identifier. This comparison includes all findings, overlap, model assumptions and limitations. Dataset B still reports a $2,301.25 conditional baseline, $2,201.25 modeled cost and $100.00 conditional difference. Unknown transition costs and qualifications stay attached to the scenario. PDF verification checked the six KPI display strings in each file. The PDFs use internal links only. The reference test verifies deterministic PDF bytes on JSON round-trip.

Dense evidence tables can span pages, and keeping a short entry intact can leave whitespace. Section titles and references still reflect the stored evidence. The PDF remains untagged under D9. Independent visual reconciliation by Claude and owner acceptance are outstanding. See the [decision and handoff](../../HANDOFF.md).
