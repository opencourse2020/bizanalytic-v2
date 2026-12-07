# WP1 independent quality review

**Review date** 2026-12-06  
**V2** `docs/p0-knowledge-extraction` at `e995c19c4ce97a694aedf4b3b63777c02a013893`  
**V1 evidence** `D:/django/bizanalytic-v1`, `main` at `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`

## 1. Executive summary

**CONDITIONAL PASS — CORRECTIONS REQUIRED.** WP1 identifies all three Django applications, pins the correct V1 revision, inventories the major product areas, and leaves the proposed V2 contract in draft. The catalogs are structurally sound. The source is sufficient to correct the assessment in place.

Five findings block WP2 readiness. WP1 incorrectly says the upload path skips all header corrections, understates how the cleaning order and status comparisons affect analytical cohorts, overlooks documented cost definitions and a stored field type, conflates report paths that pass different data to analytics and AI, and leaves material discrepancies between advertised and enforced entitlements. These affect which shipment rows and amounts WP2 can use, and which report types and data paths it needs to assess.

The two newer report detail views still warrant prompt owner attention. The source shows object lookups with no ownership or share-token check in the views. Deployed protections and exposure remain unknown. See WP1-R11.

## 2. Documents reviewed

| Set | Files |
|---|---|
| Project governance and WP1 criteria | Root `README.md`, `AGENTS.md`, `CLAUDE.md`, `PROJECT_STATUS.md`, `HANDOFF.md`, `DECISIONS.md`, and the WP1 sections of `prompts/P0-C.md` |
| Discovery documents | `README.md`, `00_ASSESSMENT_BASELINE.md`, `01_V1_FEATURE_INVENTORY.md`, `02_V1_BUSINESS_RULES.md`, `03_V1_WORKFLOWS.md`, `04_V1_DATA_CONTRACT_ASSESSMENT.md` |
| Catalogs | `catalogs/feature_inventory.csv`, `catalogs/business_rules.csv`, `catalogs/data_dictionary.csv` |
| Draft proposal | `proposals/PROPOSED_V2_DATA_CONTRACT.md` |

[WP1 discovery index](README.md)

## 3. Verification methodology

- Verified the branch, commit and working-tree status in both local repositories. V2 was already at the WP1 checkpoint commit with a pre-existing untracked `.idea/` directory. The preceding V2 revision `c79468b` in the baseline is the recorded starting revision, and the current V1 revision matches the one WP1 cites.
- Cross-checked claims from URLs through forms, views, models, templates, utilities and tasks. In this review, V1 paths and line references are relative to the pinned V1 tree. A route in source shows intended routing under its associated settings. Actual deployment, service behavior and third-party account state require separate evidence.
- Git reads included `git --no-optional-locks status --short --branch`, `git rev-parse HEAD`, `git log -5 --oneline --decorate`, `git ls-tree -r --name-only <V1 SHA>`, `git show <V1 SHA>:<path>`, and `git grep -n -E <pattern> <V1 SHA> -- <paths>`. V1 commands used `-C D:/django/bizanalytic-v1`.
- Two read-only `python -I -` checks used the Python 3.9.12 standard library for strict CSV parsing, duplicate detection, file and line validation, and AST inspection of schema, field and alias literals. The alias check used `re` and `difflib` to reproduce the decision order for the shipped headers and a case-only variant. It did not execute the V1 validator. Only sample headers were reported.
- Git and Python static checks ran locally through approved shell execution after the Windows sandbox helper failed to start. No Django, report, payment, email, worker, provider or browser runtime tests were run. Sample analysis was limited to headers, and production systems and production records were outside the review.

## 4. Completeness assessment

