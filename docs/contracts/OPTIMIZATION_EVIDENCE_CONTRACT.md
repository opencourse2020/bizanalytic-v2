# Optimization evidence · optimization-1

Owner-approved under P5C-C-FINAL (D-042 and D-043). Resolve a completed workspace-owned Execution, its immutable Scenario inputs and the authorized linked analytical run. Only consume known versions. [Formulation](OPTIMIZATION_MODEL_SPECIFICATION.md) · [Inputs](OPTIMIZATION_SCENARIO_CONTRACT.md)

## Envelope

- Execution holds the attempt UUID, queue/start/finish times, state and safe failure. Scenario stores actor, workspace, analytical run, creation time, pins, inputs and signature. A screening request stores empty inputs. Each distinct confirmed configuration is a new immutable scenario version. The signature hashes [pins, inputs] with the P5B canonical encoder. A changed method, limit, review or input changes request identity.
- Evidence includes signature, input_reference, constraint_version, pins, outcome, level, screening and limitations. Resolve input_reference by Scenario signature. Pins hold the analytical context including source fingerprint, dataset/version/workspace, mapping and semantic options, engine and evidence versions, analytical PK, actor, confirmation, review references, solver settings and limits. Timestamps and attempt tokens stay outside the deterministic result. PostgreSQL rejects scenario updates, reassignment of executions and updates after completion.
- Decimal JSON strings preserve costs, means, shares and differences. Counts and basis points are integers where exact. Null represents an undefined or inapplicable measure. Compare values in business precision. Object order is immaterial.
- Screening covers all accepted records, historical_gross, financial_rows, eligible, excluded_rows and alternative_cohorts. Source exclusions remain in pins.context. For screening, groups maps each key to its peer definition, row count, carrier counts, observed gross, means and historical_gap. For a supported model, selected, selected_rows and excluded_cohorts describe historical coverage. Planning demand is independently supplied. Never extrapolate to omitted cohorts.

## Results

The results array starts with base, then variations in submitted order. Each result contains its own inputs, level, observed_labels, baseline, diagnostics, verified and outcome. Variations retain the change, rationale and base assumptions. The model version resolves all constraints. A verified candidate adds optimized, changes, comparison, difference and percent. Changes are candidate shipments minus baseline by cohort and carrier. Both allocation evaluations include exact cost, feasible, violations, network use and slack, cohort demand residual, modeled service in basis points and aggregate slack in basis-point shipments, plus shipments, share and local capacity/minimum/share slack per offer. Negative baseline slack indicates a breach.

| Outcome or error | Meaning |
|---|---|
| screening / insufficient_evidence | Descriptive alternatives only, or insufficient comparable evidence. No allocation follows from history alone. |
| optimal | CBC reported optimality and independent feasibility and objective checks passed. |
| feasible | Time-limited incumbent independently validated. Optimality remains unproven. |
| infeasible | A necessary condition failed or CBC established infeasibility. Review joint constraints. |
| time_limit | No validated incumbent within the budget. No cost difference. |
| invalid_inputs / unsupported_size | Correct the request before queueing. Invalid worker inputs fail safely. |
| solver_unavailable / processing_failure | Binary unavailable or execution/verification failed. Retry the request. A technical failure invalidates publication of the whole batch. |
| authorization_changed / queue_unavailable | Access or pinned inputs changed, or broker publication failed. Recheck authorization before retry. |

The signed cost comparison is conditional on supplied rates and demand. Keep unknown implementation costs unknown. Never report a conditional difference as realized savings. With comparison infeasible_baseline, show baseline violations prominently and withhold equivalent feasible savings claims. Sensitivities are deterministic alternatives without probabilities or shadow prices.

P5D should retain the run ID, version, scope, feasibility, proof status, readiness, signed difference and limitations. P6 must enforce authorization and entitlements and pass only approved aggregates and references. Omit raw labels, provenance text, assumptions containing sensitive data, fingerprints and actor IDs from external interpretations. Historical gross and modeled costs have separate periods and populations.
