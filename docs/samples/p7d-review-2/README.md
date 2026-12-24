# P7D Stage B synthetic review pair

Use Dataset A to examine partial coverage and empty lane comparisons. Use Dataset B to examine monthly comparisons and conditional allocation. The JSON in each directory is the input to its PDF. Both contain private-report presentation based on synthetic data.

| Dataset | Review files | Previous → revised | Evidence |
|---|---|---:|---|
| A | [JSON](A/report.json) · [PDF](A/report.pdf) | 24 → 22 pages | 359 of 360 source shipments accepted, 269 financially eligible, $68,932.00 gross. On-time performance unavailable. |
| B | [JSON](B/report.json) · [PDF](B/report.pdf) | 43 → 39 pages | 1,080 accepted, 1,079 financially eligible, $287,915.00 gross. $100.00 conditional modeled difference on ten hypothetical shipments. |

The [manifest](manifest.json) identifies the source revision, version pins, byte sizes and SHA-256 checksums. [Before-and-after pages](visual-review/) show the contents, Executive Assessment and appendix for both datasets. The [previous pair](../p7d-review-1/) retains the original visual review evidence.

## Reproduction

Use the source revision in the manifest, the locked environment and an isolated local PostgreSQL configuration. The following test regenerates both pairs in memory and compares all four files byte for byte.

```powershell
uv run --locked --env-file .env pytest -q tests/test_p6b_references.py -k 'reference_pipeline and 4'
```

To export into the candidate directory in a disposable checkout, set `$env:P7D_EXPORT_REFERENCES='1'` before that command. Remove the variable after export. Both the original reference inputs and independent expected values live under [p6b-v1](../p6b-v1/). Only the top-level `sample_version` differs between the archived and revised JSON objects.
