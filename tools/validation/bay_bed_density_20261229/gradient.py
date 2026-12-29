"""Conductivity gradients and conditional momentum, three USGS stations."""

import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

from bearing import bearing, stamp
from fetch import MO, RAW, SITES, ST


# Reuse the registered momentum solver from bay_layer_motion_20261229/head.py.
def solve(t, u, ec, h, distance, steady=False):
    # Lower-minus-mean horizontal momentum. With equal layer thickness
    # the pressure drive is a quarter of g H times the density slope.
    drag = 9.81 / 50**2
    drive = 0.25 * 9.81 * h * (0.00075 / 1500.0) * ec / distance
    delta = np.full_like(u, np.nan)
    previous, stirring = 0.0, 0.0
    for i in range(len(t)):
        if not (np.isfinite(u[i]) and np.isfinite(drive[i])):
            previous, stirring = 0.0, 0.0
            continue
        dt = 60 * (t[i] - t[i - 1]) if i else 0
        if not i or not np.isfinite(delta[i - 1]):
            stirring = np.sqrt(drag) * abs(u[i])
            dt = 0
        # The mixing speed decays over the turnover time of the old eddy.
        eq = np.sqrt(drag) * abs(u[i])
        stirring += (eq - stirring) * (-np.expm1(-dt * max(stirring, eq) / h))
        rate = 8 * stirring / (15 * h)
        # With v=u+delta solve A*v + B*abs(v)*v = D exactly for fixed u.
        # The steady control drops only the shear tendency.
        if dt or steady:
            inv = 0.0 if steady else 1.0 / dt
            a, b = inv + rate, drag / h
            d = drive[i] + inv * previous + a * u[i]
            previous = 2 * d / max(1e-12, a + np.sqrt(a * a + 4 * b * abs(d))) - u[i]
        delta[i] = previous
    return delta


POS = {
    "CM24": (38.05509444, -121.95429444),
    "CM31": (38.04953056, -121.88755),
    "TOL": (38.07780833, -121.76728611),
}


def chord(a, b):
    # a is seaward, so the direction points toward a from b.
    lat, lon = np.radians(np.array([POS[a], POS[b]])).T
    d = np.array([(lon[0] - lon[1]) * np.cos(lat.mean()), lat[0] - lat[1]]) * 6371000
    return bearing(d), np.linalg.norm(d)


def unpack(m, s, series, receipts):
    origin = stamp(m + "-01") - 2880
    keys = series[s]["labels"]
    ids = sorted(
        keys,
        key=lambda k: (
            0 if keys[k]["sublocation_identifier"] == "LOWER-4 FT FROM BED" else 1
        ),
    )
    assert (
        len(ids) == 2
        and keys[ids[0]]["sublocation_identifier"] == "LOWER-4 FT FROM BED"
    )
    a = np.full((2880, 2), np.nan)
    flags = Counter()
    seen = set()
    for f, r in receipts.items():
        if (s, m) != (r["site"], r["month"]):
            continue
        data = (RAW / f).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["sha256"]
        for rec in json.loads(data)["features"]:
            p = rec["properties"]
            assert (
                p["monitoring_location_id"] == "USGS-" + SITES[s]
                and p["unit_of_measure"] == "uS/cm"
                and p["parameter_code"] == "00095"
            )
            k = ids.index(p["time_series_id"])
            t = datetime.fromisoformat(p["time"])
            assert t.utcoffset() is not None
            minute = t.timestamp() / 60 - origin
            assert 0 <= minute < 43200
            flags[
                (str(k) + "_" + str(p["approval_status"]) + "_" + str(p["qualifier"]))
            ] += 1
            if (
                p["approval_status"] != "Approved"
                or p["qualifier"]
                or p["value"] is None
                or minute % 15
            ):
                continue
            i = int(minute / 15)
            assert (i, k) not in seen
            seen.add((i, k))
            x = float(p["value"])
            if 1 <= x <= 60000:
                a[i, k] = x
    return a, {
        "ids": ids,
        "flags": dict(flags),
        "valid": np.isfinite(a).sum(0).tolist(),
    }


def avg(a):
    v = np.isfinite(a)
    n = np.cumsum(np.r_[0, v.astype(int)])
    s = np.nancumsum(np.r_[0.0, a])
    y = np.full_like(a, np.nan)
    cnt = n[100:] - n[:-100]
    y[99:] = np.where(cnt >= 90, (s[100:] - s[:-100]) / np.maximum(1, cnt), np.nan)
    return y


