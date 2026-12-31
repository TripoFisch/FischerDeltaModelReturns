"""Keep the tide that was actually visible, including its vertical reference.

Invoke after a confirmed publication. Re-reading a receipt must never replace
the first observation of that issue. This program does not publish or mutate
the forecast, its ledger, the observations, or previously captured issues.
"""
import argparse
from contextlib import closing
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import os
import time
import tomllib
import zlib

import numpy as np
from fdmr_runner import ledger

HOUR = 3600
REGION = "sf-bay-delta"
DB = "issued-bay-tides.sqlite"


def readonly(path):
    return sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=ro", uri=True)


def gauges(geometry, stations):
    """Match the actual issued grid, which has already been clipped to the coast."""
    x, y = (np.asarray(geometry[k], dtype=float) for k in ("lon", "lat"))
    for st in stations:
        if st.get("source") != "noaa-tides" or "water_level" not in st.get("products", []):
            continue
        a, b = st["lon"], st["lat"]
        d = 111195 * np.hypot((x - a) * math.cos(math.radians(b)), y - b)
        k = int(np.argmin(d))
        if not math.isfinite(d[k]):
            raise ValueError("invalid Bay geometry")
        yield dict(id=st["site"], name=st["name"], station=[a, b], node=[x[k], y[k]],
                   distance=round(float(d[k]), 2), element=k if d[k] <= 2000 else None)


def receipt(db, issue, token):
    row = db.execute(
        "SELECT published, recorded, made FROM publication_receipts JOIN cycles USING(cycle,kind) "
        "WHERE cycle=? AND kind='live'", (issue,)).fetchone()
    if not row or not token or (ledger._made(row[2]) or {}).get("publication_token") != token:
        raise ValueError("missing or mismatched receipt")
    pub, recorded = row[:2]
    if not 0 < recorded <= pub or not issue <= pub <= time.time():
        raise ValueError("invalid publication time")
    return pub


def extract(folder, region, index, pub, observations):
    reach, = [r for r in index["reaches"] if r["id"] == "bay"]
    geometry = (folder / "geometry/bay.json").read_bytes()
    stations = tomllib.loads((region / "overlays.toml").read_text())["stations"]
    sites = list(gauges(json.loads(geometry), stations))
    valid = [s for s in sites if s["element"] is not None]
    if not valid or len({s["id"] for s in sites}) != len(sites):
        raise ValueError("missing or duplicate Bay sites")

    def levels(entry, chosen):
        axis = entry.get("time", index["time"])
        series = ledger.series(folder, entry, axis, "level", [s["element"] for s in chosen], pub)
        if series is None or series[1] != HOUR or series[0] % HOUR:
            if entry["id"] == "coast":
                return False
            raise ValueError("missing or off-clock hourly forecasts")
        start, step, vals = series
        for j, st in enumerate(chosen):
            st["levels_m"] = [[t, float(v)] for k, v in enumerate(vals[:, j])
                              if pub < (t := start + k * step) <= stop and math.isfinite(v)]
        return True

    stop = pub + 14 * 86400
    levels(reach, valid)
    # Preserve the Bay exclusion. Check the adjoining offshore grid only
    # where the issued Bay grid does not reach. Never select by gauge error.
    outside = {s["id"]: s for s in sites if s["element"] is None}
    coast = next((r for r in index["reaches"] if r["id"] == "coast"), None)
    if outside and coast and "level" in coast.get("fields", []):
        raw = (folder / "geometry/coast.json").read_bytes()
        ocean = [s for s in gauges(json.loads(raw), stations)
                 if s["id"] in outside and s["element"] is not None]
        if ocean and coast.get("time", index["time"])["step_s"] == HOUR and levels(coast, ocean):
            for offshore in ocean:
                if len({v for _, v in offshore["levels_m"]}) < 2:
                    continue
                st = outside[offshore["id"]]
                st.update(offshore, excluded_bay_m=st["distance"], reach="coast",
                          geometry=hashlib.sha256(raw).hexdigest(), source=coast.get("flow_source"),
                          extension_from=coast.get("extension_from"))
                valid.append(st)
    for st in valid:
        # NOAA astronomical predictions are supplementary. Never reconstruct
        # them from a newer table when the contemporaneous record is missing.
        st["astronomy_m"] = [[t, v, fetched] for t, v, fetched in observations.execute(
            "SELECT t,value,fetched_at FROM series s JOIN obs o ON s.id=o.series_id "
            "WHERE source='noaa-tides' AND site=? AND parameter='tide_prediction' AND unit='m' "
            "AND t>? AND t<=? AND t%3600=0 AND value IS NOT NULL AND fetched_at<=? ORDER BY t",
            (st["id"], pub, stop, pub)) if math.isfinite(v)]
    return dict(sites=sites, geometry=hashlib.sha256(geometry).hexdigest(),
                source=reach.get("flow_source"), native_through=reach.get("source_native_through"),
                release=index.get("release"), model=index.get("model_version"))


def capture(data, region):
    link = data / "publish" / REGION / "current"
    folder = link.resolve(strict=True)
    index = json.loads((folder / "index.json").read_bytes())
    issue, token = ledger.stamp(index["now"]), index["publication_token"]
    store = data / "store"
    with closing(readonly(store / "ledger" / (REGION + ".sqlite"))) as journal, \
            closing(sqlite3.connect(store / DB)) as archive:
        pub = receipt(journal, issue, token)
        archive.execute("CREATE TABLE IF NOT EXISTS issues("
                        "token TEXT PRIMARY KEY, issue INTEGER UNIQUE, published INTEGER, "
                        "captured INTEGER, sha256 TEXT, payload BLOB)")
        old = archive.execute("SELECT captured,sha256 FROM issues WHERE token=?", (token,)).fetchone()
        if old:
            return dict(published=pub, captured=old[0], sha256=old[1], reused=True)
        with closing(readonly(store / "fdmr.sqlite")) as obs:
            payload = extract(folder, region, index, pub, obs)
        raw = json.dumps(payload, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
        sha = hashlib.sha256(raw).hexdigest()
        if link.resolve(strict=True) != folder or receipt(journal, issue, token) != pub:
            raise ValueError("publication changed during extraction")
        stamp = math.ceil(time.time())
        with archive:
            archive.execute("INSERT INTO issues VALUES (?,?,?,?,?,?)",
                            (token, issue, pub, stamp, sha, zlib.compress(raw, 2)))
        return dict(published=pub, captured=stamp, sha256=sha, reused=False,
                    hours={s["id"]: sum(t > stamp for t, _ in s.get("levels_m", []))
                           for s in payload["sites"]}, native_through=payload["native_through"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("region", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    print(json.dumps(capture(args.data, args.region), sort_keys=True))
