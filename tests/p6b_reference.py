"""Fictional reference inputs. Never read a user file or accept a workspace identifier."""

import csv
import random
from io import StringIO

from apps.analytics.evidence import encode

from .p5a_fixtures import FREIGHT
from .test_p5c_math import scenario

SEED = 612026
CARRIERS = ("Aster Ridge", "Birch Arc", "Copper Kite", "Dawn Relay", "Elm Passage", "Fjord Vale")
PLACES = ("Alder Crossing", "Beryl Quay", "Copper Reach", "Dawn Point", "Elm Summit", "Flint Bay")
HEADERS = next(csv.reader([FREIGHT.decode().splitlines()[0]]))[:22] + ["Load Type"]


def reference(case):
    rng = random.Random(SEED)
    out = StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADERS)
    for i in range(360 if case == "A" else 1080):
        month = i // (120 if case == "A" else 180) + 1
        lane = i % 18
        start = lane % 6
        end = (start + 1 + lane // 6) % 6
        carrier = (i // 18 + start) % 6
        cost = 180 + 4 * lane + 8 * carrier + 7 * month + rng.randrange(15)
        if case == "B" and i in (80, 401, 822):
            cost += 420
        row = [
            f"SYN-{case}-{i:04}",
            f"2026-{month:02}-{i % 27 + 1:02}",
            PLACES[start],
            "AA",
            "US",
            PLACES[end],
            "BB",
            "US",
            CARRIERS[carrier],
            "FTL",
            90 + lane,
            "mi",
            1000,
            "lb",
            cost,
            cost - 35,
            25,
            10,
            "in transit" if i % 19 == 0 else "delivered",
            24,
            "" if i % 19 == 0 else (27 if i % 7 == 0 else 23),
            "USD",
            "Dry",
        ]
        if case == "A":
            row[3:5] = ["", ""]
            row[8] = CARRIERS[0]
            row[10:14] = [""] * 4
            row[14] = "" if i % 4 == 0 else cost
            row[15:21] = [""] * 6
            row[-1] = ""
            if i == 359:
                row[0] = ""
        elif i == 1:
            row[14:18] = [-40, "", "", ""]
        writer.writerow(row)
    return out.getvalue().encode()


def plan(groups):
    # Group keys incorporate private execution context. Pick by business definition.
    key = min(groups, key=lambda k: encode(groups[k]["definition"]))
    names = sorted(groups[key]["carriers"])[:2]
    payload = scenario(key)
    base = payload["base"]
    cohort = base["cohorts"][key]
    cheap, incumbent = (cohort["offers"][k] for k in ("A", "B"))
    cheap["cost"], incumbent["cost"] = "210.1250", "230.1250"
    cohort["offers"] = dict(zip(names, (cheap, incumbent), strict=True))
    base["totals"] = {names[0]: 10, names[1]: "na"}
    base["assumptions"] = (
        "Ten hypothetical shipments. Written fictional offers apply for January 2027 only. Switching costs unknown."
    )
    return payload