def stat(x, y):
    x = x[192:]
    y = y[192:]
    ok = np.isfinite(x + y)
    robust = ok & np.isfinite(np.roll(y, 1) + np.roll(y, -1))
    robust[[0, -1]] = False
    a, b = x[ok], y[ok]
    if not len(a):
        return {"n": 0}
    worst = 0.95 * x - 1.05 * np.maximum.reduce([y, np.roll(y, -1), np.roll(y, 1)])
    best = 1.05 * x - 0.95 * np.minimum.reduce([y, np.roll(y, -1), np.roll(y, 1)])
    return {
        "n": len(a),
        "mean": (a - b).mean(),
        "median": np.median(a - b),
        "first_mean": a.mean(),
        "second_mean": b.mean(),
        "positive": int(sum(a > b)),
        "robust_n": int(robust.sum()),
        "positive_robust": int(sum(worst[robust] > 0)),
        "negative_robust": int(sum(best[robust] < 0)),
    }


def axes(sea, inland, site, m, info, lo, alt):
    az, length = chord(sea, inland)
    d = info["full"]["heading"]
    c = np.cos(np.radians(d - az))
    h = info["sampled_m"]
    u = np.load(ST / (site + m + ".npy"))
    mean = u.mean(axis=1)
    half = (u[:, 0] - u[:, 1]) * 0.5
    t = np.arange(len(u)) * 15
    out = {
        "axis": d,
        "downstream_chord": az,
        "distance_km": length / 1000,
        "cosine": c,
        "thickness": h,
    }
    # The mixed-sensor contrast includes an unspecified level at CM31.
    drives = {
        "friction": lo * 0,
        "nominal30": lo / 30000,
        "unprojected": lo / length,
        "projected": lo * c / length,
        "two_sensors": (lo + alt) * 0.5 * c / length,
    }
    common = np.isfinite(mean + lo + alt)
    solutions = {
        key: solve(t, mean, np.where(common, v, np.nan), h, 1.0)
        for key, v in drives.items()
    }
    result = []
    for j in range(2):
        use = common & (np.arange(len(t)) // 1344 == j)
        n = int(use.sum())
        if n == 0:
            result.append({"n": 0})
            continue
        q = use & (abs(mean) < 0.05)
        r = {
            "n": n,
            "slack": int(q.sum()),
            "mean_difference": lo[use].mean(),
            "projected_per_km": 1000 * drives["projected"][use].mean(),
            "accel": 9.81 * h * 0.00075 / 1500 / 4 * drives["projected"][use].mean(),
            "inward": int(sum(half[q] > 0)),
            "positive_force": int(sum(drives["projected"][q] > 0)),
            "agree": int(sum(half[q] * drives["projected"][q] > 0)),
            "near_slack": half[q].mean() if q.any() else None,
        }
        r["rms"] = {
            k: np.sqrt(np.mean((v[use] - half[use]) ** 2)) for k, v in solutions.items()
        }
        r["predicted"] = {
            k: v[q].mean() if q.any() else None for k, v in solutions.items()
        }
        result.append(r)
    out.update(fortnights=result, strong=all(r["n"] >= 0.8 * 1344 for r in result))
    return out


def read(f):
    return json.loads(Path(f + ".json").read_text())


def main():
    data = read("bearing")
    receipt = read("water")
    assert len(receipt) == 18
    series = read("sensors")
    report = {}
    for m in MO:
        x = {}
        sel = report[m] = {
            "instruments": {},
            "vertical": {},
            "contrasts": {},
            "endpoint": {},
        }
        for s in SITES:
            a, meta = unpack(m, s, series, receipt)
            x[s] = a
            sel["instruments"][s] = meta
            sel["vertical"][s] = {
                "raw": stat(*a.T),
                "trailing": stat(*[avg(t) for t in a.T]),
            }
        for a, b in [("CM24", "CM31"), ("CM31", "TOL")]:
            key = a + "-" + b
            y, z = x[a][:, 0], x[b][:, 0]
            sel["contrasts"][key] = {
                "raw": stat(y, z),
                "trailing": stat(avg(y), avg(z)),
                "secondary": stat(avg(x[a][:, 1]), avg(x[b][:, 1])),
            }
            lo = avg(y) - avg(z)
            alt = avg(x[a][:, 1]) - avg(x[b][:, 1])
            for s in [a, b]:
                r = data[s][m]
                if "full" in r and r["full"]["pass_axis"]:
                    sel["endpoint"][key + "-" + s] = axes(
                        a, b, s, m, r, lo[192:], alt[192:]
                    )
    Path("gradient.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
