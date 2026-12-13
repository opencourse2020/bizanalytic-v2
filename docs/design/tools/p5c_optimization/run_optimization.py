"""Run the real P5C pipeline on synthetic history and scenario inputs (design tooling, read only).

The approved backend code does all the work: apps.analytics.engine.analyze checks the synthetic
history, apps.optimization.services.pin and inputs.cases validate the scenario, and
services.compute assembles optimization-1 evidence through screening.screen, engine.optimize and
the bundled CBC solver. Only the database read (ingestion.services.ready_shipments) is replaced
by an in-memory stand-in that returns the synthetic rows, so no database is needed. Nothing is
solved or assembled here. All names, rates, references and volumes are synthetic.

Usage (from the project root): uv run python docs/design/tools/p5c_optimization/run_optimization.py <out_dir>
"""

import os
import random
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_EVEN
from decimal import Decimal as D
from types import SimpleNamespace

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
import django  # noqa: E402

django.setup()
from apps.analytics.engine import analyze  # noqa: E402
from apps.analytics.evidence import encode, identity  # noqa: E402
from apps.analytics.registry import ENGINE, PARAMETERS, SCHEMA, VERSION  # noqa: E402
from apps.ingestion.mapping import DEFAULTS  # noqa: E402
from apps.ingestion.models import Shipment  # noqa: E402
from apps.optimization import services  # noqa: E402
from apps.optimization.inputs import cases, limits  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = random.Random(20270101)


def cents(x):
    return D(x).quantize(D("0.01"), ROUND_HALF_EVEN)


# Historical Q4 2026 shipments. Exact cohorts need identical lane, mode, equipment and magnitude.
COHORTS = [  # origin, region, destination, region, equipment, weight, miles, {carrier: (rows, mean)}
    (
        "Chicago",
        "IL",
        "Dallas",
        "TX",
        "dry_van",
        40000,
        925,
        {"Carrier A": (30, 2640), "Carrier B": (18, 2745), "Carrier C": (12, 2610)},
    ),
    (
        "Chicago",
        "IL",
        "Atlanta",
        "GA",
        "dry_van",
        38000,
        716,
        {"Carrier A": (22, 2080), "Carrier B": (14, 2010)},
    ),
    (
        "Joliet",
        "IL",
        "Indianapolis",
        "IN",
        "reefer",
        36000,
        203,
        {"Carrier B": (16, 910), "Carrier C": (10, 960)},
    ),
    ("Gary", "IN", "Columbus", "OH", "dry_van", 40000, 312, {"Carrier A": (18, 1180)}),
]

rows = []


def add(oc, orr, dc, dr, carrier, mode, load_type, weight, miles, cost):
    n = len(rows) + 2
    rows.append(
        dict(
            source_row=n,
            shipment_date=date(2026, 10, 1) + timedelta(days=(n * 7) % 92),
            carrier=carrier,
            mode=mode,
            load_type=load_type,
            currency="USD",
            origin_city=oc,
            origin_region=orr,
            origin_country="US",
            destination_city=dc,
            destination_region=dr,
            destination_country="US",
            total_freight_cost=cost,
            reported_freight_cost=cost,
            distance_mi=D(miles),
            weight_lb=D(weight),
            delivery_status="delivered",
        )
    )


for oc, orr, dc, dr, equipment, weight, miles, carriers in COHORTS:
    for carrier, (count, mean) in carriers.items():
        for _ in range(count):
            add(
                oc,
                orr,
                dc,
                dr,
                carrier,
                "truckload",
                equipment,
                weight,
                miles,
                cents(mean * rng.uniform(0.96, 1.04)),
            )
# LTL with varying weights: each weight is its own exact cohort, with one carrier label.
for i in range(12):
    add(
        "Chicago",
        "IL",
        "Memphis",
        "TN",
        ["Carrier A", "Carrier C"][i % 2],
        "ltl",
        "dry_van",
        900 + 175 * i,
        531,
        cents(95 + 531 * 0.62 * ((900 + 175 * i) / 1000) ** 0.62),
    )
