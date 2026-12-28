"""Archive and check the matched forecasts without requiring private input."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "bay_tidal_flux_20261228"
sys.path.insert(0, str(BASE))
from score import BANDS, scores, sha, write

CASES = ("sep03", "oct03", "nov02", "nov19")
REACH = ("partition", "depth", "instant", "memory", "depth0", "instant0", "memory0")
TWIN = ("neutral", "join", "apart", "join0", "apart0")


def scenarios():
    for case in CASES:
        yield case, "river"
        if case.startswith("nov"):
            yield case, "marsh"


def archive():
    for case, area in scenarios():
        tag = case + "-" + area
        info = {}
        data = {}
        for prefix in ("", "group-"):
            for arm in REACH + (TWIN if area == "river" else ()):
                trial = prefix + arm
                p = prefix + tag + "-" + arm
                row = json.loads(Path(p + ".json").read_bytes())
                assert (row["case"], row["area"], row["arm"]) == (case, area, arm)
                info[trial] = row
                data[trial] = np.load(p + ".npy", allow_pickle=False)
                if arm in TWIN:
                    side = np.load(
                        prefix + case + "-sides-" + arm + ".npy", allow_pickle=False
                    )
                    np.testing.assert_array_equal(side[:, 1], data[trial][:, 1])
                    data[trial + "-sides"] = side
        data["control"] = np.load(tag + "-control.npy", allow_pickle=False)
        info["control"] = json.loads(Path(tag + "-control.json").read_bytes())
        path = HERE / (tag + ".npz")
        np.savez_compressed(path, **data)
        report = {
            "sha256": sha(path),
            "records": info,
            "observations": sha(BASE / (tag + ".npz")),
            "reference": sha(BASE / (case + "-adaptive.npz")),
        }
        write(HERE / (tag + ".json"), report, False)


def error_parts(pred, obs, hours):
    # The weighted mean-square over 25 h blocks plus the mean-square
    # about each block mean exactly decomposes total squared error.
    m = np.isfinite(obs)
    if m.sum() < 24:
        return None
    block = np.floor((hours[m] - 0.001) / 25).astype(int)
    err = pred[m] - obs[m]
    mu = np.bincount(block, err) / np.maximum(1, np.bincount(block))
    lo = mu[block]
    total = float(err @ err)
    assert np.isclose(total, lo @ lo + (err - lo) @ (err - lo))
    return {
        "rms_block_mean": float(np.sqrt(np.mean(lo**2))),
        "rms_within": float(np.sqrt(np.mean((err - lo) ** 2))),
        "mean_share": float(lo @ lo / total) if total else 0.0,
    }


def assess(tag, case, area):
    info = json.loads((HERE / (tag + ".json")).read_bytes())
    assert sha(HERE / (tag + ".npz")) == info["sha256"]
    assert sha(BASE / (tag + ".npz")) == info["observations"]
    assert sha(BASE / (case + "-adaptive.npz")) == info["reference"]
    records = info["records"]
    with np.load(HERE / (tag + ".npz"), allow_pickle=False) as f:
        all_runs = dict(f)
    np.testing.assert_array_equal(
        all_runs["control"], np.load(BASE / (case + "-adaptive.npz"))[area]
    )
    f = dict(np.load(BASE / (tag + ".npz")))
    meta = json.loads((BASE / (tag + ".json")).read_bytes())
    assert sha(BASE / (tag + ".npz")) == meta["sha256"]
    age = (f["t"] - meta["warm"]["origin"]) / 3600.0
    assert np.array_equal(age, 0.25 * np.arange(1, len(age) + 1))
    stations = meta["runs"]["control"]["stations"]
    for arm, row in records.items():
        assert np.isfinite(all_runs[arm]).all() and row["minimum"] >= 0
        assert row["residual"] < 1.0e-6 and row.get("max_exchange_error", 0) < 1.0e-10
        assert row.get("max_node_error", 0) < 1.0e-9
    runs = {k: all_runs[k] for k in records}
    f.update(runs)
    diff = {a: float(abs(y - f["control"]).max()) for a, y in runs.items()}
    result = {}
    for j, site in enumerate(stations):
        labels = list(runs)
        if area == "river" and j == 1:
            for k, v in all_runs.items():
                if k.endswith("-sides"):
                    for suffix, col in (("-whole", 2), ("-opposite", 0)):
                        label = k[:-6] + suffix
                        f[label] = f["control"].copy()
                        f[label][:, j] = v[:, col]
                        labels.append(label)
        bands = {
            f"{a}-{b}": scores(labels, f, j, (age > a) & (age <= b)) for a, b in BANDS
        }
        bands["cycles"] = {
            a: error_parts(f[a][:, j], f["actual"][:, j], age) for a in labels
        }
        result[site] = bands
    return {"max_abs_change": diff, "stations": result}


def main(check=True):
    if not check:
        archive()
    table = {c + "-" + a: assess(c + "-" + a, c, a) for c, a in scenarios()}
    write(HERE / "paired.json", table, check)
    return table


if __name__ == "__main__":
    main("--archive" not in sys.argv)
