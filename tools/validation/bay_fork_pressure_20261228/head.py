"""Estimate approach velocities and pressure scales at verified model sections."""

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
NOV = BASE / "bay_november_20261227"
FORK = BASE / "bay_fork_water_20261227"
START = 1795089600
G = 9.81
BRANCH = {"SUT": (418, 419, 379), "SSS": (419, 420, 383)}


def observations():
    found = {s: {} for s in BRANCH}
    with (BASE / "bay_clock_20261227/history.csv").open() as f:
        for r in csv.DictReader(f):
            s = r["site"]
            if r["period"] == "november" and s in found and r["unit"] == "m3/s":
                found[s][int(r["time"])] = float(r["value"])
    return found


def reads():
    import hashlib

    manifest = json.loads((FORK / "forkcase-original.json").read_bytes())["hashes"]
    for p in [NOV / "water.npz", FORK / "forkcase-original.npz"]:
        assert hashlib.sha256(p.read_bytes()).hexdigest() == manifest[p.name]
    w = dict(np.load(NOV / "water.npz", allow_pickle=False))
    r = dict(np.load(FORK / "forkcase-original.npz", allow_pickle=False))
    f = dict(np.load(HERE / "junctions.npz", allow_pickle=False))
    t = f["t"]
    assert np.array_equal(t, w["t"]) and np.array_equal(t, r["t"])
    for i, c in enumerate(f["ids"][:5]):
        np.testing.assert_array_equal(
            f["q"][:, i], w["inst"][:, list(w["ids"]).index(c)]
        )
    np.testing.assert_array_equal(f["z"][:, :2], r["level"][:, :2])
    return w, r, f


def chord_angles(db):
    from forks import deflection

    axes = db[2]
    result = {}
    for s, (a, b, c) in BRANCH.items():
        result[s] = {}
        for d in (100, 200, 400):
            result[s][str(d)] = [deflection(axes[a][1], axes[k][1], d) for k in (b, c)]
    return result


def extract():
    from survey import sources

    angles = chord_angles(sources())
    (HERE / "chords.json").write_text(json.dumps(angles, indent=2) + "\n")
    with np.load("nov19-faces.npz") as f:
        np.savez_compressed(HERE / "junctions.npz", **dict(f))


def interval(x):
    return np.percentile(x, [5, 50, 95]).tolist()


def run():
    w, r, f = reads()
    t = f["t"]
    angles = json.loads((HERE / "chords.json").read_bytes())
    truth = observations()
    results = {}
    post = (t > START) & (t % 900 == 0)
    for s, (a, b, c) in BRANCH.items():
        i, j, h = [list(f["ids"]).index(k) for k in (a, b, c)]

        def speed(k, e):
            return f["q"][:, k, e] / f["area"][:, k, e]

        u = speed(i, 1)
        out = speed(j, 0)
        du = (u * u - out * out) / (2 * G)
        head = f["z"][:, h, 0] - f["z"][:, h, 1]
        obs = np.array([truth[s].get(v, np.nan) for v in t])
        match = post & np.isfinite(obs)
        k = list(w["ids"]).index(c)
        q = w["q"][:, k].mean(axis=1)
        qr = w["ref"][:, k].mean(axis=1)
        zref = r["ref"][:, h, 0] - r["ref"][:, h, 1]
        iref = list(w["ids"]).index(a)
        ref = w["ref"][:, iref, 1] * f["length"][i] / w["ref_v"][:, iref]
        coarse = f["q"][:, i, 1] * f["length"][i] / w["v"][:, iref]

        bend = {}
        for d, (turn, side) in angles[s].items():
            kappa = 2 * np.sin(np.deg2rad(turn) / 2) / int(d)
            bend[d] = -np.sign(side) * kappa * u**2 * f["width"][:, i, 1] / (2 * G)
        result = {}
        masks = {
            "all": post,
            "matched": match,
            "observed_upstream": match & (obs < 0),
            "false_upstream": match & (q < 0) & (obs > 0),
            "right_downstream": match & (q > 0) & (obs > 0),
            "false_mouth": match & (f["q"][:, h, 0] < 0) & (obs > 0),
        }
        for label, m in masks.items():
            row = {"n": int(m.sum())}
            if row["n"]:
                row.update(
                    approach_mps=interval(u[m]),
                    bypass_mps=interval(out[m]),
                    approach_speed=interval(abs(u[m])),
                    bypass_speed=interval(abs(out[m])),
                    head_mm=interval(1000 * u[m] ** 2 / (2 * G)),
                    recovery_mm=interval(1000 * du[m]),
                    drop_mm=interval(1000 * head[m]),
                    ref_drop_mm=interval(1000 * zref[m]),
                    bend_mm={d: interval(1000 * y[m]) for d, y in bend.items()},
                    approach_upstream=int((u[m] < 0).sum()),
                    bypass_upstream=int((out[m] < 0).sum()),
                    reach_proxy=interval(coarse[m]),
                    dsm2_proxy=interval(ref[m]),
                    reference_upstream=int((qr[m] < 0).sum()),
                    model_upstream=int((q[m] < 0).sum()),
                    mouth_upstream=int((f["q"][m, h, 0] < 0).sum()),
                    stage_rising=int((np.gradient(f["z"][:, h, 0])[m] > 0).sum()),
                    mouth_flow=interval(f["q"][m, h, 0]),
                    branch_flow=interval(q[m]),
                )
                if label != "all":
                    row.update(
                        observed=interval(obs[m]),
                        reference_rms=float(np.mean((obs[m] - qr[m]) ** 2) ** 0.5),
                        rms=float(np.mean((obs[m] - q[m]) ** 2) ** 0.5),
                    )
            result[label] = row
        results[s] = result
    return results


if __name__ == "__main__":
    extract()
    out = run()
    (HERE / "heads.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for site, a in out.items():
        for k in ("all", "matched", "false_upstream", "observed_upstream"):
            v = a[k]
            if v["n"]:
                print(
                    site,
                    k,
                    v["n"],
                    *[
                        round(v[z][1], 4)
                        for z in [
                            "approach_mps",
                            "bypass_mps",
                            "head_mm",
                            "recovery_mm",
                            "drop_mm",
                        ]
                    ],
                    "bend",
                    np.round([b[1] for b in v["bend_mm"].values()], 3),
                    v["stage_rising"],
                    v["mouth_upstream"],
                )
