"""Check implied heads against the scale of the same solved water. No observed heads."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from circulation import MODES, NAMES, ROOT, currents
from fdmr_plugins.dsm2.operated_quality import clock_of
from replay import DATES, REFERENCE, digest


def describe(needed, reference):
    def size(series):
        return float(np.percentile(abs(series), 95))

    eligible = (abs(reference) > 1e-8) & (abs(needed) > 1e-8)
    return {
        "required_p95_m": size(needed),
        "parent_p95_m": size(reference),
        "mae_m": float(abs(needed - reference).mean()),
        "rmse_m": float(np.mean((needed - reference) ** 2) ** 0.5),
        "nonzero_pairs": int(eligible.sum()),
        "sign_agreement": float(np.mean(needed[eligible] * reference[eligible] > 0))
        if np.any(eligible)
        else None,
    }


def inspect(w, folder, day):
    if day not in DATES:
        raise ValueError("Unknown run")
    ref = json.loads(REFERENCE.read_bytes())["inputs"][day]
    path = (w if day == "11-19" else w / day) / "network.pickle"
    if digest(path) != ref["water_sha256"]:
        raise ValueError("Unverified water")
    with path.open("rb") as stream:
        g, water, _, z = pickle.load(stream)
    times = clock_of(g, water)
    mask = np.flatnonzero(times > ref["issue"])
    assert mask.min() > 0
    geometry = json.loads((ROOT / "geometry.json").read_bytes())
    records = json.loads((folder / (day + "-water.json")).read_bytes())
    for mode in MODES:
        record = records[mode]
        geo = geometry[str(record["geometry_half_width_m"])]
        with np.load(folder / (day + "-" + mode + ".npz")) as data:
            np.testing.assert_array_equal(times[mask], data["time"])
            q, force, _ = currents(data["net"], geo, mode)
            np.testing.assert_array_equal(q, data["q"])
        checks = record["pressure"] = {}
        for n, branch in ((264, "AB"), (265, "CA"), (268, "DA")):
            i = g.channel_ids.index(n)
            j = g.node_ids.index(216)
            assert (g.net.down[i] if n == 264 else g.net.up[i]) == j
            diff = z[i][:, 1].astype(float) - z[i][:, 0].astype(float)
            ratio = float(geo[branch]["length_m"] / g.net.length[i])
            req = force[:, NAMES.index(branch)]
            checks[branch] = {
                "channel": n,
                "length_fraction": ratio,
                "end": describe(req, diff[mask] * ratio),
                "mean": describe(req, 0.5 * (diff[mask] + diff[mask - 1]) * ratio),
            }
    return records


if __name__ == "__main__":
    w, folder, out = map(Path, sys.argv[1:4])
    results = {d: inspect(w, folder, d) for d in DATES}
    (out / "water.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    for d, r in results.items():
        for m in ("inertia", "closed", "narrow"):
            p = r[m]["pressure"]
            flow = r[m]["flow"]
            print(
                d,
                m,
                "speeds",
                np.round([v["peak_speed_m_s"] for v in flow.values()], 3),
                "head (need,ref,agree)",
                [
                    [
                        round(a["mean"][k], 5)
                        for k in ("required_p95_m", "parent_p95_m", "sign_agreement")
                    ]
                    for a in p.values()
                ],
            )
        print("BC", r["inertia"]["flow"]["BC"], "reversed", r["steady"]["opposite_s"])
    print(
        "water residual",
        max(r[m]["water_residual_m3_s"] for r in results.values() for m in MODES),
    )
