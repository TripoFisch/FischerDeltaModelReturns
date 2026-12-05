"""Score every fixed isolation case and its exact previously executed controls."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .run import sha, write

FRACTIONS = ("current_outside_gate", "coast_current", "delta_current", "san_pablo_current", "san_pablo_ever",
             "suisun_carquinez_current", "suisun_carquinez_ever", "ever_exited", "ever_returned")
LEDGER = ("in_water", "canal_in_water", "canal_exported", "network_to_sea", "mesh_to_sea", "exported",
          "diverted", "lost_at_join", "unsupported_at_join")


def checked_metrics(rows, start):
    if [r["hours"] for r in rows] != list(range(1, 337)):
        raise ValueError("All336 exact hourly rows are required")
    values = []
    for r in rows:
        if r["t"] != start+r["hours"]*3600 or r["released"] != 4096:
            raise ValueError("Release or clock changed")
        if not all(np.isfinite(r[k]) and r[k] >= 0 for k in LEDGER):
            raise ValueError("Invalid mass ledger")
        if abs(sum(r[k] for k in LEDGER)-4096) > 1e-6 or abs(r["accounted"]-4096) > 1e-6:
            raise ValueError("Mass accounting fails")
        if r["lost_at_join"] or r["unsupported_at_join"]:
            raise ValueError("Incomplete joins")
        bay, coast = r["meshes"]
        g = r["golden_gate"]
        if g["sample_s"] != 300 or not 0 <= g["ever_returned"] <= g["ever_exited"] <= 4096:
            raise ValueError("Fate sampling/order differs")
        for mesh in (bay, coast):
            if not 0 <= mesh["inside_mouth"] <= mesh["in_water"] <= 4096:
                raise ValueError("Invalid mesh inventory")
        item = {"current_outside_gate": (bay["in_water"]-bay["inside_mouth"]+coast["in_water"])/4096,
                "coast_current": coast["in_water"]/4096, "delta_current": r["networks"][0]["in_water"]/4096}
        for place in ("san_pablo", "suisun_carquinez"):
            item[place+"_current"] = g["now_"+place]/4096
            item[place+"_ever"] = g["ever_"+place]/4096
        item.update({key: g[key]/4096 for key in ("ever_exited", "ever_returned")})
        if any(not 0 <= item[key] <= 1 for key in FRACTIONS):
            raise ValueError("Invalid fraction")
        item.update({"bay_handed_mass": bay["handed_on"], "coast_handed_mass": coast["handed_on"],
                     "network_handed_mass": r["networks"][0]["handed_on"]})
        values.append(item)
    return values


def difference(left, right):
    d = np.asarray(left)-np.asarray(right)
    return {"time_mean_absolute": float(np.mean(abs(d))), "maximum_absolute": float(np.max(abs(d))),
            "mean_signed": float(np.mean(d)), "panels_signed": {str(h): float(d[h-1]) for h in (72, 168, 336)}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("run", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    run = json.loads((args.run/"execution.json").read_text())
    if run.get("success") is not True or len(run["cases"]) != 4:
        raise ValueError("Complete four-case execution required")
    previous = {}
    for prefix in ("eval-i2", "eval-i2-convergence"):
        specs, folder = args.root/(prefix+"-specs"), args.root/(prefix+"-runs")
        receipt = json.loads((specs/"receipt.json").read_text())
        execution = json.loads((folder/"execution.json").read_text())
        if execution.get("success") is not True or execution["spec_receipt_sha256"] != sha(specs/"receipt.json"):
            raise ValueError("Prior full execution identity failed")
        if execution["binary_sha256"] != "205039f3e1d73fb657854bdb6260e3a35b538b365509bd139ebab63f5fbd57d4":
            raise ValueError("Prior native binary is not frozen i6")
        previous[prefix] = (folder, {x["name"]: x for x in receipt["cases"]}, {x["name"]: x for x in execution["cases"]})
    curves, cases, lookup = {}, [], {}
    for site in ("chipps", "richmond_deep"):
        base = f"{site}-00-advection-2027-control"
        for inner, exchange in ((60, 300), (60, 60), (30, 30), (15, 15), (30, 300), (15, 300)):
            if exchange == 300 and inner != 60:
                name = f"{site}-inner{inner}-exchange300"
                rec = next(x for x in run["cases"] if x["name"] == name)
                path = args.run/"runs"/(name+".jsonl")
                specpath = Path(rec["path"])
                if sha(specpath) != rec["sha256"] or sha(path) != rec["output_sha256"] or rec["exit_code"] != 0:
                    raise ValueError("New case identity failed")
                build = next(x for x in run["builds"] if x["step"] == inner)
                if sha(Path(build["binary"])) != rec["binary_sha256"] or build["binary_sha256"] != rec["binary_sha256"]:
                    raise ValueError("New immutable binary identity failed")
                binary_sha = rec["binary_sha256"]
            else:
                prefix = "eval-i2" if exchange == 300 else "eval-i2-convergence"
                folder, specs, executed = previous[prefix]
                name = base if exchange == 300 else base+f"-dt{inner}"
                path, specpath = folder/(name+".jsonl"), Path(specs[name]["file"])
                if sha(specpath) != specs[name]["sha256"] or sha(path) != executed[name]["output_sha256"] or executed[name]["exit_code"] != 0:
                    raise ValueError("Reused output/specification identity failed")
                binary_sha = "205039f3e1d73fb657854bdb6260e3a35b538b365509bd139ebab63f5fbd57d4"
            spec = json.loads(specpath.read_text())
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            values = checked_metrics(rows, spec["start"])
            lookup[(site, inner, exchange)] = values
            curves[name] = {"values": values, "bay_x_quantiles": [r["meshes"][0]["x_quantiles"] for r in rows]}
            cases.append({"site": site, "inner_s": inner, "exchange_s": exchange, "name": name, "output": str(path),
                          "output_sha256": sha(path), "spec_sha256": sha(specpath), "binary_sha256": binary_sha,
                          "first_hourly_gate_exit_h": next((r["hours"] for r in rows if r["golden_gate"]["ever_exited"]), None),
                          "first_hourly_bay_handoff_h": next((r["hours"] for r in rows if r["meshes"][0]["handed_on"]), None)})
    comparisons = []
    for site in ("chipps", "richmond_deep"):
        for title, left, right in (("inner60_minus30_exchange300", (60, 300), (30, 300)),
                                   ("inner30_minus15_exchange300", (30, 300), (15, 300)),
                                   *((f"exchange300_minus{step}_inner{step}", (step, 300), (step, step)) for step in (60, 30, 15))):
            a, b = lookup[(site, *left)], lookup[(site, *right)]
            comparisons.append({"site": site, "comparison": title,
                                "metrics": {key: difference([r[key] for r in a], [r[key] for r in b]) for key in a[0]}})
    result = {"complete": True, "new_cases": 4, "reused_cases": 8, "hourly_ledgers": 4032, "all_mass_handoff_gates_pass": True,
              "plan_sha256": sha(Path(__file__).with_name("plan.json")), "score_source_sha256": sha(__file__),
              "execution_sha256": sha(args.run/"execution.json"), "cases": cases, "comparisons": comparisons,
              "interpretation": "Numerical sensitivity only; zero spatial diffusion retains stochastic storage/routing. No timestep selected and no observed accuracy claim."}
    write(args.output/"results.json", result)
    (args.output/"curves.json").write_text(json.dumps(curves, separators=(",", ":"), allow_nan=False)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("cases", "comparisons")}), flush=True)


if __name__ == "__main__":
    main()
