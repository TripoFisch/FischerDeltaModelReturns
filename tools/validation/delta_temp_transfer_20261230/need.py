"""Estimate the size of a forecast adjustment relative to preceding model error."""

import json
import sys
from pathlib import Path
import numpy as np
from memory import pass_water
from trace_heat import load
from clock_scores import SITES, KEYS, HOUR, DT, study
from combined import HERE, inputs, reference
from agreement import apply as adjust

EARLIER = HERE.parent / "delta_travel_heat_20261230" / "audit.json"


def prepare(key, work, root, folder):
    assert key in KEYS
    earlier = json.loads(EARLIER.read_bytes())["eligible"][key]
    case = load(key, work, root / "season" / "09-18")
    _, digest, cfg, data, g, _, _, clock = case
    origin = data["issue"]
    assert earlier["water"] == digest and earlier["issue"] == origin
    final = int(np.searchsorted(clock, origin))
    assert final % 3 == 0 and clock[final] == origin
    warm, _, budget = pass_water(case, 1, final)
    assert budget == earlier["budgets"]["warm"] and budget["relative_error"] < 1e-7
    columns = {r["site"]: g.channel_ids.index(r["channel"]) for r in cfg["temp_checks"]}
    times = clock[: final + 1 : 3]
    assert (
        len(times) == len(warm)
        and origin - times[0] == (172 if key == "11-19" else 168) * HOUR
    )
    np.savez(
        folder / (key + ".npz"),
        times=times,
        sites=SITES,
        past=warm[:, [columns[k] for k in SITES]],
        residual=budget["relative_error"],
    )
    print(key, "warmup checked", flush=True)


def scale(error, cost):
    total = error + np.asarray(cost)
    assert error >= 0 and np.all(np.asarray(cost) >= 0) and np.isfinite(total).all()
    return np.divide(
        error, total, out=np.zeros_like(total, dtype=float), where=total > 0
    )


def correction(folder, origin, lead, past, held, model, anchor, shifted, *, replay):
    k, root, col, base = replay
    with np.load(folder / (k + ".npz")) as data:
        t = data["times"]
        assert (
            t[-1] == origin
            and tuple(data["sites"]) == tuple(SITES)
            and np.all(np.diff(t) == DT)
        )
        stamps = np.array(sorted(past))
        idx = np.searchsorted(t, stamps)
        np.testing.assert_array_equal(t[idx], stamps)
        previous = data["past"][idx, col].astype(float)
        ledger = float(data["residual"])
    readings = np.array([past[s] for s in stamps])
    assert origin - 25 * HOUR < min(stamps) and max(stamps) <= origin and ledger < 1e-7
    err = float(np.mean((previous - readings) ** 2))
    variance = float(np.var(readings))
    current = adjust(origin, lead, past, held, model, anchor, shifted, replay=replay)[
        0
    ]["discount"]
    cost = (current - base) ** 2
    ramp = np.minimum(1.0, lead / (25 * HOUR))
    result = dict(previous=current)
    report = dict(mse=err, variance=variance, heat_residual=ledger)
    for n, s in (("instant", cost), ("full", cost.mean()), ("spread", variance)):
        w = scale(err, s)
        result[n] = current + ramp * (1.0 - w) * (base - current)
        report[n] = float(w.mean())
    return result, report


def evaluate(root, archive, folder):
    from functools import partial

    inputs(root)
    earlier = json.loads((HERE / "combined.json").read_bytes())["records"]
    result = study(root, archive, partial(correction, folder))
    for k, z in result["records"].items():
        for s, r in z["all"].items():
            assert r["previous"] == earlier[k]["all"][s]["previous"]
    for n in ("instant", "full", "spread"):
        r = reference(result["summary"], n, "previous")
        effect = result["checks"][n]
        effect["versus_previous"] = r
        effect["passes_full"] = (
            effect["passes"] and r["gain"] > 0 and r["omitted"]["08-19"] > 0
        )
        v = result["summary"]["all"]["starts"]
        without = {}
        for s in SITES:
            estimates = []
            for key in v:
                remaining = [
                    p for site, p in result["records"][key]["all"].items() if site != s
                ]
                estimates.append(
                    float(
                        np.mean(
                            [p["previous"]["rmse"] - p[n]["rmse"] for p in remaining]
                        )
                    )
                )
            without[s] = float(np.mean(estimates))
        effect["omit_site"] = without
    return result


if __name__ == "__main__":
    if sys.argv[1] == "verify":
        print(json.dumps(evaluate(*map(Path, sys.argv[2:])), indent=2, allow_nan=False))
    else:
        prepare(sys.argv[1], *map(Path, sys.argv[2:]))
