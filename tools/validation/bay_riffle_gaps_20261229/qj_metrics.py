"""Score only measured endpoints. Separate input reconstruction from forecast error."""

import numpy as np
from qh_measure import points

from qj_source import QH, read


def skill(e):
    if not len(e):
        return {"n": 0}
    return {
        "n": len(e),
        "rmse": np.sqrt((e**2).mean()),
        "mae": abs(e).mean(),
        "bias": e.mean(),
    }


def damage(original, masked, completed):
    locations = masked.any(1)
    out = {}
    for k, v in completed.items():
        out[k] = {
            "hidden": skill((v - original)[masked]),
            "mean": skill((v[locations] - original[locations]).mean(1)),
        }
    return out


def score(z, pred, idx, offset=0.0, clean=False):
    measures = points(z, pred, idx, offset=offset, clean=clean)
    out = {}
    for tag in ("all", "day14"):
        d = measures[tag]
        if not d["n"]:
            out[tag] = {"n": 0}
            continue
        result = {}
        for k, v in d["scores"].items():
            a = pred[k][idx].mean(-1)
            truth = z["hours"][idx] + offset
            valid = np.isfinite(truth).all(-1) & np.isfinite(a)
            if clean:
                valid &= z["clean"][idx]
            if tag == "day14":
                valid[:, :-1] = False
            assert valid.sum() == d["n"]
            daily = skill((a - truth.mean(-1))[valid])
            result[k] = {
                "daily": daily,
                **{j: v[j] for j in ("event", "run", "hourly", "sixth")},
            }
        out[tag] = d | {"scores": result}
    return out


def align(y, mode, full):
    if mode == "main":
        ref = read(f"hourly-{y}", QH)
    elif mode in ("civil", "embargo"):
        ref = read(f"stress-{y}", QH)[mode]
    else:
        return
    for tag in ("all", "day14"):
        assert full[tag]["n"] == ref[tag]["n"]
        a = full[tag]["scores"]["flat"]
        b = ref[tag]["scores"]["cycle"]
        for key in ("hourly", "sixth"):
            np.testing.assert_allclose(
                a[key]["rmse"], b[key]["rmse"], rtol=0, atol=1e-10
            )
        for key in ("event", "run"):
            assert a[key] == b[key]


def assessment(cases):
    tests = {"natural": cases["main"]["support"]["partial"] >= 10}
    for mode in ("main", "embargo", "civil"):
        for tag in ("all", "day14"):
            record = cases[mode]["full"][tag]["scores"]
            a, b = record["flat"], record["median"]
            for k in ("hourly", "sixth"):
                tests[mode + "_" + tag + "_" + k] = (
                    b[k]["rmse"] < a[k]["rmse"]
                    if mode == "embargo"
                    else b[k]["rmse"] <= a[k]["rmse"] + 0.05
                )
            for k in ("miss", "false"):
                tests[mode + "_" + tag + "_" + k] = b["event"][k] <= a["event"][k]
    return {"pass": all(tests.values()), "tests": tests}
