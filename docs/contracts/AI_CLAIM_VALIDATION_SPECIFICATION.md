# Claim validation · claims-1

Owner-approved under P6A-C-FINAL. The backend controls observation values and management language. A provider chooses a focus and investigation lens from allowed options for eight sections. The opportunity and action focus preserves the first selected approved finding. Other section choices cannot cite unrelated entities or evidence. One reference can support both a topical section and the management summary.

## Validation sequence

1. Bound response bytes. Parse JSON with duplicate-key rejection. Require exactly the known version and eight sections.
2. Require exactly focus, lens and retain_limits in every section. Resolve focus against that section's generated enum, constrain the lens and require all qualifications. Reject arbitrary prose and extra fields, including numbers, claims, entity IDs, replacement units, dates, currencies or modified financial meanings.
3. Locally render each cited fact and its approved qualifications. Preserve strength as ordinal evidence, shipment-based concentration, baseline violations, case outcomes and conditional classifications. The provider cannot create aggregates, strengthen proof, assign fault or supply a new rate. Rejected output is discarded.
4. On disabled provider, budget overflow, timeout, refusal, transport error or invalid output, validate a deterministic plan using the same options. Cite the first eligible focus per section, retain approved order and generate local conditional explanations, suggested role, investigations and prerequisites. Missing measures prompt evidence collection. Infeasible baselines require correction. Zero and adverse comparisons cannot support positive reduction.

Structural checks bound permissible choices. Numerical integrity depends on approved source calculations and backend rendering. A valid focus can still be less relevant than another, and a templated hypothesis may be inappropriate for local operations. A human must assess commercial relevance, context sufficiency and actions before implementation. The [adversarial suite](../../tests/test_p6a_evaluation.py) tests these controls using synthetic data. It provides no independent qualitative certification.
