"""Change only wind speed at the surface of the earlier verified water run."""

import hashlib
import json
import sys
from pathlib import Path
from unittest.mock import patch

import gridair
import numpy as np
from fetch import load, locations, stamp
from forcing import inputs, oq
from pyproj import Transformer
from sky import prepare
from sources import STEPS, extract, wind
from trace_heat import KEYS, SITES, STEP

ROOT = Path(__file__).resolve().parents[1]
MARINE = ROOT / "delta_marine_air_20261230"
ARMS = ("L", "V", "S", "Q")
FIELD = ("air", "dew", "wind", "pressure", "sun", "cloud")


def geo(path, ids, points):
    # Reuse the previous checked DWR shapes with different reference coordinates.
    # No thermometer goes into this calculation.
    uniquely = {xy: s for s, xy in reversed(list(points.items()))}
    names = tuple(reversed(list(uniquely.values())))
    assert names[0] == "center" and len(names) == 4
    cells = {n: points[n] for n in names}
    with patch.object(gridair, "LL", cells):
        ch = gridair.distances(path, ids)
    ll = locations()
    sites = [k for k in ll if k != "center"]
    project = Transformer.from_crs("EPSG:4326", "EPSG:26910", always_xy=True)
    stations = np.array([project.transform(*ll[k]) for k in sites])
    xy = np.array([project.transform(*p) for p in cells.values()])
    gaps = np.linalg.norm(stations[:, None, :] - xy[None, :, :], axis=-1)
    assert np.isfinite(gaps).all()
    return names, sites, gridair.weights(ch, "I"), gridair.weights(gaps, "I")


def fields(speed, direction, coeff):
    assert np.all(speed >= 0) and np.all(coeff >= 0)
    np.testing.assert_allclose(coeff.sum(1), 1, atol=1e-12)
    u, v = wind(speed, direction)
    vector = np.hypot(u @ coeff.T, v @ coeff.T)
    scalar = speed @ coeff.T
    power = np.sqrt(speed**2 @ coeff.T)
    assert np.all(vector <= scalar + 1e-9) and np.all(scalar <= power + 1e-9)
    return {"V": vector, "S": scalar, "Q": power}


def interpolate(clock, marks, delta, common):
    """At issue delta is zero. Preserve the L forecast offset at all later times."""
    assert marks[0] > clock[0] and np.all(np.diff(marks) == 10800)
    t = np.r_[clock[0], marks]
    d = np.vstack((np.zeros((1, delta.shape[1])), delta))
    right = np.clip(np.searchsorted(t, clock), 1, len(t) - 1)
    portion = np.minimum(1.0, (clock - t[right - 1]) / (t[right] - t[right - 1]))[:, None]
    val = d[right - 1] + portion * (d[right] - d[right - 1])
    assert np.all(val[0] == 0)
    return np.maximum(0.0, common[:, None] + val)


class ChannelWind:
    def __init__(self, before, after, channels, ix):
        self.before = before
        self.after = after
        self.channels = channels
        self.ix = ix

    def __getitem__(self, i):
        if i <= self.ix:
            return self.before[i]
        return self.after[i - self.ix, self.channels]


