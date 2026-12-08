"""Run the real P5B engine (apps.analytics.engine.analyze, read only) on synthetic shipments.

The Q3 records reproduce the ingestion prototype's ready version 2: 1,310 raw rows, 26 excluded,
1,284 accepted, 4 negative charges, 37 missing carriers, 112 ambiguous locations, 1,262 positive
distances, 1,251 positive weights and 1,201 recognized statuses. No delivery clock or load type
was mapped. A second, small run shows how screen-1 findings look. All values are synthetic.

Usage (from the project root): uv run python docs/design/tools/p5b_report/run_engine.py <out_dir>
"""

import os
import random
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_EVEN
from decimal import Decimal as D

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
import django  # noqa: E402

django.setup()
from apps.analytics.engine import analyze  # noqa: E402
from apps.analytics.evidence import encode, identity  # noqa: E402
from apps.analytics.registry import ENGINE, PARAMETERS, SCHEMA, VERSION  # noqa: E402
from apps.ingestion.mapping import DEFAULTS  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = random.Random(20260930)
cents = lambda x: D(x).quantize(D("0.01"), ROUND_HALF_EVEN)  # noqa: E731

LANES = [  # origin city, state, destination city, state, miles, weight of the lane in the mix
    ("Chicago", "IL", "Dallas", "TX", 925, 24),
    ("Chicago", "IL", "Memphis", "TN", 531, 14),
    ("Joliet", "IL", "Indianapolis", "IN", 203, 13),
    ("Gary", "IN", "Columbus", "OH", 312, 9),
    ("Chicago", "IL", "Atlanta", "GA", 716, 12),
    ("Chicago", "IL", "Minneapolis", "MN", 409, 11),
    ("Joliet", "IL", "St. Louis", "MO", 260, 9),
    ("Chicago", "IL", "Detroit", "MI", 283, 8),
]
CARRIERS = [
    ("Carrier A", 45, 1.00),
    ("Carrier B", 30, 1.07),
    ("Carrier C", 20, 0.97),
    ("Carrier D", 5, 1.12),
]
EXCLUDED = {
    118,
    119,
    402,
    403,
    977,
    978,
    1140,
    1141,
    1201,
    1202,
    233,
    234,
    560,
    561,  # duplicates (14)
    1288,
    1291,
    1299,
    1302,
    1305,
    1307,
    1308,
    1310,
    1311,  # outside period (9)
    655,
    656,
    940,
}  # required value blank (3)
assert len(EXCLUDED) == 26
SOURCE_ROWS = [n for n in range(2, 1312) if n not in EXCLUDED]
assert len(SOURCE_ROWS) == 1284

NEGATIVE = {5: "-85.00", 211: "-120.00", 618: "-42.50", 1044: "-310.00"}
spend_rows = [n for n in SOURCE_ROWS if n not in NEGATIVE]


def pick(pool, k, fixed=()):
    fixed = [n for n in fixed if n in pool]
    rest = rng.sample([n for n in pool if n not in fixed], k - len(fixed))
    return set(fixed) | set(rest)


NO_CARRIER = pick(spend_rows, 37, (4, 90, 91, 157, 342))
pool = [n for n in spend_rows]
NO_ORIGIN_REGION = pick(pool, 64, (6, 48, 49, 77, 130))
NO_DEST_REGION = pick([n for n in pool if n not in NO_ORIGIN_REGION], 48, (21, 96, 97, 310, 415))
ZERO_DISTANCE = {733, 734}
NO_DISTANCE = pick([n for n in spend_rows if n not in ZERO_DISTANCE], 16)
NO_WEIGHT = pick(spend_rows, 29)
UNRECOGNIZED = pick(SOURCE_ROWS, 83)
OTHER_STATUS = {}
for status, k in (
    ("in_transit", 24),
    ("pending", 9),
    ("cancelled", 6),
    ("returned", 4),
    ("failed", 3),
):
    for n in pick(
        [n for n in SOURCE_ROWS if n not in UNRECOGNIZED and n not in OTHER_STATUS and n != 4], k
    ):
        OTHER_STATUS[n] = status
OTHER_STATUS[4] = "in_transit"

SAMPLES = {  # the ingestion prototype's source preview rows 2-6
    2: (
        "Chicago",
        "IL",
        "Dallas",
        "TX",
        "Carrier A",
        "ltl",
        925,
        2140,
        "1312.40",
        "delivered",
        date(2026, 7, 1),
    ),
    3: (
        "Chicago",
        "IL",
        "Memphis",
        "TN",
        "Carrier B",
        "truckload",
        531,
        38500,
        "1744.00",
        "delivered",
        date(2026, 7, 1),
    ),
    4: (
        "Joliet",
        "IL",
        "Indianapolis",
        "IN",
        "",
        "ltl",
        203,
        860,
        "412.15",
        "in_transit",
        date(2026, 7, 2),
    ),
    5: (
        "Chicago",
        "IL",
        "Dallas",
        "TX",
        "Carrier A",
        "ltl",
        925,
        1975,
        "-85.00",
        "delivered",
        date(2026, 7, 2),
    ),
    6: (
        "Gary",
        "",
        "Columbus",
        "OH",
        "Carrier C",
        "ltl",
        312,
        1230,
        "598.90",
        "delivered",
        date(2026, 7, 3),
    ),
}


