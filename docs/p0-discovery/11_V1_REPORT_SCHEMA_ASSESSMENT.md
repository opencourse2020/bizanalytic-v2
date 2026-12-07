# 11 · Report schema and renderer assessment

**Finding.** At least four incompatible response families coexist. “JSON” describes the encoding. It does not specify what a report can safely display. [Provider map](09_V1_AI_PIPELINE_ASSESSMENT.md) · [Prompt IDs](10_V1_PROMPT_CATALOG.md) · [Pinned sources](05_V1_ANALYTICS_CATALOG.md)

## OpenAI response definitions

Static AST inspection of L844,937,1062,1193 found four inline format definitions. Each requires only the top-level object key `summary_json`, requires every declared summary property and disallows additional properties there. The three specialist summary definitions compare equal. Their format names differ. None passes the commented `strict` flag. The review verifies supplied definitions only, without asserting provider acceptance.

| Contract | Required shape below summary_json | Optional and consumer behavior |
|---|---|---|
| L844–914, `freight_bi_dual_output` | `client` and `executive_summary` strings, `kpis` list of {metric string, value string or number, note string}, `data_quality` object with flags string list, `recommendations` and `key_insights` string lists | No declared optional properties here. No markdown or charts despite the format name. V505–514 places this in `report_route`. |
| L937–1040,1062–1169,1193–1300, `freight_bi_carriers`, `freight_bi_drivers`, `freight_bi_routes` | Same client, executive summary and KPI types. Required `next_step` with immediate, short_term and long_term string lists, `executive_dashboard_kpis` list of {kpi, target, current_best, current_worst} strings, and string lists for recommendations, predictive_trends, financial_impact and key_insights | No data_quality, charts or markdown allowed. P362–397 requests flags. A fully conforming object cannot carry the requested quality section. V551–562 decodes each separately for T/report_view.html:354–431,665–749,935–1042. |
| P220–274, separate `JSON_SCHEMA` | Top-level `markdown_report` string plus `summary_json` requiring client, KPIs, charts, data_quality.flags, recommendations. Charts have title, type and object config. | KPI note optional. Distinct from inline Lite despite reused name. T/report_template.html:80–139 expects this family. |
| P276–359, successive `text` assignments | First example contains date and participants. The later dual form requires markdown and summary, KPI note and chart config with **string** type, data and options. | Earlier assignment overwritten. Embedded JSON strings require further decoding. No call binding established for these standalone strict variants. |

L902–914 and parallel specialist endings return text. V505–562 and V606–621 later call `json.loads` and extract values using defaults. V610–611 asks for markdown the Lite definition cannot supply. T/report_template.html:172–182 performs additional parsing. A required string can still contain a fabricated financial claim. Lists have no observed guarantee of adequate evidence or complete horizons.

## Anthropic narrative versus stored facts

R104–161 requests strings and stringified booleans, while R243–311 and R421–484 request **13 named sections**, including nested lists. These are prose examples in both builders. They are not an enforced schema. The following groups account for all named sections. V2580–2596 copies scalars with empty defaults and stores the object. M979–997 derives lists with empty defaults. No formal optional/required distinction is enforced after parsing.

| Requested shape | Reader and effect |
|---|---|
| `money_headline_sub` string, `improvement_scenario` string | Full report explanation and projected score prose. The monetary number and score come from independent stored fields. Text can disagree. |
| `carriers_summary`, `carriers_detailed`, `drivers_summary`, `drivers_detailed`, `routes_summary`, `routes_detailed` strings | Summary cards and detail expansion in T/reports/full_report.html:203–225,286–340,400–421. Empty sections can silently disappear. |
| `top_actions` list of {title, detail, value} strings | Three actions illustrated. T/reports/health_check.html:143–158 and full_report.html:92–102 iterate returned content. No enforced count or financial reconciliation. |
| `carriers_insights`, `routes_insights` lists of {type, text} strings | Suggested type finding, warning or opportunity. No enum validation identified. No matching drivers_insights list requested. |
| `financial_impact` list of {value, description} strings, `week_actions` list of {text} | T/reports/full_report.html:482–506. Free-form money lacks currency, period and evidence identity. |

