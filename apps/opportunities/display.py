from django.http import Http404
from django.urls import reverse

from apps.reports.numbers import amount

from . import services


def exact_case(user, ws, generation, finding):

    ref = finding.get("scenario")

    if not ref:
        return None

    pinned = any(
        r["execution"] == ref["execution"] and r["signature"] == ref["signature"]
        for r in generation.pins["executions"]
    )

    if not pinned or ref != finding["references"]["scenario"]:
        raise Http404

    job = (
        services.available(user, ws, generation.analysis_id)
        .filter(
            pk=ref["execution"],
            scenario__signature=ref["signature"],
            evidence__input_reference=ref["signature"],
        )
        .defer(None)
        .first()
    )

    if job is None:
        return None

    index = ref["index"]

    if (
        job is None
        or type(index) is not int
        or not 0 <= index < len(job.evidence.get("results", []))
    ):
        raise Http404

    return dict(
        execution=job.pk,
        case_index=index,
        url=reverse(
            "optimization:detail",
            args=[ws, job.pk],
            query={"generation": generation.pk, "finding": finding["id"]},
            fragment=f"case-{index}",
        ),
        return_url=reverse("opportunities:finding", args=[ws, generation.pk, finding["id"]]),
        classification_label=finding["financial"]["classification"].replace("_", " ").capitalize(),
    )


def finding_labels(generation, item):

    currency = item["currency"]

    cov = item["coverage"]

    vals = item["values"]

    units = {
        "shipment_hhi": "index 0–1",
        "shipment_share": "fraction",
        "ceiling_bps": "bps",
        "on_time_rate": "fraction",
        "completion_rate": "fraction",
        "target_bps": "bps",
        "before_bps": "bps",
        "after_bps": "bps",
        "gap": "per_shipment",
        "net": "currency",
        "baseline_cost": "currency",
        "optimized_cost": "currency",
        "difference": "currency",
        "cost_change": "currency",
        "accessorial_charges": "currency",
        "late_count": "count",
        "peer_rows": "count",
        "unidentified": "count",
        "conflicts": "count",
        "percent": "percent",
    }

    measures = []

    for key, unit in units.items():
        if key in vals:
            measures.append(
                dict(
                    label=key.replace("_", " ").capitalize(),
                    display=amount(
                        vals[key], unit, currency if unit in ("currency", "per_shipment") else None
                    ),
                )
            )

    def add(label, value, unit=None, code=None):

        measures.append(dict(label=label, display=amount(value, unit, code)))

    for key in ("means", "counts", "status_counts", "observed", "missing"):
        for name, value in vals.get(key, {}).items():
            if key == "means":
                add(f"{name} · mean cost", value, "per_shipment", currency)

            else:
                add(f"{name} · {key.replace('_', ' ')}", value, "count")

    for key, unit in (
        ("cost_per_shipment", "per_shipment"),
        ("gross_charges", "currency"),
        ("shipment_count", "count"),
    ):
        if key not in vals:
            continue

        delta = vals[key]

        for side in ("before", "after", "absolute", "percent"):
            code = currency if unit != "count" and side != "percent" else None

            add(
                f"{key.replace('_', ' ')} · {side}",
                delta[side],
                "percent" if side == "percent" else unit,
                code,
            )

    for name, value in (vals.get("bridge") or {}).items():
        add(name.replace("_", " ").capitalize(), value, "currency", currency)

    ids = {f["id"]: f["title"] for f in generation.evidence["findings"]}

    return dict(
        amount_display=amount(item["financial"]["amount"], item["amount_basis"], currency),
        net_display=amount(item["financial"]["net"], currency=currency),
        classification_label=item["financial"]["classification"].replace("_", " ").capitalize(),
        coverage_display=(
            f"{cov['eligible']:,} eligible of {cov['accepted']:,} accepted"
            if "eligible" in cov
            else ", ".join(f"{k.replace('_', ' ')} {v:,}" for k, v in cov.items())
        ),
        value_rows=measures,
        overlap_rows={
            relation: [dict(id=i, title=ids[i]) for i in entries]
            for relation, entries in item["overlap"].items()
        },
    )