# Rows that cannot join an exact cohort: no equipment, no carrier, or a lane without a region.
for i in range(9):
    add(
        "Chicago", "IL", "Dallas", "TX", "Carrier A", "truckload", None, 40000, 925, cents(2650 + i)
    )
for i in range(5):
    add("Chicago", "IL", "Atlanta", "GA", "", "truckload", "dry_van", 38000, 716, cents(2040 + i))
for i in range(4):
    add(
        "Joliet",
        "IL",
        "Indianapolis",
        None,
        "Carrier B",
        "truckload",
        "reefer",
        36000,
        203,
        cents(915 + i),
    )
ACCEPTED = len(rows)

options = {
    **DEFAULTS,
    "currency": "USD",
    "period_start": "2026-10-01",
    "period_end": "2026-12-31",
    "charge_basis": "inclusive",
    "components_disjoint": False,
    "distance_basis": "actual",
    "delivery_clock": "none",
    "date_order": "mdy",
    "shipper_confirmed": True,
}
ctx = dict(
    workspace=7,
    dataset=12,
    version=34,
    number=3,
    sha256="7c0d" + "0" * 56 + "41be",
    schema="shipment-v1",
    mapping_hash=identity(options),
    options=options,
    raw=ACCEPTED,
    accepted=ACCEPTED,
    excluded=0,
    engine=ENGINE,
    definitions=VERSION,
    evidence_schema=SCHEMA,
    parameters=PARAMETERS,
)
ctx["signature"] = identity(ctx)
analysis = analyze(rows, ctx)  # the completed P5B analysis the scenarios pin
assert analysis["context"]["signature"] == ctx["signature"]
run = SimpleNamespace(pk=52, signature=ctx["signature"], context=ctx, actor_id=3, version_id=34)


class Rows:
    """In-memory stand-in for the ready_shipments queryset chain used by services.compute."""

    model = Shipment

    def filter(self, **_):
        return self

    def order_by(self, *_):
        return self

    def values(self, *fields):
        self.fields = fields
        return self

    def __getitem__(self, cut):
        return self

    def iterator(self, chunk_size=None):
        for r in rows:
            yield {f: r.get(f) for f in self.fields}


services.ready_shipments = lambda *a, **k: Rows()


def execute(name, payload):
    if payload:
        cases(payload, "USD", limits())  # the same validation submit() applies
    pins = services.pin(run, payload)
    s = SimpleNamespace(
        actor=None,
        workspace_id=7,
        analysis_id=run.pk,
        pins=pins,
        inputs=payload,
        signature=identity([pins, payload]),
    )
    evidence = services.compute(s, run)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(
            encode({"analysis": run.pk, "scenario_signature": s.signature, "evidence": evidence})
        )
    return evidence


screening = execute("evidence_screening.json", {})
keys = {}
for key, g in screening["screening"]["groups"].items():
    d = g["definition"]
    if len(g["carriers"]) > 1 or d["lane"][1][3] == "Columbus":
        keys[d["lane"][1][3]] = key
DAL, ATL, IND = keys["Dallas"], keys["Atlanta"], keys["Indianapolis"]


def offer(
    cost,
    source,
    reference,
    capacity,
    minimum,
    share,
    quality,
    baseline,
    effective="2026-12-15",
    expiry="2027-03-31",
):
    return dict(
        eligible=True,
        cost=cost,
        source=source,
        reference=reference,
        effective=effective,
        expiry=expiry,
        capacity=capacity,
        minimum=minimum,
        share=share,
        quality=quality,
        baseline=baseline,
    )


