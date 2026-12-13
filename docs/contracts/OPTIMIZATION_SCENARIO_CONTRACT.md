# Scenario inputs · scenario-1

Owner-approved under P5C-C-FINAL (D-042 and D-043). The [model](OPTIMIZATION_MODEL_SPECIFICATION.md) consumes a completed authorized evidence-1 analysis with metrics-1 and a READY shipment-v1 version. The worker rereads every authorized accepted observation via ready_shipments. It reuses the P5B observation and exact peer predicates. A stable key hashes the analytical signature and exact peer tuple. Direction, mode, equipment, commodity, positive weight, distance, volume, pallets, rate type and basis remain distinct. Require eligible inclusive cost, identified carrier, strict lane and compatible distance semantics. Missing optional fields do not prove commercial equivalence.

Evaluate exact peer matching coverage during the pilot. The resource limits below are provisional.

## Readiness

1. Screening requires multiple observed carrier labels in at least one exact cohort. Show counts, means and their range. A single-label class remains selectable with separately supplied alternatives. No historical alternatives gives insufficient evidence for historical screening. Missing selected keys stop optimization.
2. Conditional modeling is the normal self-service capability and requires an explicit owner confirmation after reviewing valid inputs. Each offered label needs its own eligibility declaration and comparable cost evidence, including a previously unseen carrier. The owner confirms operational comparability and documents hypothetical relaxations. Historical volume, minimum cost and similar names cannot establish current terms.
3. Independent operational support requires a trusted server-side OPTIMIZATION_REVIEWS entry keyed by review_key = SHA-256 of compact key-sorted JSON [model version, input version, analysis PK, analytical signature, complete payload]. It must contain nonempty reviewer, rates, eligibility, capacity, service and commitments references. An independent reviewer must check those records and all applicable terms outside the application before an operator provisions the entry. No owner form writes this register. The default register is empty. Hypothetical base rates exclude this level. Variations always remain conditional. Validation of inputs does not establish mathematical feasibility or realized results.

## JSON request

Use the [synthetic tests](../../tests/test_p5c_math.py) as worked inputs. Replace COHORT_KEY with the exact key returned by screening. All fields are required. Use literal "na" only for explicitly inapplicable constraints. Null, missing fields, unexpected fields and duplicate JSON keys are rejected.

```json
{
  "base": {
    "currency": "USD", "basis": "inclusive", "unit": "shipments",
    "start": "2027-01-01", "end": "2027-01-31",
    "assumptions": "Synthetic example. No minimum commitments or carrier share limits.",
    "provenance": "Synthetic procurement record S1",
    "totals": {"A": 10, "B": 10},
    "cohorts": {
      "COHORT_KEY": {
        "demand": 10, "target": 9000, "qualification": 8000,
        "service": "on_time_bps", "terms": "Same delivery deadline and clock",
        "offers": {
          "A": {"eligible": true, "cost": "10.1234", "source": "quote", "reference": "Synthetic A terms and lane eligibility", "effective": "2026-12-01", "expiry": "2027-03-01", "capacity": 10, "minimum": "na", "share": "na", "quality": 8000, "baseline": 0},
          "B": {"eligible": true, "cost": "20.1234", "source": "quote", "reference": "Synthetic B terms and lane eligibility", "effective": "2026-12-01", "expiry": "2027-03-01", "capacity": 10, "minimum": "na", "share": "na", "quality": 10000, "baseline": 10}
        }
      }
    }
  },
  "variations": [{"cohort": "COHORT_KEY", "carrier": "A", "field": "capacity", "value": 2, "assumption": "Hypothetical reduced availability"}]
}
```

- All offers inherit the common currency, period, units and inclusive scope. Dates are ISO calendar dates, inclusive. Each quote, contract or hypothesis must cover the whole plan. Costs use nonnegative decimal strings with up to six integer and four fractional digits. Use exact carrier labels consistently across cohorts. Reference the applicable rate, scope and eligibility records. No automatic tariff reconciliation occurs.
- Counts are integers from 0 through 100,000. Baselines must cover each demand exactly, even when other constraints fail. Explicit na is allowed for total or local capacity, minimum, share, target and qualification. Use 0–10,000 integer basis points for share and service. With service na, target, qualification and quality must all be na. Otherwise supply quality for every offer.
- Each independent variation changes one field from base. Use cost, capacity or share with both keys, total with cohort na, or target with carrier na. Document the assumption. Cost changes become hypotheses. Use [] for no sensitivities.
- OPTIMIZATION_LIMITS can lower the ceilings of 30 cohorts, 200 alternatives, 200 variables, 4 variations and 5 seconds per solve. Keys are cohorts, alternatives, variables, variations and seconds. At most 200,000 characters of canonical JSON and 100,000 total shipments. Oversized cases require an explicitly smaller scope.