def weighted(items, w):
    return rng.choices(items, weights=w)[0]


def record(n, i):
    if n in SAMPLES:
        oc, os_, dc, ds, carrier, mode, miles, weight, cost, status, day = SAMPLES[n]
        reg = {"origin_region": os_ or None, "destination_region": ds}
        amount = D(cost)
    else:
        oc, os_, dc, ds, miles, _ = weighted(LANES, [lane[5] for lane in LANES])
        cname, _, factor = weighted(CARRIERS, [c[1] for c in CARRIERS])
        carrier = "" if n in NO_CARRIER else cname
        mode = "truckload" if rng.random() < 0.22 else "ltl"
        miles = miles + rng.randint(-12, 12)
        weight = rng.randint(28000, 42000) if mode == "truckload" else rng.randint(450, 4800)
        if mode == "truckload":
            base = 180 + miles * rng.uniform(2.55, 3.05)
        else:
            base = 95 + miles * 0.62 * (weight / 1000) ** 0.62 * rng.uniform(0.9, 1.12)
        amount = cents(base * factor)
        if n in NEGATIVE:
            amount = D(NEGATIVE[n])
        status = OTHER_STATUS.get(n, "delivered")
        day = date(2026, 7, 1) + timedelta(days=min(91, i * 92 // 1284))
        reg = {
            "origin_region": None if n in NO_ORIGIN_REGION else os_,
            "destination_region": None if n in NO_DEST_REGION else ds,
        }
    if n in UNRECOGNIZED:
        status = rng.choice([None, None, "unknown"])
    distance = None if n in NO_DISTANCE else D(0) if n in ZERO_DISTANCE else D(miles)
    return dict(
        source_row=n,
        shipment_date=day,
        carrier=carrier,
        mode=mode,
        currency="USD",
        origin_city=oc,
        origin_country="US",
        destination_city=dc,
        destination_country="US",
        **reg,
        total_freight_cost=amount,
        reported_freight_cost=amount,
        distance_mi=distance,
        weight_lb=None if n in NO_WEIGHT else D(weight),
        delivery_status=status,
    )


def context(raw, accepted, excluded, period_end, **extra):
    options = {
        **DEFAULTS,
        "currency": "USD",
        "period_start": "2026-07-01",
        "period_end": period_end,
        "charge_basis": "inclusive",
        "components_disjoint": False,
        "distance_basis": "actual",
        "delivery_clock": "none",
        "date_order": "mdy",
        "shipper_confirmed": True,
        **extra,
    }
    ctx = dict(
        workspace=7,
        dataset=12,
        version=31,
        number=2,
        sha256="5e1f" + "0" * 56 + "9a2c",
        schema="shipment-v1",
        mapping_hash=identity(options),
        options=options,
        raw=raw,
        accepted=accepted,
        excluded=excluded,
        engine=ENGINE,
        definitions=VERSION,
        evidence_schema=SCHEMA,
        parameters=PARAMETERS,
    )
    return {**ctx, "signature": identity(ctx)}


rows = [record(n, i) for i, n in enumerate(SOURCE_ROWS)]
q3 = analyze(rows, context(1310, 1284, 26, "2026-09-30"))
with open(os.path.join(OUT, "evidence_q3.json"), "w", encoding="utf-8") as f:
    f.write(encode(q3))

# Screening example: standard dedicated loads, so exact peer cohorts exist.
peer = []
for i in range(44):
    carrier = ["Carrier A", "Carrier B", "Carrier C"][i % 3]
    cost = cents(
        2640 * {"Carrier A": 1, "Carrier B": 1.04, "Carrier C": 0.99}[carrier]
        + rng.uniform(-60, 60)
    )
    if i == 17:
        cost = D("3485.00")
    if i == 31:
        cost = D("3120.00")
    peer.append(
        dict(
            source_row=i + 2,
            shipment_date=date(2026, 7, 1) + timedelta(days=i * 2),
            carrier=carrier,
            mode="truckload",
            load_type="dry_van",
            currency="USD",
            origin_city="Chicago",
            origin_region="IL",
            origin_country="US",
            destination_city="Dallas",
            destination_region="TX",
            destination_country="US",
            total_freight_cost=cost,
            reported_freight_cost=cost,
            distance_mi=D(925),
            weight_lb=D(40000),
            delivery_status="delivered",
        )
    )
screen = analyze(peer, context(44, 44, 0, "2026-09-30", components_disjoint=False))
with open(os.path.join(OUT, "evidence_screen.json"), "w", encoding="utf-8") as f:
    f.write(encode(screen))
print("ok", len(rows), len(peer))
