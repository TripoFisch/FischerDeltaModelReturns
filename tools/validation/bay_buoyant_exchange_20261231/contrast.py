"""Build contemporaneous density contrasts without reading the target current values."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tomllib

import numpy as np

from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density


PAIRS = {
    "s06010": ("11455820", "11455780"),
    "s08010": ("374938122251801", "375607122264701"),
    "s09010": ("374811122235001", "373015122071000"),
    "s10010": ("374811122235001", "373015122071000"),
}
STEP = 900
START = int(datetime(2026, 11, 5, 2, tzinfo=timezone.utc).timestamp())
END = int(datetime(2026, 12, 16, 22, tzinfo=timezone.utc).timestamp())
CLOCK = np.arange(START, END + STEP, STEP)
P = Path(__file__).resolve().parent
L = P.parent / "bay_current_layers_20261231"


def stamp(t):
    return datetime.fromtimestamp(int(t), timezone.utc).isoformat()


def stats(data):
    good = np.isfinite(data)
    n = int(good.sum())
    if not n:
        return dict(n=n)
    a = data[good]
    return dict(n=n, mean=float(a.mean()), median=float(np.median(a)),
                minimum=float(a.min()), maximum=float(a.max()),
                negative=int((a < 0).sum()))


def load_series(db, station, name, unit):
    series_id, = db.execute(
        "SELECT id FROM series WHERE source='usgs' AND site=? AND parameter=? AND unit=?",
        (station, name, unit),
    ).fetchone()
    records = list(db.execute(
        "SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? ORDER BY t",
        (series_id, START, END),
    ))
    assert records
    out = np.full(CLOCK.shape, np.nan)
    sha = hashlib.sha256()
    for t, value, qualifier, _ in records:
        offset, phase = divmod(t - START, STEP)
        assert phase == 0
        sha.update(json.dumps([t, value, qualifier], allow_nan=False).encode())
        out[offset] = value
    return out, dict(unit=unit, range=stats(out), sha256=sha.hexdigest(),
                     fetch_latest=stamp(max(r[-1] for r in records)),
                     qualifiers=sorted({str(r[2]) for r in records}))


def station_data(db, metadata):
    site = metadata["site"]
    channels = {}
    loaded = {}
    for key, fields in (("conductance", "uS/cm"), ("temperature", "degC")):
        for field in metadata[key]:
            loaded[field], channels[field] = load_series(db, site, field, fields)
        values = np.column_stack([loaded[c] for c in metadata[key]])
        loaded[key] = np.broadcast_to(values, (len(CLOCK), 2))
    s = from_conductance(loaded["conductance"])
    rho = density(s, loaded["temperature"])
    fixed = density(s, 15.)
    # The temperature ablation gets the same missing observations.
    fixed[~np.isfinite(rho)] = np.nan
    meta = dict(name=metadata["name"], lat=metadata["lat"], lon=metadata["lon"],
                series=channels, dual=len(metadata["conductance"]) == 2,
                lower_minus_upper_kg_m3=stats(rho[:, 1] - rho[:, 0]))
    return meta, (rho, fixed)


def distance(a, b):
    lat = np.radians((a["lat"] + b["lat"]) * .5)
    dx = (b["lon"] - a["lon"]) * np.cos(lat)
    dy = b["lat"] - a["lat"]
    return float(111120. * np.hypot(dx, dy))


def mean_back(v, n=100, required=80):
    finite = np.isfinite(v).all(1)
    at = np.maximum(np.arange(len(v)) + 1 - n, 0)

    def sums(data):
        acc = np.cumsum(np.r_[np.zeros_like(data[:1]), data], axis=0)
        return acc[1:] - acc[at]
    count = sums(finite.astype(float))
    total = sums(np.where(finite[:, None], v, 0.))
    return total / np.where(count >= required, count, np.nan)[:, None]


def build(root):
    cfg = tomllib.loads(Path("regions/sf-bay-delta/bay.toml").read_text())
    gauges = {q["site"]: q for q in cfg["quality"]["stations"] if q["source"] == "usgs"}
    db = sqlite3.connect((root / "store/fdmr.sqlite").resolve().as_uri() + "?mode=ro&immutable=1",
                         uri=True)
    station = {}
    pairs = {}
    records = {}
    forcing = {}
    try:
        for code in sorted({k for pair in PAIRS.values() for k in pair}):
            station[code], records[code] = station_data(db, gauges[code])
    finally:
        db.close()
    for site, (sea, land) in PAIRS.items():
        a, b = station[sea], station[land]
        length = distance(a, b)
        # Positive when dense water lies on the seaward side. Downward
        # integration gives a positive acceleration toward the interior.
        contrast, no_heat = [x - y for x, y in zip(records[sea], records[land])]
        trail = mean_back(contrast)
        good = np.isfinite(contrast).all(1)
        support = good[::8] & (CLOCK[::8] >= START + 7*86400)
        pairs[site] = dict(sea=sea, inland=land, distance_m=length, both_depths=int(good.sum()),
                           upper_contrast=stats(contrast[:, 0]), lower_contrast=stats(contrast[:, 1]),
                           after_week_exact=int(support.sum()),
                           after_week_slow=int(np.sum(support & np.isfinite(trail[::8]).all(1))))
        strat = np.mean([r[:, 1] - r[:, 0] for code in (sea, land) if station[code]["dual"]
                         for r in [records[code][0]]], axis=0)
        forcing[site] = dict(instant=contrast / length, slow=trail / length,
                             no_heat=no_heat / length, strat=strat, good=good)
    inputs = (L / "flowpack.json", L / "sections.json", L / "split.json",
              root.parent / "layers219/vectors.npz")
    checksums = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    report = dict(start=stamp(START), end=stamp(END), step_seconds=STEP,
                  n=len(CLOCK), gauges=station, pressure=pairs, sha256=checksums)
    return report, forcing


if __name__ == "__main__":
    root, output = map(Path, sys.argv[1:3])
    report, _ = build(root)
    with output.open("x") as f:
        json.dump(report, f, allow_nan=False, indent=2)
        f.write("\n")
