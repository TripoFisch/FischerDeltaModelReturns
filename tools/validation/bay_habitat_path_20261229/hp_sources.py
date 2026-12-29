"""Reconcile the earlier temperature paths with their gauge and issue clocks."""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import collect_spawn
import gridley_issued
import numpy as np
from prepare_spawn import FIDX, SITES, TIDX, average, records, times, weather
from source_hours import DAY, H, stamp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VAL = HERE.parent
TS = VAL / "bay_thermal_source_20261229"
BIO = VAL / "bay_spawn_exposure_20261229"
GRID = VAL / "bay_gridley_boundary_20261229"
HY = VAL / "bay_hybrid_20261228"
CACHE = Path(os.environ["SCR"])
OBS = Path(os.environ["BIOCACHE"])
GC = Path(os.environ["GRCACHE"])
ACTIVE = (2023, 2024, 2026)
WARM = (5, 6, 7, 8)
COLD = (0, 1, 2, 3, 4)
# temperature index, discharge index, upstream temperature index
PAIRS = ((3, 1, 0), (7, 3, 5))
DISJOINT = (0, 14, 22)
MODELS = ("branch_blend", "prior", "hold", "mean")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(key, source=HERE):
    return json.loads((source / (key + ".json")).read_bytes())


def save(key, v):
    (HERE / (key + ".json")).write_text(
        json.dumps(v, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def inputs(stage):
    assert stage in ("development", "transfer")
    years = (2021, 2022, 2023, 2024) if stage == "development" else (2026,)
    out = {}
    thermal = read("receipts", TS)["separate"]
    spawn = read("receipts", BIO)
    for y in years:
        files = {
            "thermal": {"water-" + str(y) + ".npz": thermal["water-" + str(y) + ".npz"]}
        }
        if y in ACTIVE:
            a = read("riffle-" + str(y), BIO)["H"]
            p = "paths-" + str(y) + ".npz"
            files["spawn"] = {a["cache"]: a["sha256"], p: spawn["forecasts"][p]}
            if y != 2023:
                clock = read("issued-" + str(y), GRID)
                sub = [
                    clock[str(y) + d + "-ensemble"] for d in ("0526", "0609", "0701")
                ]
                files["gridley"] = {v["path"]: v["sha256"] for v in sub}
        for bank, series in files.items():
            root = {"thermal": TS, "spawn": OBS, "gridley": GC}[bank]
            for name, checksum in series.items():
                assert Path(name).name == name and digest(root / name) == checksum
                out[bank + "/" + name] = checksum
    return out


def seasonal():
    rows = []
    for y in (2021, 2022):
        with np.load(TS / f"water-{y}.npz", allow_pickle=False) as raw:
            d = raw["hours"][: 80 * 24]
            assert d[0] == stamp(f"{y}-05-12") + H and d[-1] == stamp(f"{y}-07-31")
            rows.append(
                np.stack(
                    [
                        average(raw[k][: len(d)].reshape(80, 24))[13:]
                        for k in ("BND20", "GRL20")
                    ],
                    axis=1,
                )
            )
    q = np.stack(rows)
    cut = np.nanquantile(q, [0.10, 0.25, 0.50, 0.75, 0.90], axis=(0, 1))
    old = read("riffle-fits", BIO)["main"]["quantiles"]
    np.testing.assert_allclose(cut[:3], old, rtol=0, atol=1.0e-10)
    cut[:3] = old  # Preserve the original boundaries even at roundoff.
    return {"records": np.isfinite(q).sum(axis=(0, 1)).tolist(), "cut": cut.tolist()}


def gric(y, calendar):
    files = []
    audit = {}
    for i in DISJOINT:
        t = int(calendar[i])
        name = datetime.fromtimestamp(t, UTC).strftime("%Y%m%d")
        key = name + "-ensemble"
        m = read("clock-" + str(y), GRID)[key]
        audit[key] = {
            "issue": m["issue"],
            "launch": m["launch"],
            "columns": m["columns"].get("GRIC1", 0),
        }
        if y == 2023:
            assert not audit[key]["columns"]
            continue
        with patch.object(gridley_issued, "CACHE", GC):
            flow, check = gridley_issued.decode(str(y), name, "ensemble")
        assert (
            m == check
            and t == m["launch"]
            and m["issue"] == t - 20 * H
            and m["modified"] <= t
        )
        x = flow["GRIC1"][1:]
        assert len(x) == 336 and np.isfinite(x).all() and x.min() > 0
        # Exclude hour zero. Each day is the same set of 24 subsequent
        # hours used by the gauge temperature comparison.
        v = x.reshape(14, 24, -1).mean(axis=1)
        files.append(v)
        audit[key].update(
            {
                "source_modified": m["modified"],
                "members": x.shape[1],
                "distinct": len(np.unique(x.T, axis=0)),
                "last_target": int(t + 14 * DAY),
            }
        )
    return np.stack(files) if files else None, audit


def source(y):
    assert y in ACTIVE
    assert read("choice", BIO)["selected"]["blend"] == "branch_blend"
    assert read("choice", BIO)["selected"]["hybrid"] == "cycle_branch_blend"
    with np.load(OBS / f"paths-{y}.npz", allow_pickle=False) as z:
        raw = {
            key: z[key]
            for key in (
                "time",
                "flow",
                "temp",
                "hourly",
                "clean",
                "clean_flow",
                "hour_cycle_branch_blend",
                "ready",
                "ready_flow",
                *["flow_" + k for k in ("prior", "hold", "mean")],
                *["t_" + k for k in MODELS],
            )
        }
    t = times(y)
    assert np.array_equal(raw["time"], t)
    met = weather(y)
    assert np.isfinite(met).all() and met.shape == (39, 15, 3)
    with patch.object(collect_spawn, "CACHE", OBS):
        dates, records0, flags = records(y)
    now = np.searchsorted(dates, t)
    assert np.array_equal(dates[now], t)
    future = now[:, None] + 1 + np.arange(14)
    assert np.array_equal(dates[future], t[:, None] + DAY * np.arange(1, 15))
    for idx, key, out in ((TIDX, "temp", "clean"), (FIDX, "flow", "clean_flow")):
        panel = records0[future].transpose(0, 2, 1, 3)[:, idx]
        fl = flags[future].transpose(0, 2, 1, 3)[:, idx]
        assert np.array_equal(average(panel), raw[key], equal_nan=True)
        assert np.array_equal(np.isfinite(panel).all(-1) & ~fl.any(-1), raw[out])
        if key == "temp":
            assert np.array_equal(panel, raw["hourly"], equal_nan=True)
    forecasts = {k: raw[k] for k in raw if k.startswith(("t_", "flow_", "hour_"))}
    forecast_array = forecasts["hour_cycle_branch_blend"]
    assert np.allclose(
        forecast_array.mean(-1), forecasts["t_branch_blend"], equal_nan=True
    )
    target = {k: raw[k] for k in ("temp", "flow", "hourly", "clean", "clean_flow")}
    official, checks = gric(y, t)
    audit = {"issues": t.tolist(), "agency": checks, "water": {}}
    for j, s in enumerate(SITES):
        ok = np.isfinite(target["temp"][:, j])
        supported = ok & np.isfinite(forecasts["t_branch_blend"][:, j])
        audit["water"][s] = {
            "daily_values": int(ok.sum()),
            "with_forecast": int(supported.sum()),
            "complete_and_unflagged": int((supported & target["clean"][:, j]).sum()),
            "distinct_dates": len(np.unique(dates[future][supported])),
        }
    return forecasts, official, target, audit


if __name__ == "__main__":
    assert sys.argv[1] == "plan"
    print(len(inputs("development")))
    save("seasonal", seasonal())
    print(read("seasonal"))