| Area | Assessment |
|---|---|
| Django apps and entry points | All three apps are accounted for. `config/urls.py:38`–52 includes the product, account, consulting and profile routes. `config/wsgi.py:14` defaults to the production profile, whose base registers the three apps. The admin-only alternate URLconf and stale-looking ASGI default are correctly flagged. The inventory needs a route-to-settings and dependency map that distinguishes source from deployed behavior. |
| Existing and partial functionality | Major marketing, account, reporting, billing and consulting capabilities are represented. The separate CSV endpoint, browser report export, report helper and route-file detail functions, signup reconciliation and provider-specific dependencies need finer evidence. The old consultation views are alternate source. Production use and abandonment remain unverified. |
| Customer and report workflows | The major entry points are recognisable. Request waits, report state changes, legacy task eligibility, actual history source and failure conditions are underdocumented. Reports cannot be audited as one uniform pipeline. |
| Business and billing rules | The catalog captures quota initialization/reset, pre-processing debit and the checkout binding mismatch. Free and paid eligibility, no-op payment handlers, and template conflicts need explicit outcomes. |
| Consulting | Both services, discovery and sample flows are captured. Mini-audit/snapshot validation, staff qualification actions, and verification state differences need their own entries. |
| Ingestion and data contract | The extended headers and broad data risks are captured. Path-specific aliases, mandatory columns versus nullable storage, missing-value behavior, charge semantics and derived fields have gaps that change WP2 inputs. |
| External dependencies | The baseline identifies the stack at a high level. Source and manifests permit a more specific map. Installed versions, worker schedules and optional engines are unverified. |

## 5. Evidence accuracy assessment

- The claims about the three apps, alternate URLconf, quota reset guard, Growth reset difference, checkout binding mismatch and report-detail lookups are corroborated. `config/settings/base.py:81`–83, `bizanalytic/urls.py:20`–22, `bizanalytic/logiflex/models.py:150`–226, `bizanalytic/logiflex/urls.py:52`, `bizanalytic/logiflex/views.py:1074, 2623, 2688`.
- All explicit CSV source paths resolve and line pointers fall within the referenced blobs. Several anchors are too broad or semantically wrong. The uniform data-dictionary pair points to a header list and a status function even for model-only semantics and derived fuel prices. No invented path was found by the reference check. See WP1-R01, WP1-R03 and WP1-R10.
- `run_all_llm_analysis` is the registered Celery task name and `run_All_LLM_Analysis` is its Python function name. The feature entry is legitimate as a task label. Source presence establishes neither worker scheduling nor eligibility for free reports. See WP1-R04.
- The workbook inventory found no tracked XLS, XLSX, XLSM or XLSB. The reader branches remain source evidence of intended Excel support. `bizanalytic/logiflex/utils/pre_process_datafile.py:930`–933. The invoice and payment labels prove the presence of date fields only. See WP1-R13.

[Baseline](00_ASSESSMENT_BASELINE.md) · [Feature inventory](01_V1_FEATURE_INVENTORY.md) · [Ingestion assessment](04_V1_DATA_CONTRACT_ASSESSMENT.md)

## 6. Data contract assessment

