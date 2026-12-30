"""Admittance and internal-clock sensitivity. Integrate before any comparison."""

import json
import pickle
import sys
from pathlib import Path
from unittest.mock import patch

import jointwater as jw
import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from replay import DATES, REFERENCE, digest


def refine(values, k):
    if k not in (1, 2, 4):
        raise ValueError("Unsupported interval subdivision")
    if k == 1:
        return values
    pos = np.arange(k, dtype=float) / k
    shape = (1, k) + ((1,) * (values.ndim - 1))
    table = values[:-1, None] + pos.reshape(shape) * np.diff(values, axis=0)[:, None]
    return np.concatenate((table.reshape((-1, *values.shape[1:])), values[-1:]), axis=0)


def pressure_run(source, old, stage, volume, mode, scale, k):
    # Hold each original face mean over all substeps; pressure geometry varies.
    boundary = np.repeat(old, k, axis=0)
    tide = refine(stage, k)
    v = refine(volume, k)
    dh, u, mid = jw.levels(tide)
    share = jw.interpolate(source["sub"], mid, "channel_share")
    wet = jw.interpolate(source["sub"], u, "channel")
    trial = v[0] + (wet - wet[0])
    rate = np.diff(trial) / (300.0 / k)
    depth = (v[1:] + v[:-1]) / (2.0 * 79.4 * 2513.3808)
    invz = 1.0 / (79.4 * np.sqrt(9.81 * depth)) / scale
    c = jw.interpolate(source["terrain"], mid, "conductance")
    m = jw.interpolate(source["terrain"], mid, "inertia")
    start = jw.quasi(
        tide[0, 0] - tide[0, 1],
        jw.interpolate(source["terrain"], u[:1], "conductance")[0],
    )
    # Only the time-dependent momentum routine sees the smaller interval.
    with patch.object(jw, "DT", 300.0 / k):
        flow, err = jw.solve(dh, c, m, start, boundary, rate, share, invz)
    face = np.column_stack((flow + share * rate, flow - (1.0 - share) * rate))
    change = (boundary - face) * np.array([1.0, -1.0])
    adjustment = invz[:, None] * change
    power = np.sum(change * adjustment, axis=1)
    assert np.min(power) >= 0.0
    avg = face.reshape(len(old), k, 2).mean(axis=1)
    if scale == 1 and k == 1:
        target, new_v, _, _ = jw.correction({"stage": stage}, old, volume, mode)
        np.testing.assert_array_equal(target, avg)
        np.testing.assert_array_equal(new_v, trial)
    mass = trial[::k]
    raw = np.diff(mass) - 300 * (avg[:, 0] - avg[:, 1])
    assert np.max(abs(raw)) < 1.0e-7
    inherited = 0.5 * (old[:, 0] - old[:, 1] - np.diff(volume) / 300.0)
    avg += inherited[:, None] * np.array([1.0, -1.0])
    return (
        avg,
        mass,
        {
            "pressure_work_J": float(power.sum() * 9810.0 * 300 / k),
            "peak_adjustment_m": float(np.max(abs(adjustment))),
            "head_residual_m": err,
            "peak_channel_reaggregation_error_m3": float(np.max(abs(raw))),
        },
    )


