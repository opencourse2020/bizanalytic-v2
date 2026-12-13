# Numerical presentation standard

P6B-C-NUMERIC defines the English report display for presentation revision 3. The backend formats each typed value when assembling a new diagnostic or advanced document. The saved report-1 strings supply the web view, PDF renderer and synthetic sample. This revision retains the existing schema.

## Values and units

| Evidence unit or purpose | Customer-facing label |
|---|---|
| Currency total or observed cost per shipment | Use the dataset currency's minor units. USD displays as `$287,915.00`. CAD, AUD and other supported non-USD currencies use the explicit code, e.g. `CAD 287,915.00`. JPY has zero minor-unit digits. The report subtitle also identifies the currency. |
| Cost per exposure | Two decimals per mile, pallet or cubic foot. Four per pound, e.g. `$0.2668/lb`. Keep the denominator on the label. |
| Contractual unit rate | Up to four meaningful decimals with the rate basis, e.g. `$210.125 per shipment`. |
| Fractional share, coverage or rate | Multiply the underlying fraction by 100 for display and show two decimals plus %. Round each group independently. |
| Already-percent or relative percent change | Two decimals plus %. The existing monthly `percent` field is already on the 0–100 percentage scale. |
| Absolute change between rates | Take the recorded signed difference of the unrounded fractions. Scale by 100 and display signed percentage points. |
| Basis points | Divide by 100 for a two-decimal percentage. Applies to service, qualification and opportunity thresholds. |
| Shipment HHI or statistical coefficient | Four decimals. Shipment HHI retains its 0–1 index scale and shipment basis. |
| Counts and coverage populations | Exact integers with thousands separators. Use the supplied eligible and accepted populations. HHI ratio operands are squared-count terms. |
| Physical quantities and elapsed time | Up to two decimals. Keep miles, pounds, cubic feet, pallets, hours or days as applicable. Show the actual numerator and denominator units of weighted unit costs and durations. |
| Boolean or unavailable | Display Yes/No beside the feasibility or verification label. Preserve a source's unavailable, insufficient evidence, no-model or not-applicable status. |

Use exact integers, Decimal or decimal strings, including scientific notation. The authoritative implementation applies Decimal `ROUND_HALF_EVEN` in its own precision context. Negative money uses a leading minus, e.g. `−$40.00`. A nonzero value below display resolution shows its direction and a strict magnitude bound, e.g. `negative, magnitude <$0.01`. Signed zero displays as zero. Financial totals, rankings, feasibility and decisions use precise evidence. [Formatter](../../apps/reports/numbers.py)

## Evidence and consumer contract

| Concept | Source and use |
|---|---|
| Raw value, unit and currency | The pinned analytical, optimization, opportunity or interpretation source stores the exact number and its meaning. Financial currency comes from the authorized report scope or typed record. Preserve the original decimal string when transporting raw data. |
| Display value | The report's ordered sections, titles, entry lines and scope already contain the complete labels. Render them as escaped text, including signs, qualifiers and currency. |
| Coverage | Preserve counts and denominators alongside rates. Interpret the coverage of a measure separately from its value. |
| Missing-value status | Consume the existing status and qualification. Keep zero, no inputs and a verified negative adjustment distinct. |
| Chart data | A future authorized structured projection must carry raw value, unit, currency, coverage and status separately from the backend display label. Do not derive a chart series or run calculations by parsing a report string. |

The correction introduces no public raw-data fields. Technical inspection continues through the authorized pinned evidence sources. Claude's templates and the PDF renderer consume the same saved labels. Existing snapshots with revision 2 or an earlier signature without a presentation pin retain their original labels and PDF input. New report identities include presentation revision 3. Public distribution remains pinned to the F7 pair until the owner accepts a replacement. [Generation contract](REPORT_GENERATION_CONTRACT.md)

## Supplementary owner approval

F11–F13 approve Numerical Presentation Standard revision 3 and the corrected Dataset B pair. The public release source is `docs/samples/p6b-v2/B/`. The original F7 artifacts are retained under `docs/samples/p6b-v1/B/` for historical verification. Both feature freezes remain active. Earlier review gates above are historical.