| Question | Verified V1 behavior and review implication |
|---|---|
| Required columns versus optional data | `ColumnNameValidator` enumerates 28 expected labels and loops over supplied headers. The advanced caller reads `Date_ship` and city columns directly. `clean_data` also reads `ShipmentID` and carrier, driver, status and five numeric inputs. `calculate_kpis` expects the derived `Diesel_Price`. In contrast, `FreightData` allows nullable inputs. Record requirements per path and per analysis, including whether a missing column fails, a null cell is transformed, or an absent optional input is estimated. |
| Identity and grain | `ShipmentID` is a nullable character field in `FreightData`. The model declares uniqueness with the legacy report foreign key, and the cleaner keeps the first ID within the submitted frame. The advanced report fingerprint is based on groups of labels. Source has no demonstrated mapping from invoices, shipment legs or aggregate rows to shipments. Leading zeros are also at risk from reader inference because input identifier and ZIP dtypes are unspecified in the advanced reader. |
| Dates, durations and service | Distinguish shipment date, invoice date and payment date. The model comments describe actual and planned transit hours, while cleaning mode-fills shipment dates and combines completion labels with service-level labels. Planned duration has no demonstrated role in the status computation. Where a KPI uses actual versus promised events, require their time basis and timezone and define treatment of overdue in-transit rows. |
| Distance and organizations | The model comment says estimated miles. Actual and loaded miles are still unknown at the upload boundary. Geography is inferred through reference lookups and can change a lane or default a fuel price. Carrier and driver names are labels, with `Unknown` filling missing names. Use separately identified entity keys and record location/identity uncertainty before comparisons. |
| Money and units | The model comment describes freight charge before fuel/accessorials and names the fuel field as a surcharge. Actual invoice inclusion and currency remain unknown. Cost-only optimization and cost anomaly paths use different component sets. The contract needs an explicit base/total/unknown basis, currency and rate denominator per amount, and distinct revenue, fuel surcharge, purchased fuel and fuel volume concepts. |
| Missing values and aliases | Ignore neither deduplication nor imputation when establishing eligibility and denominators. Separate exact aliases, automatic guesses, unrecognised values, rejected rows and derived or imputed values in the dictionary. Include what happens when every value is missing, a date is unparseable or a denominator is zero. |

**Draft assessment.** The proposed V2 direction is sound on provenance, grain, scoped identity, units, currency, retained corrections and analysis eligibility. It remains a discussion draft. A later version needs explicit component inclusion and reconciliation rules, event/timezone semantics and an eligibility matrix by analysis. V1 source should inform those choices without deciding V2 business policy. See WP1-R01 to WP1-R03 and WP1-R12.

[Data dictionary](catalogs/data_dictionary.csv) · [Proposed V2 contract](proposals/PROPOSED_V2_DATA_CONTRACT.md)

## 7. Business rule consistency assessment

| Rule area | WP1 coverage | Review result |
|---|---|---|
| Accounts | Base mandatory verification, local override and signal noted | Verified. Signup also creates or links a LogiFlex client in `bizanalytic/profiles/forms.py:39`–94. The signup and confirmation transitions should both be recorded. |
| Subscriptions | Growth setup/reset, daily timing and up-front debit noted | Verified, with additional conflicts. The template advertises five Growth reports and unlimited Pro reports, while the model tracks two finite allowances and mutates both counters on eligibility reads. Checkout event routing is distinct from verified purchase processing. |
| Reports | Free legacy and newer signed-in uploads noted | Legacy free records are approved and marked for download before preprocessing finishes. Legacy local analysis has an incompatible data handoff. Newer health check and full report records both reach the same advanced generator in the reviewed view. |
| Consulting | Rate limits, verification and sample delivery noted | Verified at the source level. The sample record status and actual email-verification flag diverge, and repeat download behavior follows from the view and model. |
| Data | Duplicate removal, coercion and status ambiguity noted | The headline concerns are valid. Required/optional rules and contradictions across ingest, storage and analysis need to be resolved in the evidence record, with genuinely unknown semantics carried forward. |

[Business rules](02_V1_BUSINESS_RULES.md) · [Workflows](03_V1_WORKFLOWS.md)

## 8. Catalog integrity assessment

| Catalog | Records × columns | Unique keys and exact duplicates | Blank fields | V1 reference occurrences checked |
|---|---:|---|---|---:|
| Feature inventory | 26 × 11 | 26 distinct feature IDs, zero duplicate rows or names | 0 | 114 across the two reference columns, 33 distinct |
| Business rules | 11 × 12 | 11 distinct rule IDs, zero duplicate rows or statements | 0 | 20, all distinct |
| Data dictionary | 29 × 15 | 29 distinct original names and proposed names, zero duplicate rows | 17 unit cells, 4 alias cells | 58, using the same two anchors |

