"""Does solver tolerance alter the paired physical decision?"""

import json
from pathlib import Path
from unittest.mock import patch

import fdmr_py
import numpy as np
from fdmr_plugins import open_network as native

from barrier import CASES
from zeedata import GATE, TARGETS, read, save, utc
from zeenetwork import run
from zeescore import assess

TESTS = ("current", "geometry", "area", "unit", "gaps_mean")


def details(d, out):
    [i] = [k for k, g in enumerate(d.gates) if g.id == GATE]
    gate = d.gates[i]
    q = out["gate_q"][:, i]
    a, b = out["node_z"][:, gate.from_node], out["node_z"][:, gate.to_node]
    params = out["gates"][GATE]
    direct = np.array(
        [
            fdmr_py.gate_device_flow((0, *spec[1:]), x, y)
            for spec, x, y in zip(params, a, b, strict=True)
        ]
    )
    err = abs(q - direct)
    head = b - a
    j = err.argmax()
    result = {
        "maximum": {
            "solved_m3s": q[j],
            "direct_m3s": direct[j],
            "exterior_minus_interior_m": head[j],
            "time": utc(out["times"][j]),
            "absolute_m3s": err[j],
        },
        "wrong_direction": int((q * head > 1.0e-6).sum()),
    }
    for kind, m in [
        ("submillimetric", abs(head) < 1.0e-4),
        ("other", abs(head) >= 1.0e-4),
    ]:
        result[kind] = {
            "n": int(m.sum()),
            "max_abs_m3s": err[m].max(initial=0.0),
            "rms_m3s": np.sqrt(np.mean(err[m] ** 2)) if m.any() else None,
        }
    return result


def one(period, series, name, tolerance):
    simulate = native.simulate
    solver = native.solver
    obs = {}

    def observed(d, *args, **kwargs):
        result = simulate(d, *args, **kwargs)
        obs.update(details(d, result))
        return result

    with (
        patch.object(native, "solver", lambda d: solver(d, tolerance=tolerance)),
        patch.object(native, "simulate", observed),
    ):
        sim = run(period, series, 300, CASES[name])
    r = assess(period, series, sim)
    return {
        "mean_rmse": r["mean_rmse"]["paired"],
        "station_rmse": {
            site: r["stations"][site]["paired"]["rmse"] for site in TARGETS
        },
        "checks": obs,
        "solver": sim["info"],
    }


def main():
    tests = {}
    for period in ("continuous", "pia"):
        series, _ = read(period)
        prior = {}
        for group in ("control", "barriers"):
            prior.update(json.loads(Path(f"{group}-{period}-300.json").read_bytes()))
        for level in (4, 6, 8):
            key = f"{period}-{level}"
            results = {}
            tests[key] = results
            for case in TESTS:
                try:
                    r = one(period, series, case, 10.0**-level)
                except (RuntimeError, ValueError) as e:
                    results[case] = {"failure": str(e)}
                    print("failed", key, case, str(e)[:80])
                    continue
                base = prior[case]
                change = max(
                    abs(r["station_rmse"][s] - base["stations"][s]["paired"]["rmse"])
                    for s in TARGETS
                )
                if level == 4:
                    assert change < 1.0e-11
                r["max_station_change_m"] = change
                r["closure_agrees"] = all(
                    r["solver"][k] == base["hydraulics"][k]
                    for k in ("starts", "first_closed", "last_closed", "closed_s")
                )
                results[case] = r
            if "failure" not in results["current"]:
                c = results["current"]
                for v in results.values():
                    if "failure" in v:
                        continue
                    v["window_screen"] = v["mean_rmse"] <= 0.99 * c[
                        "mean_rmse"
                    ] and all(
                        v["station_rmse"][s] <= 1.05 * c["station_rmse"][s]
                        for s in TARGETS
                    )
            valid = sorted(
                (v["mean_rmse"], name)
                for name, v in results.items()
                if "failure" not in v
            )
            if valid:
                rows = [results[k] for _, k in valid]
                print(
                    key,
                    [name for _, name in valid],
                    max(v["max_station_change_m"] for v in rows),
                    max(v["checks"]["maximum"]["absolute_m3s"] for v in rows),
                    max(v["checks"]["other"]["max_abs_m3s"] for v in rows),
                    all(v["closure_agrees"] for v in rows),
                )
    save("convergence", tests)


if __name__ == "__main__":
    main()
