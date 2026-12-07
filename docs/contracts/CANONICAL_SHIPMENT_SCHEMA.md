# Canonical shipment schema · approved shipment-v1

The owner approved this schema, its currencies and canonical units under P5A-C-FINAL (D-033).

## Intake and scope

One verified workspace, one source file, one selected visible XLSX worksheet or CSV, one header row, and one record per shipment. Confirm the source label, shipper-paid perspective, start and end of the shipment-date reporting period, one supported currency, and transport mode by row or file default. Once a version is finalized, other versions of that dataset must use the same currency. Upload another dataset for a different currency. Initial supported codes include USD, CAD, EUR, GBP, MXN, AUD, NZD, CHF, JPY, CNY and INR. No FX conversion occurs.

Required observations are identified below. Missing optional values reduce applicable coverage. String fields use an empty string when unavailable and nullable typed fields use SQL NULL. Validation counts unmapped, null, blank, present and formula/error cells separately. Present values can still be invalid. The original file, sheet, row and mapping resolve the source evidence. Identifier and postal columns should be exported as text if leading zeros matter.

| Field or field group | Type, requirement and meaning | Example source aliases |
|---|---|---|
| `shipment_id` | Required string, ≤160 chars. Trim outer whitespace, preserve case, and require uniqueness per version. | ShipmentID, Shipment ID, Load ID |
| `shipment_date` | Required ISO date or confirmed slash-date order. Must fall in the declared period. Represents shipment date. | Date, Date_ship, Ship Date |
| `customer_reference` | Optional normalized source label. | Customer Reference |
| `origin_city`, `destination_city` | Required, directional city labels. No geocoding or reverse-lane inference. | OriginCity, DestinationCity |
| `origin_*`, `destination_*` region, postal, country | Optional normalized labels. Country is a two-letter code supplied by the source. Lane coverage requires a country and either region or postal code at both ends. | Origin State, Destination Zip, Origin Country |
| `carrier`, `mode` | Optional carrier. Required recognized mode or confirmed file default. Mode categories include truckload, LTL, parcel, air, ocean, rail, intermodal and other road. Case and whitespace normalization do not establish legal carrier identity. | CarrierName, Shipment Mode |
| `distance_mi` | Decimal miles, optionally converted from kilometers. Per-mile eligibility needs positive distance and confirmation of actual or planned basis. | Distance_Miles, Miles |
| `weight_lb`, `volume_ft3` | Decimals in pounds and cubic feet. Convert confirmed kg or m³ units. Per-weight eligibility needs positive weight. | LoadWeight_lbs, Load Volume |
| `pallet_count`, `load_type`, `commodity` | Optional nonnegative integer and normalized labels. | Pallets, Equipment Type, Commodity Type |
| `reported_freight_cost` | Optional decimal. The amount shown in the source on its declared basis. | FreightCost_USD, Freight Cost, Actual Charge |
| `total_freight_cost` | Optional decimal populated from a confirmed inclusive reported amount. | Derived by copying the reported amount only when confirmed |
| `base_freight_cost`, `fuel_surcharge`, `carrier_fuel_expense`, `accessorial_cost`, `other_surcharge` | Optional separate decimals. Carrier fuel expense is outside shipper fuel-surcharge exposure. | Linehaul Charge, FSC, FuelCost_USD, AccessorialCharges |
| `currency` | Confirmed uppercase code on every accepted row. A mapped or monetary code inconsistent with the declaration blocks finalization. | Currency |
| `rate_type`, `contract_rate`, `contract_rate_basis` | Optional label, decimal rate, and per shipment, mile, km, lb or kg basis. Comparison still needs a compatible actual charge and rate terms. | Rate Type, Contract Rate, Rate Basis |
| `planned_delivery_date`, `actual_delivery_date` | Optional calendar dates. Compare only under a confirmed calendar-date promise. | Promised Delivery Date, Delivered Date |
| `planned_delivery_at`, `actual_delivery_at` | Optional ISO timestamps with numeric offset or Z. PostgreSQL stores an aware instant. | Promised Delivery Timestamp, Delivered Timestamp |
| `planned_delivery_hours`, `actual_delivery_hours` | Optional nonnegative decimal hours from the same confirmed starting event. | PlannedDelivery_hrs, DeliveryTime_hrs |
| `delivery_status` | Optional recognized source status. Completion and timeliness have separate evidence. | DeliveryStatus |
| `invoice_date`, `payment_date` | Optional accounting dates. They do not replace shipment date for the declared period. | Invoice Date, Payment Date |
| `source_row`, `source_labels` | Physical starting CSV line or XLSX row. JSON retains safe-length source labels and confirmed original per-row units. | Source provenance |

Decimals persist at six places. Input permits dot or comma decimal conventions with the matching grouping separator, supported currency markers and accounting parentheses. Dollar and yen symbols use the confirmed compatible currency. No missing value is imputed. Negative financial values and explicit zero are preserved and flagged. Negative adjustments remain preserved and excluded from gross charge metrics. P5B must disclose them separately and distinguish gross observed charges from net expenditure. Zero distances and weights are excluded from denominators.

## Financial confirmation

- **Inclusive** copies the reported amount to `total_freight_cost`. Components are never added to that amount.
- **Excludes** records the specified absent fuel, accessorial or other surcharge buckets. The source amount remains available in `reported_freight_cost`, and all-in spend stays unavailable.
- **Unknown** retains the reported amount without all-in eligibility. **Components only** uses distinct mapped amounts without a reported total.
- Never reconstruct a total from components in P5A. Require confirmation of distinct surcharge categories before component exposure. `FuelCost_USD` suggests both fuel fields without choosing a meaning. Header names containing currency or measurement units do not confirm those values.
- Contract comparison needs the confirmed base or all-in charge scope and a compatible rate basis and exposures. Its P5A status is structural only until downstream equivalence and commercial terms are verified.
