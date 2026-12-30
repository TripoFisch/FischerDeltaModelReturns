"""Turner Cut gauge clock, velocity, sign, chainage and sampling checks."""

import json
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from cohorts import KEYS, STATIONS, connect, cross, data, load
from delivery import summary
from fdmr_adapters.cdec import to_utc
from observations import MAPS, read, screen

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_heat_returns_20261230"
LOCAL = ("TRN", "HOL", "OH4", "OBI", "MDM", "RRI")


def record(book, path):
    path.write_text(json.dumps(book, allow_nan=False, indent=2) + "\n")


def get_input(d, w, x):
    meta = load(PRIOR / "cohorts.json")[d]
    raw, receipts = read(x / "turner", d)
    reference = load(MAPS / "flow.json")["receipts"]
    assert all(reference[k] == v for k, v in receipts.items())
    with np.load(x / "heatreturns" / "pulse" / (d + ".npz")) as f:
        t = f["t"]
        tag = f["base"][:, STATIONS.index("TRN")]
    assert all(meta["sites"]["TRN"]["base"][k] == v for k, v in summary(tag).items())
    np.testing.assert_array_equal(t, meta["issue"] + 900 * np.arange(1, int(4 * meta["hours"]) + 1))
    obs, _ = screen(raw, t)
    with np.load(x / "turner" / (d + ".npz")) as f:
        np.testing.assert_array_equal(f["clock"][: len(t)], t)
        sim = {s + l: f[s + l][: len(t)] for s in LOCAL for l in "qz"}
        a, b, length = f["172topology"]
        assert (a, b) == (140, 26)
    case, *_ = cross.prepare(d, w, x)
    _, water, _, _, g, h, _, clock = case
    index = g.channel_ids.index(172)
    assert water == meta["water"] and abs(length - g.net.length[index]) < 1.0e-6
    ix = np.searchsorted(clock, t)
    np.testing.assert_array_equal(clock[ix], t)
    left, right = h.flow[:, index, :].astype(float).T
    q = left + (right - left) * (1571 * 0.3048 / length)
    np.testing.assert_allclose(sim["TRNq"], q[ix], rtol=1.0e-7, atol=1.0e-6)

    def lag(delta):
        return np.where(
            (t + 300 * delta >= t[0]) & (t + 300 * delta <= t[-1]),
            q[np.clip(ix + delta, 0, len(clock) - 1)],
            np.nan,
        )

    variants = {
        "nominal": q[ix],
        "upstream": left[ix],
        "downstream": right[ix],
        "alternate": left[ix] + (right[ix] - left[ix]) * (1270 * 0.3048 / length),
        "opposite": -q[ix],
        "preceding": (lag(-2) + lag(-1) + q[ix]) / 3,
        "centered": (lag(-1) + q[ix] + lag(1)) / 3,
        "earlier_15": lag(-3),
        "later_15": lag(3),
        "earlier_60": lag(-12),
        "later_60": lag(12),
    }
    return meta, raw, t, tag, obs, sim, variants


def masks(tag):
    active = tag > 0.01
    up = np.diff(tag, prepend=0.0) > 0
    m = {"all": np.ones(len(tag), dtype=bool)}
    if active.any():
        m.update(rising=active & up, retreat=active & ~up, other=~active)
    return m


