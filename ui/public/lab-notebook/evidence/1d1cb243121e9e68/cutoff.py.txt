"""Predeclare acoustic support from prelaunch rows only and isolate target data."""

import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np

VAL = Path(os.environ["VAL"])
ST = Path(os.environ["ST"])
SOLVER = VAL / "bay_stratification_20261229"
DENSITY = VAL / "bay_bed_density_20261229"
sys.path.insert(0, str(SOLVER))
sys.path.insert(0, str(DENSITY))
import bearing
import gradient
from fetch import MO, SITES

gradient.RAW = ST.parent / "bed-density" / "raw"
N = 1344


def save(k, obj):
    Path(k + ".json").write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prior(k):
    return json.loads((DENSITY / (k + ".json")).read_text())


def stamp(minutes):
    return str(np.datetime64(int(minutes), "m")) + "Z"


def pack(path, payload):
    # Hash numeric content rather than the ZIP timestamp.
    h = hashlib.sha256()
    for key in sorted(payload):
        h.update(key.encode())
        q = np.asarray(payload[key])
        h.update(np.ascontiguousarray(q).tobytes())
    np.savez(path, **payload)
    return h.hexdigest()


def times(z, s):
    with z.open(member(s, "Timestamp")) as f:
        t = np.array(
            [
                bearing.stamp(
                    datetime.strptime(l.decode().strip(), "%d-%b-%Y %H:%M:%S")
                )
                + 480
                for l in f
            ]
        )
    assert np.all(np.diff(t) > 0)
    return t


def member(s, k):
    return "Suisun Bay UL ADCP Data/" + s + " " + k + ".csv"


def acoustic(z, s, t, starts, phase, w):
    # Parse only the registered half of the three allowed campaigns.
    points = np.concatenate([np.arange(N) * 15 + d + phase * N * 15 for d in starts])
    mask = np.isin(t, points)

    def get(k):
        with z.open(member(s, k)) as stream:
            lines = [l for i, l in enumerate(stream) if mask[i]]
        assert len(lines) == mask.sum()
        data = np.loadtxt(lines, delimiter=",")
        target = np.full((len(points), *data.shape[1:]), np.nan)
        idx = np.searchsorted(points, t[mask])
        assert np.array_equal(points[idx], t[mask])
        target[idx] = data
        return target

    h = get("Water Surface")
    a = get("Along-Channel Velocity")
    east = get("East Velocity")
    north = get("North Velocity")
    assert a.shape == east.shape == north.shape == (len(points), len(w))
    keep = (
        (abs(a) < 6)
        & (abs(east) < 6)
        & (abs(north) < 6)
        & (h[:, None] > 0)
        & (w[None, :] < 0.85 * h[:, None])
    )
    return (
        points.reshape(3, N),
        h.reshape(3, N),
        np.where(keep, -a, np.nan).reshape(3, N, len(w)),
    )


def choose(x, h, w):
    wet = np.isfinite(x).any(1)
    if not wet.any():
        return None
    ids = np.flatnonzero(np.isfinite(x[wet]).mean(0) >= 0.9)
    if not len(ids):
        return None
    span = max(np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1), key=len)
    if len(span) < 5:
        return None
    good = np.isfinite(x[:, span]).all(1)
    if good.sum() < 96:
        return None
    return {
        "first": int(span[0]),
        "count": len(span),
        "depth": float(np.median(h[good])),
        "start_m": float(w[span[0]]),
        "end_m": float(w[span[-1]]),
        "n": int(good.sum()),
    }


def usable(x):
    return np.isfinite(x.reshape(N, -1)).all(1)


def audit(y):
    support = {}
    for key in ["flow", "jump", "west", "east", "bottom", "upper"]:
        ok = usable(y[key])
        valid = np.flatnonzero(ok)
        support[key] = {
            "n": len(valid),
            "daily": ok.reshape(14, 96).sum(1).tolist(),
            "last": stamp(y["t"][valid[-1]]) if len(valid) else None,
            "age_at_end_minutes": int((N - valid[-1]) * 15) if len(valid) else None,
        }
    return support


def main():
    source = ST.parent / "bed-observed" / "raw" / "observed.zip"
    archive = prior("inputs")["adcp"]
    assert digest(source) == archive["sha256_local"]
    sensors, receipts = prior("sensors"), prior("water")
    months = sorted(MO)
    assert months == ["2021-08", "2022-01", "2022-08"]
    starts = [bearing.stamp(m + "-01") for m in months]
    root = {
        "source": digest(source),
        "files": {
            p.name: digest(p)
            for p in [
                DENSITY / "bearing.py",
                DENSITY / "gradient.py",
                DENSITY / "sensors.json",
                DENSITY / "water.json",
                SOLVER / "supply.cpp.txt",
                SOLVER / "supply.py",
                SOLVER / "profile.py",
            ]
        },
        "cases": {},
    }
    for phase in ("training", "target"):
        (ST / phase).mkdir(exist_ok=True)
    with ZipFile(source) as z:
        for s in SITES:
            t = times(z, s)
            with z.open(member(s, "Ranges")) as f:
                w = np.loadtxt(f, delimiter=",")
            np.testing.assert_allclose(np.diff(w), 0.3, atol=1e-5)
            rows = {}
            for i, phase in enumerate(["training", "target"]):
                clock, depth, speed = acoustic(z, s, t, starts, i, w)
                for j, m in enumerate(months):
                    k = m + "-" + s
                    issue = starts[j] + N * 15
                    if i == 0:
                        rows[k] = choose(speed[j], depth[j], w)
                        root["cases"][k] = {"issue": stamp(issue), "geometry": rows[k]}
                    info = rows[k]
                    c = root["cases"][k]
                    if info is None:
                        c[phase] = {
                            "available_velocity": int(
                                np.isfinite(speed[j]).any(1).sum()
                            ),
                            "cause": "insufficient prelaunch acoustic record",
                        }
                        continue
                    nb = info["count"]
                    sub = speed[j][:, info["first"] : info["first"] + nb]
                    wt = np.clip(nb / 2 - np.arange(nb), 0.0, 1.0) * 2 / nb
                    flow = sub @ np.stack([wt, wt[::-1]], axis=1)
                    ec = {
                        site: gradient.unpack(m, site, sensors, receipts)[0][
                            192 + i * N : 192 + (i + 1) * N
                        ]
                        for site in SITES
                    }
                    left, right = ("CM31", "TOL") if s == "TOL" else ("CM24", "CM31")
                    low, high = ec[s].T
                    if s == "CM31":
                        high = np.full_like(low, np.nan)
                    _, length = gradient.chord(left, right)
                    data = {
                        "t": clock[j],
                        "flow": flow,
                        "west": ec[left][:, 0],
                        "east": ec[right][:, 0],
                        "bottom": low,
                        "upper": high,
                        "jump": low - high,
                        "L": length,
                        "H": info["depth"],
                        "first": info["start_m"],
                        "bins": nb,
                    }
                    assert clock[j][-1] < issue if not i else clock[j][0] == issue
                    h = pack(ST / phase / (k + ".npz"), data)
                    c[phase] = {
                        "content": h,
                        "start": stamp(clock[j][0]),
                        "last": stamp(clock[j][-1]),
                        "support": audit(data),
                    }
    save("cutoff", root)


if __name__ == "__main__":
    main()