Strict CSV parsing and row-width checks passed. All 192 reference occurrences resolved to files or in-range line pointers in the pinned V1 tree. All 15 local Markdown links in the seven existing discovery documents resolved. File existence and row dimensions do not verify claim accuracy. The dictionary repeats the same missing/default/inconsistency text in all 29 rows. Some blanks are legitimate for fields without a unit or supported alias, but the schema uses an empty cell for both absence and uncertainty. The feature catalog uses only two generic dependency descriptions, and the high-level Markdown cannot distinguish several specific rows or their scope. See WP1-R07 and WP1-R10.

## 9. Prioritized findings

### WP1-R01 — Active header corrections and actual reader paths are misrepresented

**HIGH · Blocks WP2.** F-010 and the ingestion assessment say the advanced upload keeps the original headers. The validator calls `df.rename(..., inplace=True)` for accepted regex/fuzzy suggestions. The exact-match branch accepts case-insensitive matches without renaming them. The advanced path calculates corrected dates without assigning them. The legacy worker assigns the fixed series to `Date` then drops it before saving and analyzing. The `Date`-based scikit-learn cleaner is separate from the routed `clean_csv` view, which parses a CSV and puts the DataFrame in a JSON response without calling that cleaner. Evidence in `bizanalytic/logiflex/utils/pre_process_datafile.py:432`–559, `:825`–841, `:888`–896 and `:939`–974, `utils/process_data.py:15` and `:535`, and `views.py:1885`–1897 under LogiFlex.

**Impact.** The extended sample's `OrigineZIP` is a regex rename. The shorter sample is missing four raw canonical labels. The header check classified `Distance_`, `FuelCost` and `FreightCost` as regex renames and `Delivery_hrs` as a fuzzy rename. Case-only `date_ship` still lacks the exact label downstream accesses. The 28-column list and existing CSV do not establish an accepted format. Both worker paths also write CSV under an input-derived filename, including after Excel parsing, leaving file provenance and reread behavior ambiguous.

**Correction.** Reconcile F-010, F-011 and the ingress matrix with actual mutations, required labels, reader guard behavior, collisions, case, date preservation, raw/derived artifact paths and preprocessing errors. Mark tested header classification as static. Record that no full upload was executed.

### WP1-R02 — Row grain, imputation and service outcome change the analytical population

**HIGH · Blocks WP2.** WP1 mentions deduplication, imputation and the status case mismatch, but does not specify the cohort and procedural consequences. V1 keeps the first shipment ID in an input frame, and the legacy model's uniqueness is report-scoped. It coerces numeric values and fills means before removing in-transit and unknown rows. An all-missing numeric column has no mean to fill, and no parseable shipment dates can leave the mode empty. `on-time` and `delivered` become lowercase `delivered`, while `late` and `overdue` become `delayed`. Those are grouped together for completed analysis, but several computations compare title-case `Delivered`, and contingency uses lowercase labels. Evidence in `bizanalytic/logiflex/models.py:517`–565, `views.py:2446`–2455, and `utils/local_analytics.py:22`–135, `:142`–162 and `:182`–217 under LogiFlex.

**Impact.** Valid split or invoice-line rows can be dropped as duplicates, different reports can share a fingerprint, and imputed amounts can incorporate rows outside the analyzed cohort. Service KPIs can count completion as timeliness or produce zero where normalized rows exist. Silent zero, missing and invalid inputs affect distinct denominators and can change rankings and later savings claims.

**Correction.** Document row scope, deduplication keys and order, null/invalid behavior, exact status mapping and the actual cohort for each report path. Flag blank IDs, all-unparseable dates, all-missing values, zero denominators and incompatible casing as verification cases for WP2. Keep completion and promised service outcomes distinct.

### WP1-R03 — Freight charge definitions, field types and derived costs are incomplete

**HIGH · Blocks WP2.** The dictionary labels `Surcharges` decimal even though V1 stores descriptive text. It omits the distinct stored `Date` field, and calls out no specific analytical dependency for accessorials even though the lane and anomaly code consumes them conditionally. The stored field comments describe estimated distance, freight before fuel/accessorials, fuel as a surcharge, actual transit and planned transit. Those comments document model intent and do not establish the meaning of every uploaded invoice. The code uses `FreightCost_USD` alone in allocation cost aggregation, adds accessorials in one lane total, and conditionally sums fuel and accessorials into anomaly totals. Evidence in `bizanalytic/logiflex/models.py:517`–558, `utils/or_models.py:70`–85, `:288`–357, `:806`–814, and `utils/local_analytics.py:124`–135 under LogiFlex.

