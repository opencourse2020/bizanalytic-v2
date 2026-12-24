# Report generation · report-1 and pdf-1

## P7D report creation and retrieval

Newly created reports seal presentation revision 4 and the presentation-1 projection with the authorized source pins. New advanced reports pin pdf-2. Existing immutable snapshots retain their historical presentation and PDF pins. Web and PDF consumers use the same sealed values and local evidence references. The approved public sample remains on its historical version. See the [presentation contract](P7D_PRESENTATION_PROJECTION_CONTRACT.md) and [PDF rendering contract](P7D_PDF_RENDERING_CONTRACT.md).


**Final revision-3 checkpoint.** The public page now renders the approved corrected document and supplies its verified PDF. The accepted JSON and PDF live in `docs/samples/p6b-v2/B/`. The original F7 references and pending-page descriptions below document the earlier checkpoint. The current page retains noindex protection and sitemap exclusion. [Final acceptance evidence](../architecture/P7A_FINAL_ACCEPTANCE_REPORT.md)


Owner-approved P6B implementation under D-058 and D-059. The backend owns snapshot assembly, evidence projection, PDF rendering and access checks. Customer-facing page design follows in the authorized frontend phase. The temporary views and PDF renderer live in [apps/reports](../../apps/reports/). See the [P6A/P6B clarifications](../../HANDOFF.md#p6ap6b-frontend-integration-clarifications) for confirmed interpretation semantics.

## Report variants

| Variant | Inputs | Presentation |
|---|---|---|
| Diagnostic | One completed authorized analytical run for an immutable READY version. | Private web and history. Coverage, gross observed charges, availability, eligible rates, service and concentration measures, carrier and lane highlights and screening summary. No PDF. |
| Advanced | Same analysis with optional explicit optimization executions, opportunity generation and completed interpretation. | Private web and PDF from the same stored document. More analytical facts and methods, adjustments, selected comparisons, investigation flags, selected modeling and opportunity context, interpretation and authorized citations. |

Use the source analysis and confirmed dates and currency throughout. Common metrics display the same approved value across variants. Keep gross separate from adjustments, coverage separate from reported performance and signed modeled differences separate from realized savings. The portfolio aggregate stays unavailable. When a completed interpretation is selected, resolve its exact pinned sources. An explicit optional selection must agree. Selecting neither interpretation nor compatible optional sources still yields a usable report. When no completed interpretation is selected, generate a rule-based snapshot from the authorized projected evidence entirely offline.

## Commercial feature matrix

PD-02 establishes the advanced PDF and evidence-grounded interpretation. PD-06 requires one analytical basis with distinct depths. PD-07 distinguishes the bounded diagnostic from the one-time advanced purchase and advisory work. All sections follow the eligible observations in the pinned dataset. [Approved decisions](../product/OWNER_DECISIONS.md) · [Product comparison](../product/ANALYTICS_AND_REPORT_PRODUCTS.md)

| Feature | Diagnostic | Advanced |
|---|---|---|
| Data quality and core finance | Accepted/excluded records, exclusion reasons, gross coverage, core rates and aggregate charges | Same basis plus methods, dispersion, detailed components and signed adjustments |
| Carriers, lanes and delivery | Up to three carriers and three directed lanes, concentration by shipment, completion and paired timeliness | Up to ten per dimension, matched comparisons, delivery coverage and delays |
| Screening and opportunity | Method-hit count, peer coverage and one evidence-dependent invoice review step | Ranked flags and up to twelve P5D findings with priority, financial classification, overlap and required validation |
| Time and planning | Period and observed service summary | Latest twelve stored month comparisons, selected conditional cases, assignments, solver status and feasible baseline |
| Interpretation and delivery | Bounded private web document and history | Eight-section interpretation, cited evidence, management action plan, private web, history and PDF |

Diagnostic assembly accepts only an authorized analysis. Its persisted JSON and HTML contain the diagnostic projection, with no advanced interpretation, optional execution details, hidden advanced payload or downloadable PDF. The generation flag is local/test access control. P8 must authorize product eligibility before any production creation, reuse, history or download.

## Selection

- Carrier and directional lane groups rank by eligible gross over the full authorized population, using P5A eligibility and P5B metrics through the P6A ranker. Select three per dimension for diagnostic and ten for advanced. Show the identified group count and selected group coverage. Use canonical normalized labels, preserve lane direction, and retain comparability caveats.
- Advanced shows the last 12 chronological comparisons in the stored series, with stored/observed month coverage. Select the ten largest absolute peer deviations across all method hits, breaking ties by source row then method. One shipment can trigger two methods. Select six matched cohorts by descending mean gap and canonical encoded cohort definition. If P5B omitted matched detail, P5C's existing full-population screen reconstructs the same approved peer statistic on the pinned rows. Reconcile eligible rows and cohort counts before ranking. Financial ranks use missing amounts last and canonical key ties. P5D's complete register orders by approved priority, rule and immutable finding ID.
- Show every compatible selected optimization execution and case summary, with solver result, independent verification, baseline feasibility, scope and signed comparison. Show up to 12 opportunities in approved priority order with scope, strength, effort, overlap, action and limitations. Keep aggregates unavailable.
- Preserve all eight interpretation sections in canonical order and reuse each F-number. Render a backend-derived label for an aliased entity and produce only authorized customer-facing facts and mapped messages. Keep private maps, execution identifiers, source hashes, credentials and raw records out of the report projection. Show origin and the safe reason. Exclude the underlying provider request and response.

Shipment share divides group shipment count by all accepted shipments. Gross-charge share divides eligible group gross by eligible network gross. An absent group amount or a nonpositive network denominator makes the latter unavailable. Top-carrier concentration uses identified shipments. Each ranked section discloses displayed, available and omitted groups or hits. Revision 2 displayed up to six decimal places and showed the original precision for cited P6A facts. Revision 3 formats all report labels under the [numerical presentation standard](NUMERICAL_PRESENTATION_STANDARD.md). Monthly gross-change coverage shows two eligible shares in time order. P6A retains the exact facts.

## Interpretation orchestration

Today an explicit completed interpretation is reused after signature, version, workspace, analysis, opportunity and selected-execution checks. Explicitly conflicting sources fail before sealing. With no selected interpretation, assembly runs P6A's deterministic projection and wording offline. A completed fallback has an origin, reason, eight ordered sections and F-number evidence. A failed interpretation has no reusable result. The report selection lists completed interpretations only. The renderer never invokes a provider.

For production, the authorized service should select a compatible completed interpretation or initiate the approved P6A lifecycle, reauthorize the exact results and then seal the report. The customer requests a report once. P8 owns eligibility, concurrent request/idempotency handling across orchestration, explicit regeneration and access following entitlement changes. Retain earlier sealed interpretations and reports. Current synchronous verification does not dispatch that workflow.

## Persistence and versioning

A report has private actor, workspace and analysis relationships and an optional interpretation relationship. Pins include the exact analytical context and source version, selected executions and signatures, opportunity and interpretation identifiers/signatures and the report and PDF versions. A canonical pins digest provides idempotency. Equivalent requests reuse the same immutable record and changed evidence creates a separate record. Source authority and pins are checked again before creation and access. A PostgreSQL guard verifies cross-object scope and rejects report updates. P8 owns commercial eligibility and controlled regeneration policy. Completed records remain available through the same authorized sources and supported schema.

New pins include presentation revision 3. Previously sealed revision-1 and revision-2 documents remain readable after checking their original pins, and a new revision has a separate idempotency signature. Analytical, optimization, opportunity and interpretation anchors use distinct local prefixes.

The saved document has `version`, `pdf_version`, `kind`, `title`, `subtitle`, `scope`, `dataset_version`, optional interpretation origin and reason, and ordered `sections`. Each section contains ordered `entries` with a title, display lines, an optional report-local reference target and optional citations. JSON arrays preserve presentation order. Financial text is formatted with Decimal and never rounded through binary float. The internal interpretation citation target uses `interpretation-evidence-FN` for the one P6A snapshot, with the original F-number visible. Qualify the target namespace if a later report can combine multiple interpretations.

## Temporary local and test routes

All routes use the `reports` namespace at `/workspace/<workspace_id>/reports/`.

| Route | Methods and behavior |
|---|---|
| `history` | GET/HEAD at the root. Scoped reports and analyses, paginated independently. |
| `generate` | GET/POST at `analysis/<analysis>/`. CSRF-protected creation, success redirects to the saved report. |
| `detail` | GET/HEAD at `runs/<pk>/`. Reauthorize the report and sources before rendering. |
| `download` | GET/HEAD at `runs/<pk>/pdf/`. Reauthorize before rendering an advanced PDF attachment. A renderer error returns a generic 503 with the web report still available. |

Use active, verified, nonstaff workspace ownership. Apply private no-store responses and private download headers. Set `REPORTS_VERIFY_ADVANCED=1` in the local isolated environment to verify advanced reporting. The flag defaults to off. Production denies both variants under this phase's access policy. This is a local verification gate. Commerce and deployment need separately approved access policies.

PDF bytes are rendered in request memory and streamed as an attachment. Private PDFs have no artifact store or public route. The reviewed synthetic sample is a separate static build with its own [consumption contract](../samples/p6b-v1/README.md#public-sample-consumption--public-sample-1). The renderer embeds ReportLab’s bundled Bitstream Vera fonts. If report text contains an unsupported glyph, safe failure preserves the web report. Release font coverage, tagged PDF accessibility and production load testing remain open. PDF can be recreated from the exact stored report body without accessing a provider or recomputing analytics. [ReportLab](https://pypi.org/project/reportlab/)

## Final owner acceptance

The Commercial Report Feature Freeze is active. Hosted Foundation CI passed on the integrated develop revision `c3a20d9a78baf8841cf7de40c429358e1e89486a`. [Integration verification](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059617199)

Accepted static Dataset B pair under docs/samples/p6b-v1/B/:

| File | SHA-256 |
|---|---|
| report.json | `ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1` |
| report.pdf | `ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147` |

The owner authorizes this exact public-sample-1 pair for P7A. It covers 1,080 accepted shipments in January–June 2026, including 1,079 financially eligible shipments and USD 287,915 in gross observed charges. The fallback interpretation and synthetic provenance are separate fields. The 35-page PDF is 121,714 bytes.
