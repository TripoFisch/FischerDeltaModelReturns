"""Site-balanced scorecard and checks on a second background of river starts."""

import json
import sys

import numpy as np
from bay_franks_20261228.score import BANDS, PRIMARY

from common_west import CASES, DSJ, EMM, HERE, PRIOR
from compare_west import broad, evaluate, median, pairs, relative, save
from joint_scores import changes, cohort, summarize


def metric(s):
    return json.loads((HERE / s).read_bytes())


def repeat_background(check):
    data = {}
    logs = {}
    for c in CASES:
        data[c], _ = evaluate(c, ["existing", "revised"])
        a, b = [metric(c + "-" + s + ".json") for s in ("existing", "revised")]
        assert a["gauges"] == b["gauges"]
        logs[c] = [g["site"] for g in a["gauges"] if "difference" in g]
    r = cohort(data, "revised", "existing")
    a = broad(r, "revised")
    a["summary"] = summarize(r, "revised", "existing")
    a["changes"] = changes(r, "revised")
    a["applied"] = logs
    a["wins"] = {
        s: sum(relative(r[c]["whole"][s], "revised") < 0 for c in CASES)
        for s in [DSJ, EMM]
    }
    a["pass"] = (
        a["broad"]
        and min(a["wins"].values()) > 3
        and a["bands"]["whole-held"]["median"] < 0
        and all(
            relative(r["aug19"][b][s], "revised", m) < 0
            for s in PRIMARY
            for b, m in [("whole", "rmse"), ("whole", "mae"), ("week2", "rmse")]
        )
    )
    save("background-scores.json", data, check)
    save("background-checks.json", a, check)
    print("Additional starts", logs, a["pass"], a["wins"], a["summary"]["whole"]["All"])


def fraction(error, block):
    """Squared error explained by different block means, ignoring missing pairs."""
    offsets = variance = 0.0
    for i in range(0, len(error), block):
        x = error[i : i + block]
        x = x[np.isfinite(x)]
        if len(x):
            offsets += len(x) * x.mean() ** 2
            variance += np.sum((x - x.mean()) ** 2)
    total = np.nansum(error**2)
    np.testing.assert_allclose(offsets + variance, total, rtol=1e-10, atol=1e-8)
    return float(offsets / total) if total > 0 else None


def attributed(d, case):
    with (
        np.load(PRIOR / (case + "-observed.npz")) as ob,
        np.load(HERE / (case + "-bounded.npz")) as calc,
    ):
        np.testing.assert_array_equal(ob["t"], calc["t"])
        err = calc["y"] - ob["actual"]
        records = {}
        for j, s in enumerate(ob["names"].tolist()):
            a = d[case]["whole"][s]
            if not a["eligible"]:
                continue
            np.testing.assert_allclose(
                np.sqrt(np.nanmean(err[:, j] ** 2)), a["bounded"]["rmse"]
            )
            records[s] = {h: fraction(err[:, j], 4 * h) for h in (24, 25)}
    return records


def audit(check):
    r = metric("joint-scores.json")
    v = metric("joint-checks.json")
    tests = [
        v[k]["pass"] for k in ("paired", "bounded over prior", "bounded over paired")
    ]
    for tag, a in [("emmaton", "arm"), ("dutch", "both")]:
        tests.append(metric(tag + "-decision.json")[a]["pass"])
    base = metric("joint-checks.json")["bounded over prior"]["bands"]
    tests += [not x["losses"] and x["control"] <= x["new"] for x in base.values()]
    for c in CASES:
        z = metric(c + "-verified.json")
        tests.append(
            z["max_difference"] < 1e-5 and z["minimum"] >= 0 and z["residual"] < 1e-6
        )
    # Compare the earlier, matched research control that did not adjust pool storage.
    native = json.loads((PRIOR / "native-scores.json").read_bytes())
    extra = {}
    for b in BANDS:
        rows = pairs(r, b)
        x = [relative(z, "bounded") for c, n, z in rows]
        excess = [
            (c, n, relative(z, "bounded"))
            for c, n, z in rows
            if abs(relative(z, "bounded")) > 0.01
        ]
        for c, s, z in rows:
            orig = native[c][b][s]
            assert (
                orig["n"] == z["n"]
                and orig["hold"] == z["hold"]
                and orig["prior"] == z["prior"]
            )
        minus = {
            q: float(np.mean([relative(z, "bounded") for c, n, z in rows if c != q]))
            for q in CASES
        }
        extra[b] = {
            "exclude": minus,
            "mean": float(np.mean(x)),
            "improved_1": sum(z < -0.01 for z in x),
            "worse_1": sum(z > 0.01 for z in x),
            "changes_1": excess,
            "native_wins": sum(
                native[c][b][s]["native"]["rmse"] < z["hold"]["rmse"]
                for c, s, z in rows
                if z["hold"]
            ),
            "absent": [
                (c, s) for c in CASES for s, z in r[c][b].items() if not z["eligible"]
            ],
            "missing_hold": [(c, s) for c, s, z in rows if not z["hold"]],
        }
        print(
            b,
            len(rows),
            base[b + "-all"]["new"],
            extra[b]["native_wins"],
            round(100 * np.mean(x), 2),
            round(100 * max(minus.values()), 2),
            extra[b]["improved_1"],
            extra[b]["worse_1"],
        )
    decision = {"promote": all(tests), "bands": extra}
    print("Research gates", decision["promote"])
    save("robustness.json", decision, check)
    attr = {c: attributed(r, c) for c in CASES}
    for h in (24, 25):
        vec = [v[h] for d in attr.values() for v in d.values()]
        print(h, median(vec), sum(x > 0.5 for x in vec))
    save("means.json", attr, check)


if __name__ == "__main__":
    repeat_background("--check" in sys.argv)
    audit("--check" in sys.argv)
