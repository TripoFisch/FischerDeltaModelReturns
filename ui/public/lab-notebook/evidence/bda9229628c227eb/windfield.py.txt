"""Re-evaluate wind directions in the already-open archive at native GFS leads."""

import json
import os
import tomllib
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from density import ARCHIVE, KEYS, connect, digest
from slip import AIR, native

SITE = ("KSAC", "KSCK", "KSUU", "SFXC1")
CONFIG = Path("regions/sf-bay-delta/dsm2.toml")
RAW = np.arange(9, 343, 3)


def velocity(speed, degrees):
    angle = np.deg2rad(degrees)
    return -speed * np.array([np.sin(angle), np.cos(angle)])


def forecast(day, info):
    root = Path(os.environ["X"])
    origin = int(datetime.fromisoformat(info["issue"]).timestamp())
    ticks, east, north, sha = native(root, origin)
    path = root / "marineair" / (day + "-gfs.json")
    assert digest(path) == sha
    rows = json.loads(path.read_bytes())
    names = ("center", *SITE)
    vectors = {}
    for name, r in zip(names, rows, strict=True):
        xy = [r["longitude"], r["latitude"]]
        assert (
            xy == info["served"][name]
            and np.max(abs(np.array(xy) - info["requested"][name])) < 0.07
        )
        h = r["hourly"]
        units = r["hourly_units"]
        assert (
            r["utc_offset_seconds"] == 0
            and units["wind_speed_10m"] == "m/s"
            and units["wind_direction_10m"] == "°"
        )
        assert [h["time"][i] for i in RAW] == [
            datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M") for t in ticks
        ]
        speed, deg = [
            np.array(h[k], dtype=float)[RAW]
            for k in ("wind_speed_10m", "wind_direction_10m")
        ]
        assert (
            np.isfinite(speed + deg).all()
            and 0 <= speed.min() <= speed.max() <= 80
            and 0 <= deg.min() <= deg.max() <= 360
        )
        vectors[name] = velocity(speed, deg).T
    np.testing.assert_allclose(vectors["center"], np.stack([east, north], axis=1))
    np.testing.assert_array_equal(vectors["KSUU"], vectors["SFXC1"])
    return origin, ticks, vectors


def sample(db, site, origin):
    combined = {}
    flags = Counter()
    for source in ("ghcnh", "nws", "ndbc"):
        if source not in site:
            continue
        vectors = {}
        for field, unit, limit in (
            ("wind_speed", "m/s", 80),
            ("wind_direction", "deg", 360),
        ):
            seen = {}
            for u, t, v, q in db.execute(
                """SELECT s.unit,o.t,o.value,o.qualifier FROM series s
                JOIN obs o ON o.series_id=s.id WHERE s.source=? AND s.site=?
                AND s.parameter=? AND o.t>? AND o.t<=? ORDER BY o.t""",
                (source, site[source], field, origin, origin + 336 * 3600),
            ):
                if u != unit:
                    raise ValueError("Unsupported unit")
                if q or v is None or not 0 <= v <= limit:
                    flags["rejected"] += 1
                    continue
                flags["duplicates"] += int(t in seen)
                seen[t] = v
            vectors[field] = seen
        speed, direction = vectors.values()
        for t in speed.keys() & direction.keys():
            flags["same_time_alternative"] += int(t in combined)
            combined[t] = (speed[t], direction[t], source)
    return combined, dict(flags)


def error(obs, model):
    c = float(
        np.clip((obs @ model) / (np.linalg.norm(obs) * np.linalg.norm(model)), -1, 1)
    )
    return np.array([1.0 - c, np.rad2deg(np.arccos(c)), float(c < -1.0e-12)])


def score(winds, ticks, origin, local, central, width, cutoff):
    all_times = sorted(t for t, (s, _, _) in winds.items() if s >= cutoff and s > 0.1)
    windows = {"day_1": [], "days_2_7": [], "days_8_14": []}
    sources = Counter()
    offsets = []
    for tick, a, b in zip(ticks, local, central, strict=True):
        if min(np.linalg.norm(a), np.linalg.norm(b)) <= 0.1:
            continue
        t = int(tick)
        pos = np.searchsorted(all_times, t)
        pair = all_times[max(0, pos - 1) : pos + 1]
        if not pair:
            continue
        best = min(pair, key=lambda x: (abs(x - t), x))
        if abs(best - t) > width:
            continue
        assert 0 < best - origin <= 336 * 3600
        s, deg, source = winds[best]
        sources[source] += 1
        offsets.append(abs(best - t))
        obs = velocity(s, deg)
        mid = a + b if np.linalg.norm(a + b) > 1.0e-10 else b
        band = (
            "day_1"
            if t - origin <= 86400
            else ("days_2_7" if t - origin <= 7 * 86400 else "days_8_14")
        )
        windows[band].append([error(obs, q) for q in (a, b, mid)])
    return {
        "reports": dict(sources),
        "max_offset_s": max(offsets, default=None),
        "windows": {
            b: {"n": len(r), "sum": np.sum(r, axis=0).tolist() if r else None}
            for b, r in windows.items()
        },
    }


def run():
    info = json.loads(AIR.read_bytes())
    sources = {d: forecast(d, info[d]) for d in KEYS}
    stations = {
        e.get("nws", e.get("ndbc")): e
        for e in tomllib.loads(CONFIG.read_text())["temperature"]["stations"]
    }
    assert tuple(stations) == SITE
    dbfile = Path(os.environ["REF"])
    assert digest(dbfile) == ARCHIVE
    result = {
        "fields": ["cosine_loss", "angle_deg", "opposed"],
        "methods": ["local", "center", "midpoint"],
        "weather": digest(AIR),
        "config": digest(CONFIG),
        "archive": ARCHIVE,
        "cases": {},
    }
    with closing(connect(dbfile)) as db:
        for d, (origin, ticks, forecasts) in sources.items():
            cases = {}
            for site in SITE:
                winds, flags = sample(db, stations[site], origin)
                cases[site] = {
                    "filter": flags,
                    "receipts": {
                        f"{width}-{cutoff}": score(
                            winds,
                            ticks,
                            origin,
                            forecasts[site],
                            forecasts["center"],
                            width,
                            cutoff,
                        )
                        for width in (1800, 900)
                        for cutoff in (2, 0.1)
                    },
                }
            result["cases"][d] = cases
    (Path(os.environ["U"]) / "windfield.json").write_text(
        json.dumps(result, allow_nan=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    run()
