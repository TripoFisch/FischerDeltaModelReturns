"""Controlled, matched tests of the local, planar and regional pressure proxies."""

import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from itertools import product
from pathlib import Path

import numpy as np

from bearing import stamp
from fetch import MO, SITES, ST
from gradient import avg, chord, read, solve, unpack

MOTION = ST.parent / "motion"


# Retain the exact MRZ/MAL source flags, clocks and coverage conventions of head.py.
def prior(site, month, ts):
    key = month + "-" + site
    blob = (MOTION / "cdec" / (key + ".json")).read_bytes()
    record = json.loads((MOTION / "conductance-receipts.json").read_text())[key]
    assert record == read("regional")[key]
    assert hashlib.sha256(blob).hexdigest() == record["sha256"]
    data = {}
    flags = Counter()
    for r in json.loads(blob):
        assert r["stationId"] == site and int(r["SENSOR_NUM"]) == 100
        assert r["units"].strip() in ("uS/cm", "US/CM")
        flag = (r["dataFlag"] or "").strip()
        flags[flag] += 1
        if flag or r["value"] is None or not 1 <= r["value"] <= 60000:
            continue
        stamp = datetime.strptime(r["date"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
        minute = int(stamp.timestamp() / 60) + 480
        assert minute not in data
        data[minute] = float(r["value"])
    t = np.array(sorted(data))
    vals = np.r_[0.0, np.cumsum([data[q] for q in t])]
    a = np.searchsorted(t, ts - 1500, "right")
    b = np.searchsorted(t, ts, "right")
    required = 20 if site == "MRZ" else 80
    out = np.where(
        b - a >= required, (vals[b] - vals[a]) / np.maximum(1, b - a), np.nan
    )
    return out, {"flags": dict(flags), "supported": int(np.isfinite(out).sum())}


# One change to the original momentum closure. Limit interfacial mixing by stability.
def stratified(t, u, ec, h, distance, density, off=False):
    steady = False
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
        # Measured EC difference mapped to fractional density jump.
        ri = (
            9.81
            * 0.5
            * h
            * max(0.0, density[i])
            * 0.00075
            / 1500
            / max(4 * previous**2, 1e-12)
        )
        rate = 0.0 if off else 8 * stirring / (15 * h) / (1.0 + ri / 0.25)
        # With v=u+delta solve A*v + B*abs(v)*v = D exactly for fixed u.
        # The steady control drops only the shear tendency.
        if dt or steady:
            inv = 0.0 if steady else 1.0 / dt
            a, b = inv + rate, drag / h
            d = drive[i] + inv * previous + a * u[i]
            previous = 2 * d / max(1e-12, a + np.sqrt(a * a + 4 * b * abs(d))) - u[i]
        delta[i] = previous
    return delta


def vec(heading):
    az = np.radians(heading)
    return np.array([np.sin(az), np.cos(az)])


def mat():
    rows = []
    for a, b in [("CM24", "CM31"), ("CM31", "TOL")]:
        axis, length = chord(a, b)
        rows.append(vec(axis) * length)
    return np.stack(rows)


def plane(x):
    return np.linalg.solve(mat(), x[:-1] - x[1:])


def check():
    g = np.array([0.7, -0.4])
    p = mat() @ g
    trial = np.array([p.sum(), p[1], 0.0])
    np.testing.assert_allclose(plane(trial), g, atol=1.0e-11)
    np.testing.assert_allclose(vec(245) @ plane(trial), -vec(65) @ plane(trial))
    t = np.arange(180) * 15
    u = np.sin(t / 121)
    np.testing.assert_allclose(
        solve(t, u, u, 7.0, 1), stratified(t, u, u, 7.0, 1, u * 0), atol=1e-11
    )


def score(pair, t, h, slopes, layer=None):
    u = pair.mean(1)
    d = (pair[:, 0] - pair[:, 1]) / 2
    keep = np.isfinite(u)
    for a in slopes.values():
        keep &= np.isfinite(a)
    for a in (layer or {}).values():
        keep &= np.isfinite(a)
    solutions = {
        k: solve(t, u, np.where(keep, v, np.nan), h, 1.0) for k, v in slopes.items()
    }
    if layer:
        pressure = np.where(keep, slopes["projected"], np.nan)
        solutions.update(
            {k: stratified(t, u, pressure, h, 1.0, v) for k, v in layer.items()}
        )
        solutions["off"] = stratified(t, u, pressure, h, 1.0, u * 0, True)
    for a in solutions.values():
        assert np.array_equal(keep, np.isfinite(a))
    result = []
    for i in range(2):
        ok = keep & (np.arange(len(t)) // 1344 == i)
        q = ok & (abs(u) < 0.05)
        r = {"n": int(ok.sum()), "slack_n": int(q.sum())}
        result.append(r)
        if not ok.any():
            continue
        r.update(
            observed=d[q].mean() if q.any() else None,
            slack={k: v[q].mean() if q.any() else None for k, v in solutions.items()},
            rms={
                k: np.sqrt(np.mean((v[ok] - d[ok]) ** 2)) for k, v in solutions.items()
            },
            per_km={k: 1000 * v[ok].mean() for k, v in slopes.items()},
        )
    return {"strong": all(r["n"] >= 0.8 * 1344 for r in result), "halves": result}


def compare(m, s, t, regional, profiles, ec):
    info = profiles[s][m]
    pair = np.load(ST / (s + m + ".npy"))
    h = info["sampled_m"]
    down = vec(info["full"]["heading"])
    independent = vec(info["full"]["pca"])
    lo = np.stack([avg(ec[k][:, 0])[192:] for k in SITES])
    a, b = ("CM31", "TOL") if s == "TOL" else ("CM24", "CM31")
    k = int(s == "TOL")
    az, length = chord(a, b)
    along = (lo[k] - lo[k + 1]) / length
    local = along * (down @ vec(az))
    inst = (ec[a][192:, 0] - ec[b][192:, 0]) / length
    field = plane(lo)
    estimate = down @ field
    corners = np.stack(
        [
            down @ plane(lo * np.array(v)[:, None])
            for v in product([0.95, 1.05], repeat=3)
        ]
    )
    good = np.isfinite(estimate + regional + pair[:, 0])
    signs = {
        "n": int(good.sum()),
        "negative": int(sum(estimate[good] < 0)),
        "robust_positive": int(sum(corners.min(0)[good] > 0)),
        "robust_negative": int(sum(corners.max(0)[good] < 0)),
    }
    base = {
        "friction": regional * 0,
        "regional": regional,
        "projected": local,
        "unprojected": along,
    }
    out = {
        "orientation": signs,
        "adjacent": score(pair, t, h, base),
        "plane": score(
            pair,
            t,
            h,
            dict(base, plane=estimate, pca=independent @ field, instantaneous=inst),
        ),
    }
    if s != "CM31":
        x, y = ec[s].T
        jump = x - y
        upper = np.maximum.reduce([np.roll(y, 1), y, np.roll(y, -1)])
        upper[-1] = np.nan
        out["buoyancy"] = score(
            pair,
            t,
            h,
            base,
            {
                "measured": jump[192:],
                "trailing": (avg(x) - avg(y))[192:],
                "conservative": (0.95 * x - 1.05 * upper)[192:],
            },
        )
    return out


def main():
    check()
    profiles, series, receipts = read("bearing"), read("sensors"), read("water")
    report = {
        "matrix": mat().tolist(),
        "condition": np.linalg.cond(mat()),
        "cases": {},
        "flags": {},
    }
    for m in MO:
        t = stamp(m + "-01") + np.arange(2688) * 15
        sea, sf = prior("MRZ", m, t)
        land, lf = prior("MAL", m, t)
        regional = (sea - land) / 30000
        report["flags"][m] = {"MRZ": sf, "MAL": lf}
        ec = {k: unpack(m, k, series, receipts)[0] for k in SITES}
        for s in SITES:
            if "full" in profiles[s][m]:
                report["cases"][m + "-" + s] = compare(m, s, t, regional, profiles, ec)
    Path("compare.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