**Impact.** Calling all freight totals equivalent can double-count charges or omit them. A field named `_USD` does not prove currency conversion relative to the invoice `Currency`. Fuel surcharge is not measured fuel consumption. The `FuelEfficiency` calculation infers gallons from the fuel amount and derived `Diesel_Price`, which uses origin state reference prices and a fallback when a city cannot be matched. That estimate is unsuitable as measured MPG absent an evidenced equivalence. `bizanalytic/logiflex/utils/pre_process_datafile.py:676`–678 and `:744`–768.

**Correction.** Record storage types and units separately from proposal types, and preserve the model's stated component boundaries alongside unresolved invoice semantics. Add per-pipeline charge composition, dependencies and zero/missing treatment, including the distinct meanings of `CostPerMile` and `TotalCostPerMile`. Cross-reference derived features and versioned eligibility before using a cost or savings baseline.

### WP1-R04 — Report and AI workflow merges paths with different inputs and states

**HIGH · Blocks WP2.** Free, signed-in legacy and new-client uploads enqueue preprocessing and call `.get()` on the result. The free path marks the report approved and downloadable before the worker result. That worker calls `run_analysis(data)`, which passes the three-frame return from `clean_data` as though it were one frame. The legacy report detail at `views.py:279`–281 has the same mismatch. Separately, the `run_all_llm_analysis` task selects unapproved processing/late `LogiflexReport` records and has lite and advanced branches. It is not shown in the free worker's terminal path, and the pinned source search did not find its schedule. Evidence in `bizanalytic/logiflex/views.py:1680`–1698, `:1832`–1835, `:2231`–2236, `utils/pre_process_datafile.py:895`–914, and `utils/local_analytics.py:53`–135, `:599`–619 and `:1302`–1374.

**Impact.** The presented successful report lifecycle overstates the actual handoff. The newer upload correctly unpacks the frames and directly calls the advanced report generator for both record types. It reports success while the `populate_from_results` call that sets completed status is commented out. The reviewed dashboard queries `LogiflexReport`, and the newer detail views query `FreightOpsReport`. A report version, failure-state and provider matrix is needed to determine the actual candidate evidence and outputs. `bizanalytic/logiflex/views.py:625`–655, `:2372`–2382, `:2441`–2442, `:2511`–2527 and `:2603`–2615, `models.py:619`–628 and `:1171`, and `utils/report_generator.py:1024`–1114 under LogiFlex.

**Correction.** Trace free legacy, paid legacy, new-client and newer diagnostic/full paths individually, including file, cleaned cohort, persistence, local versus queued steps, approval and view. Mark the tuple mismatch as a source-visible failure, identify the differing report and AI registrations, and leave deployed scheduling and delivery unknown.

### WP1-R05 — Commercial copy and report eligibility disagree

**HIGH · Blocks WP2.** The pricing template advertises a one-time free diagnostic, up to five Growth reports monthly and unlimited Pro reports. Its $5 one-time Lite, $49 one-time Advanced and $29 monthly alternatives are commented out. The model initializes Growth at five lite and five advanced and resets it to three lite and five advanced. Pro is capped at ten lite and 1,000 advanced in the model. Eligibility mutates counters before the check, ignores `is_active` itself, and can be invoked by simply rendering the dashboard. The free legacy upload does not show a one-per-customer quota check in that view. An advanced type-1 path permits a missing payment at the gate but can dereference it when recording usage. The new-client legacy view uses the lite eligibility method for both report types. Staff approval writes a paused/cancelled status and cancellation date without calling the separate model methods that deactivate payment or clear quota. Evidence in `bizanalytic/templates/logiflex/stripe_pay.html:162`–255, `:270`–312 and `:369`, `bizanalytic/logiflex/models.py:94`–255, and `bizanalytic/logiflex/views.py:625`–689, `:1611`–1720, `:2001`–2050, `:2177`–2233 and `:2348`–2392.

