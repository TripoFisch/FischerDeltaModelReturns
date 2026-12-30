"""Spatial contrasts in surface weather with frozen water, drainage, pressure and wind."""

import io
import json
import sqlite3
import sys
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
import shapefile
from fdmr_plugins.dsm2 import operated_quality as oq
from forcing import PIN, inputs, weather
from local_cycles import revise
from memory import RHO_CP, SITES, digest, pass_water, read_case, snapshot
from network import FOLDS, anchors_for
from pyproj import CRS, Transformer
from replay import HOLD, SIB, WINDOWS, september
from routing import apply, attenuate, exchange
from surface import AIR, EXTRA, FIELDS, REF, TRAVEL, climate, load

GRID = SIB / "bay_montezuma_20261229/axis-dwr.json"
WEATHER = SIB / "delta_west_air_20261230/results.json"
# Longitude and latitude of the station, not the point of the forecast request.
LL = {
    "KSAC": (-121.49597, 38.50674),
    "KSCK": (-121.22361, 37.88972),
    "KSUU": (-121.95, 38.26667),
    "SFXC1": (-122.026, 38.200),
}


def halfway(line):
    p = np.array(line, dtype=float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    assert s[-1] > 0
    return [np.interp(s[-1] / 2, s, u) for u in p.T]


def distances(file, ids):
    assert digest(file) == load(GRID)["sha256"]
    with ZipFile(file) as z:
        parts = {
            Path(k).suffix[1:]: z.read(k)
            for k in z.namelist()
            if k.endswith(tuple("channels_centerlines." + e for e in ("dbf", "shp", "prj")))
        }
    project = Transformer.from_crs("EPSG:4326", CRS.from_wkt(parts["prj"].decode()), always_xy=True)
    xy = np.array([project.transform(*ll) for ll in LL.values()])
    with shapefile.Reader(shp=io.BytesIO(parts["shp"]), dbf=io.BytesIO(parts["dbf"])) as src:
        centers = {}
        for f in src.iterShapeRecords():
            assert len(f.shape.parts) == 1
            centers[int(f.record["id"])] = halfway(f.shape.points)
    assert len(centers) == 551 and set(ids[:551]) == set(centers)
    assert len(ids) == 553 and all(tuple(x[:2]) == ("river", "cosumnes") for x in ids[551:])
    return np.linalg.norm(np.array([centers[k] for k in ids[:551]])[:, None, :] - xy[None, :, :], axis=-1)


def weights(d, mode):
    assert mode in ("I", "D", "N") and np.all(np.isfinite(d)) and (d >= 0).all()
    if mode == "N":
        w = (d == d.min(axis=1, keepdims=True)).astype(float)
    else:
        w = np.maximum(1e-6, d) ** (-2 if mode == "I" else -1)
    return w / w.sum(axis=1, keepdims=True)


def anomalies(d, curves, mode):
    out = np.zeros((24, len(d) + 2))
    for hour in range(24):
        present = np.array([hour in curves[s] for s in LL])
        if present.sum() >= 2:
            vals = np.array([curves[s][hour] for s in LL if hour in curves[s]])
            out[hour, : len(d)] = weights(d[:, present], mode) @ (vals - vals.mean())
    return out


class Rows:
    """Resolve channel weather to the solver cell layout on demand."""

    def __init__(self, data, channels, offset):
        self.data = data
        self.channels = channels
        self.offset = offset

    def __getitem__(self, i):
        assert i >= self.offset
        return self.data[i - self.offset, self.channels]


def local(air, mode, d, curves, clock, ix, channels):
    t = clock[ix:]
    h = (t - clock[ix]) / 3600.0
    ph = (t // 3600) % 24
    f = (t % 3600)[:, None] / 3600.0
    out = {}
    for field, (_, lo, hi) in FIELDS.items():
        tab = anomalies(d, curves[field], mode)
        delta = ((1 - f) * tab[ph] + f * tab[(ph + 1) % 24]) * np.minimum(1, h[:, None])
        k = {"cloud_cover": "cloud", "air_temperature": "air", "dew_point": "dew"}[field]
        out[k] = np.clip(getattr(air, k)[ix:, None] + delta, lo, hi)
    out["dew"] = np.minimum(out["air"], out["dew"])
    # Use the original clear-sky curve, adjusting both shortwave and longwave for cloud.
    clear = air.sun[ix:] / (1 - 0.65 * air.cloud[ix:] ** 2)
    out["sun"] = clear[:, None] * (1 - 0.65 * out["cloud"] ** 2)
    for name, array in out.items():
        old = getattr(air, name)[ix:]
        array[0] = old[0]
        array[:, len(d) :] = old[:, None]
        assert np.isfinite(array).all()
        rows = Rows(array, channels, ix)
        setattr(air, name, rows)
        setattr(air.other, name, rows)
    return air


def observations(db, cfg, issue, prior):
    curves = {x: {} for x in FIELDS}
    for site in cfg["temperature"]["stations"]:
        key = site.get("nws", site.get("ndbc"))
        for field in FIELDS:
            curves[field][key], receipt = climate(db, site, field, issue)
            assert receipt == prior["stations"][field][key]
    stats = {
        field: [sum(h in c for c in group.values()) for h in range(24)] for field, group in curves.items()
    }
    assert all(min(k) >= 2 for k in stats.values())
    return curves, stats


def run(key, work, prior, archive, dest):
    extra = key == HOLD
    assert extra or key in WINDOWS
    assert digest(archive) == AIR
    driver = prior / ("sky_extra" if extra else "sky") / "driver.json"
    assert digest(driver) == (load(EXTRA)["driver_sha256"] if extra else PIN)
    sky = load(driver)[key]
    case = september(prior / "season" / key) if extra else read_case(work, key)
    _, cache, cfg, data, g, w, _, clock = case
    origin = data["issue"]
    ix = int(np.searchsorted(clock, origin))
    assert clock[ix] == origin and ix % 3 == 0
    full, horizon = weather(data, sky)
    packet, _ = revise(full, data, sky, "L")
    original = load(REF)["receipts"][key]
    assert cache == original["water"] and horizon == original["full_h"] * 3600 and origin == original["issue"]
    assert sky["cycle"] == original["cycle"] < origin
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        curves, stats = observations(db, cfg, origin, load(WEATHER)["receipts"][key])
    finally:
        db.close()
    d = distances(dest / "dwr.zip", g.channel_ids)
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    times = clock[ix + 3 :: 3]
    outputs = {}
    with np.load(prior / "travelsky" / (key + ".npz"), allow_pickle=False) as old:
        np.testing.assert_array_equal(times, old["times"])
        assert old["sites"].tolist() == list(SITES)
        outputs["TL"] = old["eligible"]
        outputs["without"] = old["paired"]
    _, cold, warm = pass_water(case, 1, ix)
    assert warm == original["budgets"]["warm"]
    past = load(TRAVEL)["eligible"][key]
    assert past["issue"] == origin and past["water"] == cache
    adj, flow = exchange(g.net, w, ix)
    v = np.r_[np.bincount(g.net.channel_of, cold.v), cold.vp]
    budgets = {}
    outputs["P"] = np.full_like(outputs["TL"], np.nan)
    for i, targets in enumerate((SITES, *FOLDS)):
        anchors = anchors_for(sites, past["donors"], targets if i else ())
        expected = original["updates"][str(i)]
        assert set(targets) == set(expected["targets"])
        assert not i or set(targets).isdisjoint(expected["sources"])
        assert {sites[x] for x in expected["sources"]} == {n for n, _, _ in anchors}
        fields, _ = attenuate(adj, flow, v, anchors)
        start, delta = apply(g.net, cold, v, fields["T"])
        assert start is not None and delta == expected["analysis"]
        for name in ("I",) if i else ("I", "D", "N"):
            src, initial, air = inputs(case, packet, "C")
            local(air, name, d, curves, clock, ix, g.net.channel_of)
            with patch.object(oq, "forcing", return_value=(src, initial, air)):
                forecast, _, b = pass_water(case, ix, len(clock) - 1, snapshot(start))
            err = b["start"] - warm["end"] - delta["adjustment_J"] / RHO_CP
            b["restart_relative"] = abs(err) / max(1.0, abs(b["start"]))
            assert b["restart_relative"] < 1e-7 and b["start"] == original["budgets"][str(i)]["start"]
            budgets[name + str(i)] = b
            if i:
                for site in targets:
                    outputs["P"][:, SITES.index(site)] = forecast[1:, sites[site]]
            else:
                outputs[name] = forecast[1:, [sites[s] for s in SITES]]
            del src, air, forecast
            print(key, name, i, flush=True)
    assert np.isfinite(outputs["P"]).all()
    receipt = {
        "issue": origin,
        "full_h": horizon / 3600,
        "weather": digest(driver),
        "water": cache,
        "budgets": budgets,
        "stations_per_hour": stats,
        "grid": digest(dest / "dwr.zip"),
        "weather_sites": LL,
        "mapped": len(d),
        "channels": len(g.channel_ids),
        "minimum_distance_m": float(d.min()),
        "maximum_nearest_m": float(d.min(axis=1).max()),
    }
    np.savez(dest / (key + ".npz"), times=times, sites=SITES, **outputs)
    (dest / (key + ".json")).write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
