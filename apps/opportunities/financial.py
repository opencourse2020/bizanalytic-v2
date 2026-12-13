from decimal import Decimal


def impact(difference, cost, case):
    if cost is not None:
        if (
            cost.get("currency") != case["currency"]
            or cost.get("period") != [case["start"], case["end"]]
            or not isinstance(cost.get("reference"), str)
            or not cost["reference"].strip()
            or cost.get("complete") is not True
            or not isinstance(cost.get("amount"), str)
        ):
            raise ValueError("Incompatible implementation costs")
        amount = Decimal(cost["amount"])
        if (
            not amount.is_finite()
            or amount < 0
            or amount.as_tuple().exponent < -6
            or amount >= 10**18
        ):
            raise ValueError("Invalid implementation cost")
        net = difference - amount
        if net > 0:
            return "conditional_net", net, net
        return "unquantified", None, net
    if difference > 0:
        return "conditional_reduction", difference, None
    return "unquantified", None, None


def matched(result):
    before, after = result["baseline"], result["optimized"]
    if not after["feasible"] or Decimal(before["cost"]) - Decimal(after["cost"]) != Decimal(
        result["difference"]
    ):
        raise ValueError("Invalid modeled evidence")
    for key, group in result["inputs"]["cohorts"].items():
        for side in (before, after):
            entries = side["cohorts"][key]["allocations"]
            if (
                set(entries) != set(group["offers"])
                or sum(a["shipments"] for a in entries.values()) != group["demand"]
            ):
                raise ValueError("Different modeled populations")


def allocations(reg, executions):
    if not executions:
        for code in ("OPP-03", "OPP-08"):
            reg.assessed(code, "not_applicable")
        return
    for pk, evidence in sorted(executions.items()):
        for index, result in enumerate(evidence.get("results", [])):
            case = result["inputs"]
            if (
                case["currency"] != reg.options["currency"]
                or case["basis"] != "inclusive"
                or case["unit"] != "shipments"
            ):
                raise ValueError("Incompatible model")
            period = [case["start"], case["end"]]
            ref = {"execution": pk, "signature": evidence["signature"], "index": index}
            cohort_ids = sorted(case["cohorts"])
            demand = sum(g["demand"] for g in case["cohorts"].values())
            coverage = {
                "modeled_shipments": demand,
                "cohorts": len(cohort_ids),
                "selected_historical": evidence["screening"]["selected_rows"],
                "accepted": reg.ctx["accepted"],
            }
            proof = result["outcome"]
            baseline = result["baseline"]
            values = dict(
                proof=proof,
                level=result["level"],
                baseline_feasible=baseline["feasible"],
                violations=baseline["violations"],
                baseline_cost=baseline["cost"],
                diagnostics=result["diagnostics"],
                difference=None,
                net=None,
            )
            reg.scenarios.append({"reference": ref, "assessment": values})
            common = dict(
                period=period,
                scenario=ref,
                coverage=coverage,
                assumptions=[
                    case["assumptions"],
                    result.get("base_assumptions", case["assumptions"]),
                ],
                limitations=evidence["limitations"],
            )
            if proof == "infeasible":
                reg.add("OPP-03", cohort_ids, values, cohort_ids, **common)
                continue
            if proof not in ("optimal", "feasible") or not result["verified"]:
                continue
            matched(result)
            diff = Decimal(result["difference"])
            values.update(
                difference=diff,
                optimized_cost=result["optimized"]["cost"],
                percent=result["percent"],
            )
            if not baseline["feasible"]:
                reg.add("OPP-03", cohort_ids, values, cohort_ids, **common)
                continue
            reg.assessed("OPP-03")
            cost = reg.pins["costs"].get(f"{evidence['signature']}:{index}")
            kind, amount, net = impact(diff, cost, case)
            values.update(
                implementation=cost,
                net=net,
                net_status="supported" if net is not None else "not_established",
            )
            strength = "strong" if result["level"] == 3 and proof == "optimal" else "moderate"
            if diff > 0:
                reg.add(
                    "OPP-03",
                    cohort_ids,
                    values,
                    cohort_ids,
                    kind=kind,
                    amount=amount,
                    strength=strength if amount else "limited",
                    **common,
                )
            for key, g in sorted(case["cohorts"].items()):
                a, b = (result[side]["cohorts"][key] for side in ("baseline", "optimized"))
                if a["modeled_bps"] is None or b["modeled_bps"] is None:
                    continue
                reg.assessed("OPP-08")
                delta = Decimal(b["modeled_bps"]) - Decimal(a["modeled_bps"])
                extra = sum(
                    Decimal(offer["cost"])
                    * (b["allocations"][c]["shipments"] - a["allocations"][c]["shipments"])
                    for c, offer in g["offers"].items()
                )
                if extra * delta > 0:
                    reg.add(
                        "OPP-08",
                        key,
                        {
                            "before_bps": a["modeled_bps"],
                            "after_bps": b["modeled_bps"],
                            "cost_change": extra,
                            "proof": proof,
                            "baseline_feasible": True,
                            "service_basis": g.get("service"),
                            "level": result["level"],
                        },
                        [key],
                        strength="moderate",
                        **{**common, "coverage": dict(coverage, cohort_demand=g["demand"])},
                    )