def execute(key, work, root, out):
    assert key in KEYS
    case, packet, earlier, report = prepare(key, work, root)
    _, _, cfg, data, g, w, sections, clock = case
    issue = data["issue"]
    ix = int(np.searchsorted(clock, issue))
    assert clock[ix] == issue
    times = clock[clock % STEP == 0]
    later = times > issue
    select = np.searchsorted(clock, times[later])
    lookup = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [lookup[s] for s in SITES]
    with np.load(root / "temptransfer" / "aligned" / (key + ".npz"), allow_pickle=False) as old:
        np.testing.assert_array_equal(times[later], old["times"])
        assert old["sites"].tolist() == list(SITES)
        values = {k: old[k] for k in ("base", "L", "aligned")}
    with np.load(root / "temptransfer" / "join" / (key + ".npz"), allow_pickle=False) as old:
        np.testing.assert_array_equal(times[later], old["times"])
        assert old["sites"].tolist() == list(SITES)
        np.testing.assert_array_equal(values["L"], old["L"])
        values["wind_raw"] = old["wind_raw"]
    sky, forecasts, _, meta = extract(key, root, root / "marineair")
    assert json.loads(json.dumps(meta)) == load(MARINE / "sources.json")[key]
    assert sky["origin"] == issue
    marks = np.array([p["t"] for p in sky["points"]])
    names, sites, water_w, station_w = geo(root / "spatialair" / "dwr.zip", g.channel_ids, meta["served"])

    def component(field):
        return np.column_stack([forecasts[k][field][STEPS] for k in names])

    speed = component("wind_speed_10m")
    direction = component("wind_direction_10m")
    winds = fields(speed, direction, water_w)
    estimates = fields(speed, direction, station_w)
    regional = inputs(case, packet, "C")[2]
    common = regional.wind
    assert np.array_equal(common, regional.other.wind)
    sampled = speed[:, 0] + (common[ix] - speed[0, 0]) * np.maximum(0, 1 - (marks - issue) / 86400)
    sampled = np.maximum(0, sampled)
    native = marks <= clock[-1]
    np.testing.assert_array_equal(sampled[native], common[np.searchsorted(clock, marks[native])])
    stations = {"L": np.tile(sampled[:, None], (1, len(sites)))}
    report.update(
        grid=stamp(root / "spatialair" / "dwr.zip"),
        forecast=meta["raw_digest"],
        distinct=names,
        weights={s: water_w[c].tolist() for s, c in zip(SITES, cols, strict=True)},
        mapped_channels=len(water_w),
        station_weights=station_w.tolist(),
    )
    probes = {name: getattr(regional, name)[select] for name in FIELD}
    probes["L"] = np.broadcast_to(common[select, None], values["L"].shape)
    for mode in ARMS:
        src, t0, air = inputs(case, packet, "C")
        if mode != "L":
            speed_at = interpolate(clock[ix:], marks, winds[mode] - speed[:, 0, None], common[ix:])
            assert speed_at.shape[1] == len(g.channel_ids) - 2
            full = np.column_stack((speed_at, common[ix:], common[ix:]))
            assert np.isfinite(full).all() and 0 <= full.min() <= full.max() < 80
            air.wind = air.other.wind = ChannelWind(common, full, g.net.channel_of, ix)
            probes[mode] = full[select - ix][:, cols]
            stations[mode] = np.maximum(0.0, sampled[:, None] + estimates[mode] - speed[:, 0, None])
        layer, budget = oq.carry("temperature", g, w, times, sections, (src, t0, air), first=1)
        assert budget["relative_error"] < 1e-7
        v = layer.channels
        assert -2 <= v.min() and v.max() <= 45
        digest = hashlib.sha256(v.astype("<f4").tobytes()).hexdigest()
        if mode == "L":
            assert digest == earlier["ledger"][mode]["digest"]
            np.testing.assert_array_equal(values[mode], v[later][:, cols])
            warm = v[~later].copy()
        else:
            np.testing.assert_array_equal(warm, v[~later])
            values[mode] = v[later][:, cols]
        report["ledger"][mode] = {
            "digest": digest,
            "budget": budget,
            "low": float(v.min()),
            "high": float(v.max()),
        }
        print(key, mode, flush=True)
    np.savez(out / (key + ".npz"), times=times[later], sites=SITES, **values)
    np.savez(out / (key + "-wind.npz"), times=marks, sites=sites, **stations)
    np.savez(out / (key + "-flux.npz"), times=times[later], sites=SITES, **probes)
    report["array_pins"] = {suffix: stamp(out / (key + suffix + ".npz")) for suffix in ("", "-wind", "-flux")}
    (out / (key + ".json")).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    execute(sys.argv[1], *map(Path, sys.argv[2:]))