**Impact.** A plan label or checkout event cannot be used to infer the report families and service levels V1 actually delivers. The webhook verifies a signature and dispatches failure and refund events, but `handle_invoice_payment_failed` and `handle_refund` are stubs. Payment and credit side effects deserve review before any claim of idempotent retries, price reconciliation or cancelled entitlement. `bizanalytic/logiflex/views.py:1099`–1136, `:1226`–1282, `:1345`–1350, `:1362`–1396 and `:1435`–1438.

**Correction.** Reconcile visible template copy, historical blocks, model plan codes, credits, callbacks and initialization/reset rules in one matrix. Document the missing-payment, inactive/expired, free, renewal, failure and refund paths, their report type and the outcome supported by source. Keep live SKU prices and external state unknown.

### WP1-R06 — Upload restrictions need a call-site check

**MEDIUM · Does not block WP2.** Both LogiFlex route-file fields declare CSV/Excel MIME allowlists and a 5 MiB maximum. The validator is on the field's `clean` method, while the reviewed upload paths assign the raw request file and save the model. A declared model restriction does not prove it runs on those paths. The advanced reader has CSV/Excel branches without an explicit unsupported-extension result there. Consulting forms perform their own extension and 25 MiB checks. Evidence in `bizanalytic/logiflex/models.py:339`–348 and `:634`–639, `bizanalytic/profiles/formatChecker.py:26`–36, `bizanalytic/logiflex/views.py:2341`–2402, `bizanalytic/logiflex/utils/pre_process_datafile.py:927`–940, and `bizanalytic/consulting/forms.py:197`–205 and `:330`–336.

**Impact and correction.** Eligibility to parse, reject or save an upload depends on the entry point. Record where validation is invoked, what the file checks cover, and whether failure can leave a report, stored file or used credit. Keep runtime validation as unverified.

### WP1-R07 — Runtime coverage and dependencies need path-specific evidence

**MEDIUM · Does not block WP2.** The baseline is correct on the admin-only defaults and the richer WSGI route tree. It needs both Celery initialization paths and the source-to-manifest dependencies. `requirements/base.txt` identifies Django 5.2.4, allauth 65.10.0, Pandas 2.3.1, PuLP 3.3.0 and OpenAI, Anthropic and Google SDKs. `requirements/production.txt` includes base and lists Stripe 12.4.0, Celery 5.5.3, Redis and Django cache/results adapters. The source imports SciPy and scikit-learn. The manifest check found neither listed directly in the two files and found no openpyxl/xlrd declaration. The source includes multiple social account providers and Celery results/beat integrations. Evidence in `config/settings/base.py:60`–83, `config/settings/production.py:25`–56, `config/settings/celery.py:4`–8, `bizanalytic/celery.py:4`–8, `bizanalytic/logiflex/utils/local_analytics.py:1`–13 and `utils/process_data.py:1`–8.

**Impact and correction.** The generic dependency descriptions cannot identify a path's requirements or distinguish optional provider configuration. Add actual route or entry point and source/manifest dependencies for each major feature and worker. Treat Excel, social-provider enablement and scheduler availability as runtime questions.

### WP1-R08 — Consulting status and follow-up behavior can be determined further from source

**MEDIUM · Does not block WP2.** Both sample submitters create rows with business status `VERIFIED` before mail confirmation, while `is_verified` defaults false. The sample download view verifies the lead, calls the owner notifier on every eligible request before checking whether the service PDF is present. Model expiry applies only while unverified, so subsequent sample use is permitted by the source conditions. Discovery verification filters to unverified leads. Admin bulk actions explicitly cover contacted, qualified, converted and disqualified states. The active form includes a honeypot and source has commented-out timing checks. Evidence in `bizanalytic/consulting/views.py:183`–245, `:279`–305 and `:422`–448, `models.py:148` and `:190`–218, `forms.py:45`–72 and `admin.py:91`–119 within the consulting app.

