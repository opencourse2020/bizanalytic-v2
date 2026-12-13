# Freight report reference cases · version 1

Both cases are fictional shipper exports produced with seed **612026**. Names, rates, service assumptions, periods and locations were constructed for this demonstration. The outputs come from the actual P5A–P6B services using a local PostgreSQL test database, CBC and the disabled-provider P6A policy. Each case includes the input CSV, confirmed mapping and options, expected evidence summary, diagnostic document, advanced presentation and rendered PDF. [Generator](../../../tests/p6b_reference.py) · [End-to-end verification and export](../../../tests/test_p6b_references.py)

| Case | Inputs and validation | Evidence and decision |
|---|---|---|
| [A · incomplete](A/report.json) | 360 input records, January–March 2026. One missing shipment identifier is explicitly excluded. Of 359 accepted shipments, 269 have eligible charges. Optional geography, equipment, weight, delivery and charge components are incomplete. | USD 68,932 gross. No exact peers, eligible delivery pairs or separable fuel/accessorial values. No supported allocation. Two unquantified findings. An invoice or operational saving cannot be estimated. [Expected values](A/expected.json) · [PDF](A/report.pdf) |
| [B · commercial sample](B/report.json) | 1,080 accepted shipments, January–June 2026, six fictional carriers, 18 directed lanes. One USD −40 adjustment is excluded from gross. | USD 287,915 gross over 1,079 shipments. USD 26,975 fuel and USD 10,790 accessorial exposure. 1,023 of 1,080 shipments completed and 877 of 1,023 comparable deliveries were on time. Five month comparisons, seven screening method hits and 12 opportunity findings. [Expected values](B/expected.json) · [Sample PDF](B/report.pdf) |

Dataset B's conditional January 2027 offer compares ten shipments on one explicitly selected historical cohort. At the assumed service target, the verified optimum assigns five shipments to each carrier. The feasible baseline costs USD 2,301.2500 and the modeled allocation costs USD 2,201.2500. The USD 100.0000 difference applies to this case only. Transition costs are unknown and the register has no additive portfolio benefit. The four observed classifications are exposure, descriptive difference, conditional reduction and unquantified. The JSON configuration stores the selector for the cohort by its definition so the test can resolve the correct execution-specific key. [Scenario and confirmations](B/configuration.json)

## Input dictionary

Each row represents a shipment. Indexes in the confirmed column map are zero-based. Blank CSV cells are missing observations. Geography aliases and unit declarations are resolved by P5A. [Case A mapping](A/configuration.json) · [Case B mapping](B/configuration.json)

| CSV fields | Meaning and treatment |
|---|---|
| ShipmentID, Date_ship | Fictional shipment key and ISO shipment date. The date sets the analytical reporting month. |
| OriginCity, OriginState, Origin Country, DestinationCity, DestinationState, Destination Country | Directed endpoints. Exact lane eligibility requires sufficient country, city and region or postal information on both ends. |
| CarrierName, Mode, Load Type | Fictional carrier label, truckload mode and equipment category used in matching. |
| Distance_Miles, Distance Unit, LoadWeight_lbs, Weight Unit | Miles and pounds per shipment. B declares actual distance. A leaves these observations blank. |
| FreightCost_USD, Currency | Reported inclusive freight charge in USD. A blank leaves financial coverage partial. A negative charge is preserved as an adjustment. |
| Base Freight, Fuel Surcharge, AccessorialCharges | Separately identified components. B confirms disjoint components already included in the inclusive charge. Adding them to gross would double-count. |
| DeliveryStatus, PlannedDelivery_hrs, DeliveryTime_hrs | Recognized status and comparable promised/actual elapsed hours in B. In-transit shipments have no actual duration. A supplies no delivery clock. |

## Reproduction

From the backend worktree, use the locked environment, the project's local loopback PostgreSQL test configuration and the normal prerequisites for the regression suite. The reference tests use private temporary storage and create their own test records. They reuse the existing ingestion helpers and conditional scenario fixture. They pin the synthetic mapping confirmation to midnight UTC on 2026-12-12 and use repeatable test sequences because P5D uses source-bound identifiers for priority ties.

```powershell
uv run --locked --env-file .env pytest -q -s tests/test_p6b_references.py
```

On the numerical correction branch, export mode writes only revision-3 report documents to the sibling `p6b-numeric-candidate` directory. The harness verifies the inputs and expected evidence against this historical directory and reproduces its PDFs from the saved documents. The accepted F7 files stay here. To reproduce the separate candidates, run the following in the backend worktree. Timing measurements cover report creation including persistence and separate synchronous PDF rendering. They exclude the upstream pipeline.

```powershell
$env:P6B_EXPORT_REFERENCES = '1'
try {
    uv run --locked --env-file .env pytest -q -s tests/test_p6b_references.py
} finally {
    Remove-Item Env:P6B_EXPORT_REFERENCES
}
```

## Public sample consumption · public-sample-1

For P7A, the release candidate consists exclusively of [B/report.json](B/report.json) and [B/report.pdf](B/report.pdf) from this versioned directory. Bundle this reviewed pair as static assets when authorized. Do not accept a workspace, query a private report URL, or switch the public page to a live report. The source CSV, configuration and expected results are developer fixtures outside the public interface.

Validate the trusted asset version `public-sample-1`, `synthetic: true`, `version: report-1`, `pdf_version: pdf-1` and `kind: advanced`. Render the supplied `title`, `subtitle`, `scope` and ordered `sections`. Each section has a title and ordered entries. Render each entry's title and lines as text. Its optional `ref` is a page-local anchor. Link each citation's visible `label` to its supplied local `target`. Use no HTML from the asset and preserve the backend-provided order and financial qualifications.

The sample uses `interpretation_origin: fallback` and `interpretation_reason: disabled`. The synthetic marker and repeated PDF banner identify fictional provenance independently. Keep this marker visible. There are no customer, workspace, private map, execution, fingerprint or dataset version identifiers in the public package. New public versions require a newly reviewed JSON/PDF pair. A failed load should show the sample as unavailable.

## Supplementary owner approval

F11–F13 approve Numerical Presentation Standard revision 3 and the corrected Dataset B pair. The public release source is `docs/samples/p6b-v2/B/`. The original F7 artifacts are retained under `docs/samples/p6b-v1/B/` for historical verification. Both feature freezes remain active. Earlier review gates above are historical.
