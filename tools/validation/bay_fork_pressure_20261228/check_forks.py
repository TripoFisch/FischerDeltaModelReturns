"""Archive raw trajectories once. Rebuild all paired scores using NumPy alone."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "bay_tidal_flux_20261228"
sys.path.insert(0, str(BASE))
from score import BANDS, scores, sha, write

CASES = ("sep03", "oct03", "nov02", "nov19")
ARMS = {
    "river": ("control", "neutral", "divided", "connect", "divided_low", "connect_low"),
    "marsh": ("control", "neutral", "fill", "higher", "lower", "two_m"),
}


def archive():
    receipts = {}
    for s in ("SUT", "SSS"):
        for dx in (4, 6, 8):
            for tag in ["0-cross", "1-cross"] + (["plan", "tide"] if dx > 4 else []):
                name = f"{s}-{dx}-{tag}"
                receipts[name] = json.loads(Path(name + ".json").read_bytes())
            if dx > 4:
                path = Path(f"{s}-{dx}-plan.npz")
                (HERE / path.name).write_bytes(path.read_bytes())
    write(HERE / "planar.json", receipts, False)
    checks = {}
    for case, area, tag in studies():
        data = {}
        runs = {}
        for arm in ARMS[area]:
            p = Path(tag + "-" + arm + ".npz")
            with np.load(p) as f:
                data[arm] = f["y"]
                data["log_" + arm] = f["series"]
            runs[arm] = json.loads(p.with_suffix(".json").read_bytes())
        path = HERE / (tag + ".npz")
        np.savez_compressed(path, **data)
        checks[tag] = {
            "runs": runs,
            "results": sha(path),
            "baseline": sha(BASE / (case + "-adaptive.npz")),
            "gauges": sha(BASE / path.name),
        }
    write(HERE / "transport.json", checks, False)


def studies():
    for area in ARMS:
        for case in CASES if area == "river" else CASES[2:]:
            yield case, area, case + "-" + area


def mean_component(delta):
    # An orthogonal split of squared errors over matched readings within
    # consecutive 25-hour blocks. Empty blocks carry no weight.
    err = delta[np.isfinite(delta)]
    if not len(err):
        return None
    mean_sq = 0.0
    blocks = []
    for i in range(0, len(delta), 100):
        d = delta[i : i + 100]
        d = d[np.isfinite(d)]
        blocks.append([i / 4, len(d), float(d.mean()) if len(d) else None])
        if len(d):
            mean_sq += d.sum() ** 2 / len(d)
    return {
        "blocks": blocks,
        "component": float(mean_sq / (err @ err)) if err @ err else None,
        "mean_rms": float(np.sqrt(mean_sq / len(err))),
    }


def budget(a, area):
    cols = a.sum(0)
    if area == "river":
        pos, mass, neg, export, _ = cols
        return {
            "to_node_m3": pos,
            "from_node_m3": neg,
            "incoming_ec": mass / pos if pos else None,
            "outgoing_ec": export / neg if neg else None,
            "counterflow_m3": np.minimum(a[:, 0], a[:, 2]).sum(),
            "net_ec_volume": mass - export,
            "node_ec": a[:, 4].mean(),
        }
    return {
        "max_m3": a[:, 0].max(),
        "min_m3": a[:, 0].min(),
        "flood_m3": a[:, 1].clip(min=0).sum(),
        "drain_m3": -a[:, 1].clip(max=0).sum(),
        "retained_ec_volume": cols[3],
        "mobile_ec": a[:, 4].mean(),
    }


def evaluate(case, area, tag, info):
    file = HERE / (tag + ".npz")
    assert sha(file) == info["results"] and sha(BASE / file.name) == info["gauges"]
    assert sha(BASE / (case + "-adaptive.npz")) == info["baseline"]
    meta = json.loads((BASE / (tag + ".json")).read_bytes())
    names = meta["runs"]["control"]["stations"]
    with np.load(BASE / file.name) as f:
        data = {k: f[k] for k in ("actual", "baselines", "t")}
    with np.load(file) as f:
        data.update(dict(f))
    with np.load(BASE / (case + "-adaptive.npz")) as f:
        np.testing.assert_array_equal(data["control"], f[area])
    age = (data["t"] - meta["warm"]["origin"]) / 3600.0
    assert np.array_equal(age, np.arange(1, len(age) + 1) * 0.25)
    arms = ARMS[area]
    logs = {}
    for arm in arms:
        check = info["runs"][arm]
        assert check["minimum"] >= 0 and check["relative_budget"] < 1.0e-6
        assert np.isfinite(data[arm]).all() and data[arm].shape == data["actual"].shape
        if arm == "neutral":
            assert abs(data[arm] - data["control"]).max() < 1.0e-5
        if area == "marsh":
            assert (
                check["max_bank_fraction"] < 1 and check["max_transfer_error"] < 1.0e-10
            )
            if arm == "control":
                continue
        a = data["log_" + arm]
        assert a.shape == (3 * len(age), 10) and np.isfinite(a).all()
        trace = {}
        for i, node in enumerate(("99", "97") if area == "river" else ("489", "490")):
            b = a[:, 5 * i : 5 * (i + 1)]
            if area == "marsh":
                assert b[:, [0, 2, 4]].min() >= -1.0e-8
                np.testing.assert_allclose(np.diff(b[:, 0]), b[1:, 1], atol=1.0e-8)
                np.testing.assert_allclose(np.diff(b[:, 2]), b[1:, 3], atol=0.0001)
            else:
                # At slack the two paths can carry counterflow. Net water is fixed.
                orig = data["log_control"][:, 5 * i : 5 * (i + 1)]
                np.testing.assert_allclose(
                    b[:, 0] - b[:, 2], orig[:, 0] - orig[:, 2], rtol=0, atol=1.0e-7
                )
            trace[node] = {
                "total": budget(b, area),
                "blocks": [budget(b[k : k + 300], area) for k in range(0, len(b), 300)],
            }
        logs[arm] = trace
    table = {}
    decomp = {}
    for j, name in enumerate(names):
        table[name] = {
            f"{a}-{b}": scores(arms, data, j, (age > a) & (age <= b)) for a, b in BANDS
        }
        if j in ([2] if area == "river" else [0, 1]):
            decomp[name] = {
                arm: mean_component(data[arm][:, j] - data["actual"][:, j])
                for arm in arms
            }
    paired = [row["0-336"] for row in table.values() if row["0-336"]["eligible"]]
    counts = {}
    for arm in arms:
        r = {
            key: [
                sum(v[arm]["rms"] < v[key]["rms"] for v in paired if key in v),
                sum(key in v for v in paired),
            ]
            for key in ("hold", "mean", "control")
        }
        r["max_increase_pct"] = max(
            100 * (v[arm]["rms"] / v["control"]["rms"] - 1) for v in paired
        )
        counts[arm] = r
    return {
        "hours": age[-1],
        "stations": names,
        "bands": table,
        "blocks": decomp,
        "comparison": counts,
        "traces": logs,
    }


def tides():
    from head import observations, reads

    raw = json.loads((HERE / "planar.json").read_bytes())
    truth = observations()
    _, _, field = reads()
    results = {}
    for s, ch in [("SUT", 379), ("SSS", 383)]:
        i = list(field["ids"]).index(ch)
        for dx in (4, 6, 8):
            for closed in (0, 1):
                rows = raw[f"{s}-{dx}-{closed}-cross"]
                assert len(rows) == 4 and all(
                    abs(r["storage_m3"]) < 1.0e-4 and r["worst"] < 1.0e-8 for r in rows
                )
            if dx == 4:
                continue
            key = f"{s}-{dx}"
            plan = raw[key + "-plan"]
            assert len(plan) == 8 and all(
                r["min_depth"] > 0
                and r["residual_m"] < 1.0e-8
                and abs(r["storage_m3"]) < 1.0e-4
                for r in plan
            )
            tide = raw[key + "-tide"]
            for arm in ["full", "drag"]:
                assert (
                    abs(tide[arm + "_volume_drift"]) < 1.0e-4
                    and tide[arm + "_residual_m"] < 1.0e-8
                )
            t, _q, b, delta, *_ = np.array(tide["full"]).T
            assert len(t) == 49 and np.all(np.diff(t) == 300)
            np.testing.assert_array_equal(
                np.array(tide["drag"])[:, :3], np.array(tide["full"])[:, :3]
            )
            idx = np.searchsorted(field["t"], t)
            assert np.array_equal(field["t"][idx], t)
            rising = np.gradient(field["z"][:, i, 0])[idx] > 0
            obs = np.array([truth[s].get(int(v), np.nan) for v in t])
            m = rising & np.isfinite(obs)
            results[key] = {
                "measured_rising": int(m.sum()),
                "negative_observed": int((obs[m] < 0).sum()),
                "negative_imposed": int((b[m] < 0).sum()),
                "opposite": int((b[m] * obs[m] < 0).sum()),
                "observations": [float(o) if np.isfinite(o) else None for o in obs],
                "rising": rising.tolist(),
                "median_advective_mm": float(
                    np.median(delta - np.array(tide["drag"])[:, 3])
                ),
            }
    return results


def verify(check=True):
    from head import run

    write(HERE / "heads.json", run(), True)
    checks = json.loads((HERE / "transport.json").read_bytes())
    out = {tag: evaluate(c, a, tag, checks[tag]) for c, a, tag in studies()}
    write(HERE / "rising.json", tides(), check)
    write(HERE / "scores.json", out, check)
    return out


if __name__ == "__main__":
    if "--archive" in sys.argv:
        archive()
    print(list(verify("--archive" not in sys.argv)))