def audit(w, previous, day, work):
    if day not in DATES:
        raise ValueError("Ineligible")
    file = (w if day == "11-19" else w / day) / "network.pickle"
    if (
        digest(file)
        != json.loads(REFERENCE.read_bytes())["inputs"][day]["water_sha256"]
    ):
        raise ValueError("Water changed")
    with file.open("rb") as src:
        g, h, _, z = pickle.load(src)
    net = g.net
    archive = jw.inputs(previous, day)
    start = int(np.searchsorted(clock_of(g, h), archive["time"][0]))
    np.testing.assert_array_equal(clock_of(g, h)[start:], archive["time"])
    i = g.channel_ids.index(268)
    stage = z[i][start:].astype(float)
    v = h.volume[start:, i].astype(float)
    old = h.flow[start + 1 :, i].astype(float)
    for key, value in (("q", old), ("volume", v), ("stage", stage)):
        np.testing.assert_array_equal(archive[key], value)
    ix = [
        np.flatnonzero(net.open_node == g.node_ids.index(n)).item() for n in (216, 219)
    ]
    oldo = h.opening_flow[start + 1 :, ix].astype(float)
    p = h.pool_volume[start:, net.open_pool[ix[0]]].astype(float)
    result = {}
    for width in ("100", "200"):
        mode = "wave" + width
        info = {
            "sub": json.loads((jw.PRIOR / "joint.json").read_bytes())[width][
                "sections"
            ],
            "terrain": json.loads((jw.PRIOR / "grid.json").read_bytes())[width][
                "mapped"
            ],
        }
        values = result[width] = {}
        central = jw.correction({"stage": stage}, old, v, mode)[0]
        central += (
            0.5
            * (old[:, 0] - old[:, 1] - np.diff(v) / 300.0)[:, None]
            * np.array([1.0, -1.0])
        )
        for factor in (0.5, 1.0, 2.0):
            for n in (1, 2, 4):
                q, trial, row = pressure_run(info, old, stage, v, mode, factor, n)
                dp = p - (trial - v)
                openings = oldo + (old - q) * np.array([1.0, -1.0])
                err = jw.balance(q, trial, openings, dp, old, v, oldo, p)
                assert max(err.values()) < 1.0e-7 and min(dp) > 0
                row["closure"] = err
                row["faces"] = jw.compare_faces(q, old)
                row["openings"] = jw.compare_faces(openings, oldo)
                row["versus_reference"] = jw.compare_faces(q, central)
                row["volume_ratio"] = float(trial.mean() / v.mean())
                row["exchange_ratio"] = float(
                    abs(np.diff(trial)).sum() / abs(np.diff(v)).sum()
                )
                row["gate"] = bool(
                    all(
                        0.8 <= row[x] <= 1.2 for x in ("volume_ratio", "exchange_ratio")
                    )
                    and all(
                        t["passed"]
                        for field in ("faces", "openings")
                        for t in row[field].values()
                    )
                )
                values[f"Z{factor}-{n}"] = row
    (work / (day + "-stress.json")).write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


def combine(work, out):
    records = {d: json.loads((work / (d + "-stress.json")).read_bytes()) for d in DATES}
    (out / "stress.json").write_text(
        json.dumps(records, indent=2, allow_nan=False) + "\n"
    )
    for width in ("100", "200"):
        for factor in (0.5, 1.0, 2.0):
            rows = [
                p[width][f"Z{factor}-{k}"] for p in records.values() for k in (1, 2, 4)
            ]
            print(
                width,
                factor,
                "passes",
                sum(r["gate"] for r in rows),
                "min direction",
                round(
                    min(q["agreement"] for r in rows for q in r["openings"].values()), 4
                ),
                "max_adjust",
                round(max(r["peak_adjustment_m"] for r in rows), 6),
                "face range",
                round(
                    min(q["gross_ratio"] for r in rows for q in r["faces"].values()), 5
                ),
                round(
                    max(q["gross_ratio"] for r in rows for q in r["faces"].values()), 5
                ),
            )
    rows = [s for r in records.values() for a in r.values() for s in a.values()]
    print(
        "max channel residual",
        max(s["peak_channel_reaggregation_error_m3"] for s in rows),
    )
    for name in ("Z1.0-2", "Z1.0-4"):
        print(
            name,
            "max RMSE",
            max(
                x["rmse_m3_s"]
                for r in records.values()
                for a in r.values()
                for x in a[name]["versus_reference"].values()
            ),
        )


if __name__ == "__main__":
    w, previous, work, out = map(Path, sys.argv[1:5])
    for day in DATES:
        audit(w, previous, day, work)
    combine(work, out)
