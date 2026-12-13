import subprocess
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import pulp
from django.conf import settings

from .inputs import NA, price

SOLVER = {
    "library": "PuLP",
    "version": pulp.__version__,
    "backend": "CBC",
    "cbc": "2.10.3",
    "threads": 1,
    "seed": 1,
    "gap": 0,
    "integer_tolerance": "0.000001",
    "cost_scale": 10000,
}


def build(case):
    model = pulp.LpProblem("allocation", pulp.LpMinimize)
    variables = {}
    costs = []
    for key, g in sorted(case["cohorts"].items()):
        local = []
        service = []
        for carrier, a in sorted(g["offers"].items()):
            upper = g["demand"]
            if a["capacity"] != NA:
                upper = min(upper, a["capacity"])
            if a["share"] != NA:
                upper = min(upper, a["share"] * g["demand"] // 10000)
            if not a["eligible"] or (
                g["qualification"] != NA and a["quality"] < g["qualification"]
            ):
                upper = 0
            lower = 0 if a["minimum"] == NA else a["minimum"]
            var = model.add_variable(f"x{len(variables)}", lower, upper, cat=pulp.LpInteger)
            variables[key, carrier] = var
            local.append(var)
            costs.append(price(a["cost"]) * var)
            if g["target"] != NA:
                service.append(a["quality"] * var)
        model += pulp.lpSum(local) == g["demand"]
        if service:
            model += pulp.lpSum(service) >= g["target"] * g["demand"]
    for c, cap in sorted(case["totals"].items()):
        if cap != NA:
            model += pulp.lpSum(x for (_, carrier), x in variables.items() if carrier == c) <= cap
    model += pulp.lpSum(costs)
    return model, variables


def read_solution(text, variables):
    header, *rows = text.splitlines()
    if header.startswith(("Infeasible", "Integer infeasible")):
        return "infeasible", {}, None
    if header.startswith("Stopped on time"):
        if "no integer solution" in header.lower():
            return "time_limit", {}, None
        outcome = "feasible"
    elif header.startswith("Optimal -"):
        outcome = "optimal"
    else:
        return "processing_failure", {}, None
    raw = {}
    for line in rows:
        parts = line.split()
        if len(parts) >= 3 and parts[1].startswith("x"):
            if parts[1] in raw:
                raise ValueError("Duplicate variable")
            raw[parts[1]] = Decimal(parts[2])
    return outcome, {k: raw[v.name] for k, v in variables.items()}, Decimal(header.split()[-1])


def solve(case, seconds):
    binary = Path(pulp.PULP_CBC_CMD.pulp_cbc_path).resolve()
    if not binary.is_file():
        return "solver_unavailable", {}, None
    model, variables = build(case)
    root = settings.PRIVATE_ROOT / "tmp"
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as folder:
        model.writeMPS(str(Path(folder) / "model.mps"))
        try:
            proc = subprocess.run(
                [
                    str(binary),
                    "model.mps",
                    "-threads",
                    "1",
                    "-randomSeed",
                    "1",
                    "-randomCbcSeed",
                    "1",
                    "-timeMode",
                    "elapsed",
                    "-seconds",
                    str(seconds),
                    "-ratioGap",
                    "0",
                    "-allowableGap",
                    "0",
                    "-solve",
                    "-printingOptions",
                    "all",
                    "-solution",
                    "answer.sol",
                    "-quit",
                ],
                cwd=folder,
                timeout=seconds + 2,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return "time_limit", {}, None
        except OSError:
            return "solver_unavailable", {}, None
        output = Path(folder) / "answer.sol"
        if proc.returncode or not output.exists():
            return "processing_failure", {}, None
        try:
            return read_solution(output.read_text(encoding="ascii"), variables)
        except (ArithmeticError, KeyError, IndexError, ValueError):
            return "processing_failure", {}, None