**Impact and correction.** Status can overstate verified leads, and notifications can repeat. Separate discovery, mini-audit/snapshot and sample branches, the two verification states, file limits, cache throttling, transition actions and manual qualification. Proposal automation, lead fulfillment and the delivery of notifications remain unverified.

### WP1-R09 — PDF export and selected capability classifications are incomplete

**MEDIUM · Does not block WP2.** F-016 only examines URL evidence and leaves LogiFlex PDF export unverified. The legacy report template has an `html2pdf` export path and newer full/health templates have print controls. These are identifiable client-side capabilities. The white-label claim has separate evidence requirements. Other grouped rows omit operations such as the report helper and route file details, profile contact requests, and signup-time linking. Evidence in `bizanalytic/templates/logiflex/report_view.html:1152, 1456`–1460, `bizanalytic/templates/logiflex/reports/full_report.html:35`, `bizanalytic/templates/logiflex/reports/health_check.html:29`, `bizanalytic/logiflex/urls.py:31`–47, and `bizanalytic/profiles/urls.py:13`–26 and `forms.py:39`–94 within profiles.

**Impact and correction.** Feature and reuse decisions can discard useful report assets or overstate available exports. Record customer-facing browser export/print separately from consulting's static PDF and from any server-generated or white-label report. Inventory the omitted routed functions or classify them as partial if the handler has no business behavior.

### WP1-R10 — Catalog integrity checks pass structurally but need stronger evidence

**MEDIUM · Does not block WP2 independently.** All CSV keys and explicit path references resolve. All data rows cite the same generic pair, and all data rows repeat missing behavior as both default and inconsistency. Features have no blank dependency cells, but all 26 use one of two generic strings. Some rule line numbers lead near the declaration without identifying the relevant test or transition. Row-level mismatches include F-010/F-011, F-016 and BR-BIL-003's broad “Handle payment lifecycle events” label. [Data dictionary](catalogs/data_dictionary.csv) · [Feature catalog](catalogs/feature_inventory.csv) · [Rule catalog](catalogs/business_rules.csv)

**Impact and correction.** A structural check can pass while evidence still fails for a specific claim. Use per-field and per-rule anchors, list relevant dependencies, and differentiate `not applicable`, unknown and unset. Keep a short ID crosswalk in the Markdown. Cover all 28 extended labels, the separate `Date`, and reference or derived fields by name or by an explicit cross-reference to the future metric catalog.

### WP1-R11 — Report authorization concern is corroborated in the source

**MEDIUM for WP1 completeness · Does not block read-only WP2.** Treat the V1 security risk itself as urgent. The newer detail views use the route's report identifier to load and populate report content without user, ownership, share grant or report-type checks in those classes. The legacy reader uses approval, ownership and download-code branches. The review found a source-level control gap. Production exposure depends on deployment safeguards and was not tested. Evidence in `bizanalytic/logiflex/urls.py:40`–47 and `bizanalytic/logiflex/views.py:218`–263, `:2618`–2635 and `:2683`–2702.

**Impact and correction.** The report model carries operational and financial results that require object-level authorization. Keep the owner notification visible and link the concern from the report rule and workflow evidence. Any deployment verification or remediation requires separate authorization and must use an appropriately protected environment.

### WP1-R12 — Proposal needs analytical eligibility rules before it can become a contract

**MEDIUM · Does not block WP2 once the V1 evidence corrections are made.** The draft correctly separates source identity, row provenance, service status and recorded currency conversions in principle. It does not yet define versioned required/optional fields by supported input and analysis, treatment of cancellations and credits, component inclusion and reconciliation, compatible lane/mode/service comparisons, or the rules for partial acceptance and retention. [Proposed V2 contract](proposals/PROPOSED_V2_DATA_CONTRACT.md)

