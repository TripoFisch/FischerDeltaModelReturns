"""Pair only native timestamps and document which data the meter actually supplies."""

from __future__ import annotations

import functools
import json
import operator
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from collect_strait import CAL, LEVELS, METERS, RAW, sha

ROOT = Path(os.environ["ROOT"])
REGION = ROOT / "regions/sf-bay-delta"
CURRENT_FLOOD = {"s06010": 60, "s08010": 353, "s09010": 175, "s10010": 167}


def dump(name, data):
    Path(name + ".json").write_text(
        json.dumps(data, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def read(name):
    path = RAW / name
    value = path.read_bytes()
    assert sha(value) == json.loads((RAW / (name + ".stamp")).read_text())["sha256"]
    return json.loads(value)


def timestamp(s):
    return int(datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp())


def civil(a):
    return datetime.fromtimestamp(int(a), UTC).isoformat()


def months(sample):
    return (
        [f"2023{m:02}" for m in range(8, 11)]
        if sample == "develop"
        else [f"2024{m:02}" for m in range(4, 13)]
    )


def number(s):
    try:
        x = float(s)
    except (TypeError, ValueError):
        return np.nan
    return x if np.isfinite(x) else np.nan


def records(name, tag="data"):
    if not (RAW / name).exists():
        return []
    r = read(name)
    if "metadata" in r:
        assert name.startswith(r["metadata"]["id"])
    return r.get(tag, [])


def water(sample):
    """Return hour UTC midpoints exactly as labeled. Retain flagged values separately."""
    a, b = CAL[sample]
    t = np.arange(timestamp(a), timestamp(b) + 86400, 3600)
    y, p, err = (np.full((len(t), len(LEVELS)), np.nan) for _ in range(3))
    flags = np.full(y.shape, -1, dtype=np.int16)
    report = {}
    for j, s in enumerate(LEVELS):

        def get(k, s=s):
            return functools.reduce(
                operator.iadd,
                [
                    records(
                        f"{s}-{sample}-{k}" + suffix,
                        "data" if k == "hourly_height" else "predictions",
                    )
                    for suffix in (["-1", "-2"] if sample == "transfer" else [""])
                ],
                [],
            )

        obs, pred = get("hourly_height"), get("predictions")
        for z, series in [(y, obs), (p, pred)]:
            seconds = np.asarray([timestamp(i["t"]) for i in series], dtype=int)
            assert len(np.unique(seconds)) == len(seconds)
            ind = np.searchsorted(t, seconds)
            assert np.array_equal(t[ind], seconds)
            z[ind, j] = [number(i["v"]) for i in series]
            if z is y:
                err[ind, j] = [number(i["s"]) for i in series]
                flags[ind, j] = [int(i["f"] != "0,0") for i in series]
        ok = (flags[:, j] == 0) & np.isfinite(y[:, j])
        report[s] = {
            "requested": len(t),
            "records": len(obs),
            "flags": dict(Counter(i["f"] for i in obs)),
            "finite": int(np.isfinite(y[:, j]).sum()),
            "unflagged": int(ok.sum()),
            "published": int(np.isfinite(p[:, j]).sum()),
            "paired": int((ok & np.isfinite(p[:, j])).sum()),
            "reported_scatter_m_p50": float(np.nanmedian(err[:, j]))
            if ok.any()
            else None,
        }
    return {
        "t": t,
        "raw": y,
        "obs": np.where(flags == 0, y, np.nan),
        "external": p,
        "scatter": err,
        "flags": flags,
    }, report


def vector(speed, direction):
    """CO-OPS reports speed in cm/s and direction toward, clockwise from true north."""
    v, d = number(speed), number(direction)
    if not (0 <= v < 1000 and 0 <= d <= 360):
        return np.full(2, np.nan)
    theta = np.deg2rad(d)
    return np.array([np.sin(theta), np.cos(theta)]) * v / 100


def currents(sample, bin_no=4):
    output = {}
    report = {}
    all_pred = read("currpred")["stations"]
    for s in METERS:
        if s == "s06010" and bin_no != 4:
            continue
        meta = read(s + "-bins")
        dep = read(s + "-deployments")
        b = 16 if s == "s06010" else bin_no
        assert dep["flood_direction_degrees"] == CURRENT_FLOOD[s]
        beam = next(i for i in meta["bins"] if i["num"] == b)
        other = next(i for i in all_pred if i["currbin"] == b and i["id"] == s)
        assert other["type"] == "H"
        summary = {}
        all_x = []
        for m in months(sample):
            key = s + "-" + m + ("" if bin_no == 4 else "-b2")
            rows = records(key)
            if not rows:
                summary[m] = {"records": 0, "instrument": "absent"}
                continue
            minute = int(rows[0]["t"][-2:]) % 6
            native = [i for i in rows if int(i["t"][-2:]) == minute]
            assert {int(i["b"]) for i in rows} == {b}
            pubkey = key + f"-pred-{minute:02}"
            cp = (
                read(pubkey).get("current_predictions", {})
                if (RAW / pubkey).exists()
                else {}
            )
            ref = cp.get("cp", [])
            assert not ref or cp["units"] == "meters, cm/s"
            assert not ref or {int(i["Bin"]) for i in ref} == {b}
            published = {
                timestamp(i["Time"]): vector(i["Speed"], i["Direction"]) for i in ref
            }
            assert len(published) == len(ref)
            depth = {float(i["Depth"]) for i in ref}
            assert len(depth) <= 1
            delta = None
            if depth and dep["orientation"] == "down" and other["depthType"] == "S":
                delta = abs(next(iter(depth)) - beam["depth"])
            # Require the rounded prediction depth to lie within half a bin at
            # the current documented deployment. Earlier deployments are nominal.
            vertical = bool(
                delta is not None
                and delta <= 0.5 * meta["bin_size"]
                and sample == "transfer"
            )
            x = []
            for i in native:
                t = timestamp(i["t"])
                y = vector(i["s"], i["d"])
                p = published.get(t, np.full(2, np.nan))
                x.append([t, *y, *p, vertical])
            a = np.asarray(x).reshape(-1, 6)
            ok = np.isfinite(a[:, 1:3]).all(1)
            paired = np.isfinite(a[:, 1:5]).all(1)
            summary[m] = {
                "records": len(rows),
                "selected_minute": minute,
                "off_phase": sum(int(i["t"][-2:]) % 6 != minute for i in rows),
                "hourly": len(x),
                "finite": int(ok.sum()),
                "paired": int(paired.sum()),
                "published_depth_m": sorted(depth),
                "depth_offset_m": delta,
                "vertical": vertical,
            }
            all_x.extend(x)
        arr = np.asarray(all_x).reshape(-1, 6)
        assert np.all(np.diff(arr[:, 0]) > 0)
        output[s] = arr
        report[s] = {
            "orientation": dep["orientation"],
            "distance_m": beam["distance"],
            "bin": b,
            "nominal_depth_m": beam["depth"],
            "published_name": other["name"],
            "published_depth_type": other["depthType"],
            "months": summary,
        }
    return output, report


def inventory(sample):
    y, levels = water(sample)
    met, meters = currents(sample) if sample != "fit" else ({}, {})
    if sample != "fit":
        alt, support = currents(sample, 2)
        met.update({s + "_b2": v for s, v in alt.items()})
        meters.update({s + "_b2": v for s, v in support.items()})
    np.savez_compressed(sample + "-inputs.npz", **y, **met)
    dump(sample + "-support", {"stages": levels, "currents": meters})
    print(sample, [r["paired"] for r in levels.values()])
    for s, r in meters.items():
        print(
            s,
            [
                (m, c.get("paired", 0), c.get("depth_offset_m"))
                for m, c in r["months"].items()
            ],
        )


if __name__ == "__main__":
    import sys

    for item in sys.argv[1:]:
        inventory(item)