def clockcheck(rows, t, obs):
    total = {}
    scale = {1: ("FEET", 0.3048), 20: ("CFS", 0.028316846592), 21: ("FT/SEC", 0.3048)}
    for sensor, (unit, ratio) in scale.items():
        vector = np.full(len(t), np.nan)
        counts = Counter()
        for r in rows:
            if r["stationId"] != "TRN" or r["SENSOR_NUM"] != sensor:
                continue
            at = to_utc(r["date"])
            if not t[0] <= at <= t[-1]:
                continue
            counts["rows"] += 1
            if not r.get("obsDate"):
                counts["no_obsDate"] += 1
            elif to_utc(r["obsDate"]) != at:
                counts["clock_conflict"] += 1
            v = r["value"]
            if at % 900 or r["units"].strip() != unit:
                counts["off_grid_or_unit"] += 1
            elif (r.get("dataFlag") or "").strip():
                counts["flagged"] += 1
            elif v is None or v in (-9999, -9998, -9997) or not np.isfinite(v):
                counts["invalid"] += 1
            else:
                j = int((at - t[0]) // 900)
                assert np.isnan(vector[j])
                vector[j] = v * ratio
                counts["valid"] += 1
        np.testing.assert_array_equal(vector, obs["TRN", sensor])
        counts["missing"] = len(t) - counts["valid"]
        total[str(sensor)] = dict(counts)
    return total


def comparison(x, y, sel):
    keep = sel & np.isfinite(x + y)
    a, b = x[keep], y[keep]
    n = len(a)
    if not n:
        return {"n": 0}
    large = (abs(a) > 5) & (abs(b) > 5)
    wrong = np.sign(a) != np.sign(b)
    return {
        "n": n,
        "wrong": int(wrong.sum()),
        "moving": int(large.sum()),
        "opposed": int((large & wrong).sum()),
        "bias": float((a - b).mean()),
        "rmse": float(np.sqrt(np.mean((a - b) ** 2))),
        "ratio": float(np.mean(abs(a)) / np.mean(abs(b))) if abs(b).sum() else None,
    }


def pattern(x):
    edge = np.diff(np.r_[0, x.astype(int), 0])
    lengths = np.flatnonzero(edge == -1) - np.flatnonzero(edge == 1)
    return {
        "runs": len(lengths),
        "isolated": int((lengths == 1).sum()),
        "max": int(lengths.max(initial=0)),
        "total": int(lengths.sum()),
    }


def velocity(q, v, sim, sel):
    k = sel & np.isfinite(q + v + sim)
    if not k.any():
        return {"n": 0}
    z = q[k]
    w = v[k]
    same = np.sign(z) == np.sign(w)
    bad = np.sign(z) != np.sign(sim[k])
    active = (abs(z) > 5) & (abs(w) > 0.01)
    return {
        "n": len(z),
        "active": int(active.sum()),
        "consistent": int((same & active).sum()),
        "velocity_differs": int((~same).sum()),
        "conflict": int(bad.sum()),
        "corroborates": int((bad & same).sum()),
        "r": float(np.corrcoef(z, w)[0, 1]),
        "near_zero": int((abs(w) <= 0.01).sum()),
    }


def audit(d, w, x, db):
    meta, raw, t, tag, obs, _sim, variants = get_input(d, w, x)
    y = obs["TRN", 20]
    v = obs["TRN", 21]
    q = variants["nominal"]
    verified = load(PRIOR / "direction.json")[d]["TRN"]
    out = {
        "water": meta["water"],
        "issue": meta["issue"],
        "n": len(t),
        "sensors": clockcheck(raw, t, obs),
        "periods": {},
    }
    alt, _ = data(db, "TRN", "discharge", t)
    over = np.isfinite(alt + y)
    out["other_archive"] = {
        "matches": int(over.sum()),
        "within_001": int((abs(alt[over] - y[over]) < 0.01).sum()),
    }
    for name, keep in masks(tag).items():
        common = keep.copy()
        for a in variants.values():
            common &= np.isfinite(a)
        reference = comparison(q, y, keep)
        if name != "all":
            previous = verified[{"retreat": "falling_or_steady"}.get(name, name)]
            assert previous["matches"] == reference["n"] and previous["wrong"] == reference["wrong"]
        b = keep & np.isfinite(y) & (np.sign(q) != np.sign(y))
        out["periods"][name] = {
            "slots": int(keep.sum()),
            "original": reference,
            "runs": pattern(b),
            "velocity": velocity(y, v, q, keep),
            "common": {k: comparison(a, y, common) for k, a in variants.items()},
        }
    return out


def main(w, x, ref, out):
    reports = {}
    with closing(connect(ref)) as db:
        for d in sorted(KEYS, key=lambda d: d != "10-18"):
            r = audit(d, w, x, db)
            reports[d] = r
            print(d, r["sensors"]["20"], r["other_archive"], r["periods"]["all"]["velocity"], flush=True)
            if d == "10-18":
                for key in ("rising", "retreat"):
                    a = r["periods"][key]
                    print(
                        key,
                        a["runs"],
                        a["velocity"],
                        {k: z["wrong"] for k, z in a["common"].items()},
                        flush=True,
                    )
    record(reports, out / "clock.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