**Impact and correction.** A proposed name alone cannot determine what data can support a savings estimate or an on-time rate. Add a decision-backed data eligibility matrix, include source and effective date for conversions and price estimates, and define measurement and exclusions separately for each candidate analysis. Keep the contract marked draft until the owner approves it.

### WP1-R13 — Date terminology overstates the sample evidence

**LOW · Does not block WP2.** The ingestion assessment describes invoice/payment timestamps. The samples show the header names, and V1 stores both as `DateField`. Nothing in those references establishes time-of-day or timezone values. Evidence in `bizanalytic/static/assets/sample/freight_routes_sample.csv` and `bizanalytic/logiflex/models.py:542`–545.

**Impact and correction.** Readers may assume event precision that V1 has not established. Describe them as dates, and record time-of-day semantics separately if evidence becomes available.

## 10. Required corrective actions

1. **Repair ingestion lineage and dictionary evidence (WP1-R01 to R03).** Produce one source-backed path matrix for sample, legacy, newer and standalone surfaces. Acceptance requires actual alias mutations, V1 field types, row grain/ID status, missing and denominator rules, and cost composition. Distinguish model intent from uploaded semantics. Cross-reference derived fields instead of treating them as raw columns.
2. **Repair the report lifecycle (WP1-R04).** Name the route, model, cleaner return shape, local analysis call, provider path and state/approval behavior for each report generation. Acceptance requires documenting the tuple mismatch, task eligibility and unknown scheduler, both newer report types' generator call, and what each history/detail view reads.
3. **Reconcile tiers and entitlement by report family (WP1-R05).** Compare visible versus historical template blocks, internal plan codes and counters, access gates, no-op callbacks and state transitions. Separately record what requires Stripe or owner evidence. Acceptance requires enough detail to scope free, health-check and paid report outputs without assuming advertised allowances.
4. **Recheck WP1 and obtain owner acceptance.** Verify corrected CSVs and their meaning against the Markdown and pinned V1 source, keep the report authorization finding visible, and leave open V2 policy choices in draft. These corrections are documentation work. The accepted checkpoint remains an owner decision.

## 11. Remaining uncertainties

- Which settings, routes, provider credentials, feature variants and task schedules the deployed service actually uses.
- Active Stripe products and prices, real entitlement states, settlement/refund reconciliation and payment retry behavior in operation.
- Actual shipment grain and ID uniqueness in source systems, loaded/actual distance, freight charge inclusions, fuel volume, source currency, timeliness events and data completeness. Samples establish headers and conventions only.
- Excel runtime engine availability, data and report artifact retention, private storage configuration, upstream authorization and human consulting follow-up.
- Runtime analysis correctness, solver feasibility, model output quality and factual validation, and whether external reports render/export successfully. These remain separate verification tasks.

## 12. WP2 readiness recommendation

| WP2 area | Readiness once WP1 is corrected |
|---|---|
| KPI extraction and mathematical correctness | Trace the advanced and legacy consumers from the corrected column/derived field map. Carry status case, missing dates and denominator rules into WP2 as explicit test cases. |
| Statistical analysis | Use the real post-deduplication status cohorts and dates. Keep imputed values, comparison groups and incomplete populations visible. |
| Operations research | Use the pinned optimizer entry point through the report generator. Reconcile cost basis and input eligibility before attributing an objective or claiming operational feasibility. |
| Financial opportunity validation | Require consistently defined amount components, currency, comparable baselines and scope. Treat unsupported totals and fuel-derived savings as conditional until validated. |
| AI pipeline and report methodology | Audit the separately sourced legacy and newer report paths, payloads, report state and data provenance. Assess actual narrative and deterministic report outputs for each qualifying type. |

The review stops at the WP1 gate. After the blocking documentation corrections pass a recheck, owner approval is required to begin WP2.

**CONDITIONAL PASS — CORRECTIONS REQUIRED.**
