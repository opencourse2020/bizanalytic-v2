# V1 data contract and ingestion assessment

The [data dictionary](catalogs/data_dictionary.csv) captures the observed shipment fields and reference enrichment. The first line of each tracked freight sample was inspected, with no sample rows reproduced. Paths are under `bizanalytic/static/assets/sample/`.

| Input surface | Observed contract |
|---|---|
| `freight_routes_sample.csv` | Extended shipment fields including dates, mode, invoice/payment timestamps, charge components and currency; uses `OrigineZIP` |
| `freight_routes_sample_2001.csv` | Twelve columns, including shorter `Distance_`, `Delivery_hrs`, `FuelCost` and `FreightCost` |
| `process_data.py:15` | Separate cleaner has twelve expected columns including `Date`; checks exact names, aliases and fuzzy matches |
| `pre_process_datafile.py:322` and `:917` | Extended validator and actual advanced read path. CSV and XLS/XLSX branches exist; runtime Excel engines and workbook layout are unverified. Validator results and fixed dates are calculated but the path proceeds with the original columns and date series. |
| `models.py:517`, `:571` | Shipment rows and newer report-level file and structured report storage coexist. |
| `report_generator.py:1024` | Analytical inputs feed report generation. Provider payload schema and output validation are WP2. |

Evidence paths without a directory in this table are under `bizanalytic/logiflex/` or its `utils/` directory. No tracked workbook was found by the extension inventory. Cities and states are normalized against database references, and diesel price is added. The advanced validator writes CSV output using a path based on the original filename, including for Excel uploads. Upload preservation and reprocessing therefore need explicit validation.

`utils/local_analytics.py:21` onward normalizes status, keeps the first row for a duplicate shipment ID, imputes numeric means after coercion and fills missing date by mode. It treats delivered and delayed as the analytical cohort and splits in-transit and unknown. Unsupported statuses and incomplete numeric records can be obscured. Invalid dates, currencies, negative amounts, zero miles, bad weights, outlier treatment and geography ambiguity need tests or confirmed policies. Analytics computes costs per distance, load weight and duration, with no guard visible in `calculate_kpis` for zero denominators. The same file normalizes to lowercase statuses while some KPI comparisons use title-case `Delivered`.

Data evidence leaves these semantics open: source grain, shipment ID scope, actual versus planned distance and time, freight charge inclusions, base-rate units, invoice currency, fuel volume, actual revenue, carrier identity and how completion relates to timeliness. The proposed response is in the [draft V2 contract](proposals/PROPOSED_V2_DATA_CONTRACT.md).
