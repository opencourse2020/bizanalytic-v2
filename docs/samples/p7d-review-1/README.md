# P7D internal report candidates

Dataset A exercises incomplete analytical coverage. Dataset B supplies broader carrier, lane, monthly and optimization evidence. Both use the existing synthetic source generators and independent expected results in `docs/samples/p6b-v1`. Their interpretation is deterministic fallback. Each pair contains the same sealed report facts and presentation projection. The approved public adapter continues to use p6b-v2/B.

Generate these review artifacts from this backend feature revision with the locked environment and isolated local PostgreSQL.

```powershell
$env:P7D_EXPORT_REFERENCES='1'
uv run --locked --env-file .env pytest -q tests/test_p6b_references.py -k 'reference_pipeline and 4'
```

The source revision is recorded in the Stage A backend completion report. The manifest records exact artifact hashes and byte sizes. The tests independently reconcile accepted records, financial coverage, gross charges, on-time populations, optimization and opportunity classifications to the original reference expected files. They also verify JSON round-trip PDF byte identity, deterministic rendering, navigation, metadata and exclusion of private identities.

The candidates use report-1, revision 4, presentation-1 and pdf-2. They are internal review exports, pending Claude's combined presentation verification. Dataset A has 24 pages and Dataset B has 43 pages in the current renderer. Visual contact sheets were inspected for table alignment and clipping. Full accessibility auditing remains deferred. The report retains all selected qualifications and technical evidence, which contributes to length. Final hierarchy and responsive HTML require Stage B reconciliation.