def scenario(dallas_target=9200, variations=()):
    return {
        "base": {
            "currency": "USD",
            "basis": "inclusive",
            "unit": "shipments",
            "start": "2027-01-01",
            "end": "2027-03-31",
            "assumptions": "Synthetic Q1 2027 plan. Demand from the synthetic shipping plan, not history. "
            "Transition and implementation costs are not included.",
            "provenance": "Synthetic procurement file RFQ-2027-Q1",
            "totals": {"Carrier A": 70, "Carrier B": 60, "Carrier C": 40, "Carrier E": 25},
            "cohorts": {
                DAL: {
                    "demand": 64,
                    "target": dallas_target,
                    "qualification": 8500,
                    "service": "on_time_bps",
                    "terms": "Same 2-day delivery promise, appointment clock",
                    "offers": {
                        "Carrier A": offer(
                            "2610.0000",
                            "quote",
                            "Synthetic quote A-27-114",
                            40,
                            "na",
                            6000,
                            9300,
                            34,
                        ),
                        "Carrier B": offer(
                            "2725.0000",
                            "contract",
                            "Synthetic contract B-2026-07, schedule 2",
                            30,
                            12,
                            "na",
                            9600,
                            18,
                            "2026-07-01",
                            "2027-06-30",
                        ),
                        "Carrier C": offer(
                            "2580.0000",
                            "quote",
                            "Synthetic quote C-27-031",
                            20,
                            "na",
                            "na",
                            8800,
                            12,
                        ),
                    },
                },
                ATL: {
                    "demand": 40,
                    "target": 9000,
                    "qualification": 8500,
                    "service": "on_time_bps",
                    "terms": "Same 2-day delivery promise, appointment clock",
                    "offers": {
                        "Carrier A": offer(
                            "2050.0000",
                            "quote",
                            "Synthetic quote A-27-115",
                            30,
                            "na",
                            "na",
                            9100,
                            24,
                        ),
                        "Carrier B": offer(
                            "1995.0000",
                            "contract",
                            "Synthetic contract B-2026-07, schedule 3",
                            20,
                            "na",
                            "na",
                            9400,
                            16,
                            "2026-07-01",
                            "2027-06-30",
                        ),
                        "Carrier E": offer(
                            "1960.0000",
                            "quote",
                            "Synthetic quote E-27-002 (new carrier)",
                            15,
                            "na",
                            "na",
                            9000,
                            0,
                        ),
                    },
                },
                IND: {
                    "demand": 28,
                    "target": "na",
                    "qualification": "na",
                    "service": "na",
                    "terms": "Next-day reefer, no service target declared",
                    "offers": {
                        "Carrier B": offer(
                            "905.0000",
                            "contract",
                            "Synthetic contract B-2026-07, schedule 5",
                            20,
                            8,
                            "na",
                            "na",
                            17,
                            "2026-07-01",
                            "2027-06-30",
                        ),
                        "Carrier C": offer(
                            "940.0000",
                            "quote",
                            "Synthetic quote C-27-032",
                            20,
                            "na",
                            "na",
                            "na",
                            11,
                        ),
                    },
                },
            },
        },
        "variations": list(variations),
    }


VARIATIONS = [
    {
        "cohort": DAL,
        "carrier": "Carrier C",
        "field": "cost",
        "value": "2700.0000",
        "assumption": "Hypothetical: Carrier C's Dallas rate rises to $2,700",
    },
    {
        "cohort": ATL,
        "carrier": "Carrier E",
        "field": "capacity",
        "value": 5,
        "assumption": "Hypothetical: Carrier E can take only 5 Atlanta loads",
    },
    {
        "cohort": "na",
        "carrier": "Carrier B",
        "field": "total",
        "value": 40,
        "assumption": "Hypothetical: Carrier B network capacity falls to 40 loads",
    },
    {
        "cohort": DAL,
        "carrier": "na",
        "field": "target",
        "value": 9440,
        "assumption": "Hypothetical: Dallas on-time target raised to 94.4%",
    },
]
optimal = execute("evidence_optimal.json", scenario(variations=VARIATIONS))
infeasible = execute("evidence_infeasible.json", scenario(dallas_target=9500))
print(
    "ok",
    ACCEPTED,
    screening["outcome"],
    optimal["outcome"],
    [r["outcome"] for r in optimal["results"]],
    infeasible["outcome"],
)