On successful parsing R595–606 and R720–731 append `_meta` with model string, input/output token counts and estimated USD. On decode failure only `raw_response` is returned. V2590–2596 can then persist zero usage and an essentially empty narrative. The report wrapper R1038–1045 describes a dictionary but R1114 returns a tuple of narrative, analysis and score. V2512 correctly unpacks the tuple. This is documentation drift, distinct from the broken legacy cleaning call.

## Additional shapes and verified boundary failures

- **Ad hoc and samples.** C40–104 returns decoded content or text. C195–211 returns a message. `bizanalytic/logiflex/utils/sample_report_data.json:1–105` uses reportMetadata, executiveSummary, diagnosticAnalysis, actionPlan and scenarioModeling. T/report.html:29–70 and T/sample_report.html expect `report.executive_summary.total_delay_cost`, `top_recommendation` and `visuals.delay_trend`, `ontime_trend`, `carrier_matrix`. V769–777 passes report_text directly. No adapter linking the camel-case sample, dual format and these structures was established.
- **Parse witness.** R565–592,690–717 takes only the first block, strips fences and replaces every apostrophe with a double quote. In an independent JSON decoder test a valid string containing `Fleet's costs` became invalid. A valid JSON array or scalar can also fail object metadata assignment. No shape, numerical grounding or completion check was found before persistence. Do not mutate punctuation to repair untrusted output.
- **Two representations.** V2494–2506 stores frame records serialized as JSON text in `*_statdata_json` and Python mappings in `*_stats_json`. V2649–2666 reads text back into frames for charts. The full report uses the mappings for cards. Different service and cost definitions can coexist on one screen. R787–810 builds a rate-ratio comparison but omits it from the return. V2458–2472 supplies separate odds-based prose.
- **Missing fields and sort order.** R853–857 produces `total_shipments`, full_report.html:306 reads `driver.shipments`. R923–947 produces `likely_deadhead_trips` in set iteration order, M1011–1014 returns the list unchanged and full_report.html:380–385 takes its first item as worst and reads `deadhead`. The lookup can be blank and the city need not be worst. No rendered-browser result is claimed.
- **Boolean and null semantics.** O724 serializes driver flags as strings. M1009 uses truthiness. In the [five-driver probe](reference-datasets/expected-results/isolated_v1_observations.json), one flagged driver becomes five truthy entries. O1018–1028 reports column presence as strings. V2570–2577 assigns several to fields including M644. Presence cannot establish completeness. R879–880,942–946 uses literal `"None"` in some numeric positions. F357–365 supplies explicit null drag, strength and scenario when empty, but V2543–2554 assumes mappings. A default to `{}` only handles an absent key. The empty-score input demonstrates the risk, without establishing reachability through every earlier stage.
- **Trust boundary.** T/reports/full_report.html:213,409,506 marks generated insights and week text safe. Lines 549–557 interpolate chart inputs into script. Cost-series interpolations at 553–554 are commented. T/report_template.html:80,172–173 and T/report_view.html:1059,1161–1164 contain further safe-rendering assumptions. Data labels and generated text are untrusted. No exploit or live access was attempted.

## Proposed acceptance tests

Require a versioned factual envelope separate from optional prose. Use typed finite values, null plus reason, true booleans, units, currency, interval, cohort, source version and fact/scenario IDs. Reject extra fields, embedded markup, unexpected entities, unsupported numbers, stale references and incorrect sign or period. Recompute totals and sort order without a model. Supply a deterministic report for missing or failed language output.

Later contract tests should cover the four response formats, missing nested keys, empty arrays, apostrophes, nonfinite values, refusal/truncation, a failed model component, an entirely absent score, a deliberately contradictory action value, driver-flag selection, city sorting and escaped chart labels. Only the static format comparison, JSON witness and isolated numeric cases ran in WP2. Provider acceptance, persistence and rendered regression remain pending.
