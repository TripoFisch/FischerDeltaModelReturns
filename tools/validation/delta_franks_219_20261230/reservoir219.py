"""Constrain the pressure corridor using end locations and nearby acoustic soundings."""

import json
import sys
from pathlib import Path

import numpy as np
from aperture import domain, solve
from cell219 import LEVELS, ROUGH, column
from edge import SURVEY
from replay import DATES, digest
from response219 import assemble, grade, interpolate, levels, stage_clock
from scipy.spatial import cKDTree
from terrain import UTM

CASES = ("full", "ends", "exclude", "core")


def footprint(g, cap):
    prior = (
        SURVEY.parents[3] / "tools/validation/delta_franks_edge_20261230/soundings.json"
    )
    src = json.loads(SURVEY.read_bytes())
    assert (
        digest(SURVEY)
        == json.loads(prior.read_bytes())["receipt"]["soundings"]["sha256"]
    )
    lon, lat, depth, n = np.asarray(src["bins"]).T
    assert n.sum() == src["soundings"]
    x, y = UTM(lon, lat)
    bin_rc = np.column_stack([(g["y"][0] - y) / 10.0, (x - g["x"][0]) / 10.0])
    path = g["mapped_meeting_deep"]
    grid = np.indices(g["bed"].shape).reshape(2, -1).T
    along = (grid - path[0]) @ (path[-1] - path[0]) / np.linalg.norm(path[-1] - path[0])
    clip = (along >= -np.sqrt(0.5)) & (
        along <= np.linalg.norm(path[-1] - path[0]) + np.sqrt(0.5)
    )
    nearest = cKDTree(path)
    near = 10 * nearest.query(grid)[0]
    on_pool = cKDTree(bin_rc).query(grid)[0] * 10 <= 25.0
    actual = 10 * nearest.query(bin_rc)[0] <= cap
    rr, cc = np.rint(bin_rc[actual].T).astype(int)
    assert np.all(rr >= 0) and np.all(cc >= 0)
    terrain = g["bed"][rr, cc]
    valid = (terrain > -200) & np.isfinite(terrain)
    diff = terrain[valid] - depth[actual][valid]
    detail = {
        "survey_sha256": digest(SURVEY),
        "bin_count": int(actual.sum()),
        "soundings": int(n[actual].sum()),
        "paired": len(diff),
        "bias_m": float(np.mean(diff)) if len(diff) else None,
        "mae_m": float(np.mean(abs(diff))) if len(diff) else None,
    }
    return [
        v.reshape(g["bed"].shape) for v in (clip, on_pool, near <= 79.4 / 2)
    ], detail


def assess(data, p):
    result, q = stage_clock(data, p)
    _, end, mid = levels(data["stage"])
    weight = interpolate(p, mid, "pressure_share")
    v = interpolate(p, end, "volume_m3")
    old = data["volume"]
    through = q["inertia"][:, 0]
    only = grade(data["q"], assemble(through, old, weight), old, old)
    volume = float(v.mean() / old.mean())
    rate = float(np.sum(abs(np.diff(v))) / np.sum(abs(np.diff(old))))
    flow = result["potential"]
    return {
        "volume_ratio": volume,
        "storage_change_ratio": rate,
        "hydraulics": flow,
        "replaced_storage": only,
        "passed": bool(flow["passed"] and 0.8 <= volume <= 1.2 and 0.8 <= rate <= 1.2),
    }


def run(work, cap):
    with np.load(work / "ground.npz") as archive:
        g = dict(archive)
    path = g["mapped_meeting_deep"]
    (clip, pool, core), info = footprint(g, cap)
    print(cap, info, flush=True)
    output = {"survey": info}
    days = {}
    for day in DATES:
        with np.load(work / (day + ".npz")) as data:
            days[day] = dict(data)
    for name, condition in zip(
        CASES, (True, clip, clip & ~pool, clip & (~pool | core)), strict=True
    ):
        keep = g["mapped"] & (g["bed"] > -200) & condition
        records = output[name] = {"levels": {}}
        for stage in LEVELS:
            wet = np.where(keep, np.maximum(0.0, stage - g["bed"]), 0.0)
            model = domain(wet, path, cap, 20)
            if model is None:
                records["levels"][str(stage)] = {"connected": False}
                continue
            r, h, edges, flux = solve(wet, *model, ROUGH)
            records["levels"][str(stage)] = r
            r["connected"] = True
            if not r["valid"]:
                continue
            region = model[0]
            r.update(column(wet, region, h, edges, flux, r["conductance"]))
            z = h[region][edges]
            influence = pool[region][edges].mean(axis=1)
            r["pool_work"] = float(
                (influence * flux * (z[:, 0] - z[:, 1])).sum() / r["unit_dissipation"]
            )
            r["pool_volume_m3"] = float(100.0 * wet[region & pool].sum())
            if name == "full" and stage == 1.5:
                np.savez(
                    work / f"support-{cap}.npz", region=region, clip=clip, pool=pool
                )
        r = records["levels"]
        failed = [h for h, v in r.items() if not v.get("valid", False)]
        if failed:
            print(cap, name, "excluded", failed, flush=True)
            continue
        cases = records["cases"] = {d: assess(a, r) for d, a in days.items()}
        at = r["1.5"]
        print(
            cap,
            name,
            "poolPct",
            round(100 * at["pool_volume_m3"] / at["volume_m3"], 2),
            round(100 * at["pool_work"], 2),
            "volume,rate,gross216,gross219,guard,replaced",
            [
                [round(v[k], 3) for k in ("volume_ratio", "storage_change_ratio")]
                + [
                    round(f["gross_ratio"], 3)
                    for f in v["hydraulics"]["faces"].values()
                ]
                + [v["passed"], v["replaced_storage"]["passed"]]
                for v in cases.values()
            ],
            flush=True,
        )
    (work / f"survey-{cap}.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), int(sys.argv[2]))
