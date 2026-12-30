"""Use the frozen hydraulic channel orientation and the three public points."""
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh
from shapely.geometry import shape

from terrain import axes, UTM, LINES, REGION
from get_meter import DATES, SITES, sha
from meter_audit import parse, times
from fork_grade import score
from fork_pool import combine

REGISTRIES = {
    "SUT": (379, (-121.579166666667, 38.329166666667), (-121.579, 38.32917)),
    "SSS": (383, (-121.586666666667, 38.2847222222222), (-121.587, 38.28472)),
}
MODES = ("base", "earlier", "dsm")
METER = Path(__file__).resolve().parents[1] / "sutter_meter_coverage_20261230/paired.json"


def locate(axis, pt, water):
    s = axis.project(pt)
    a = axis.interpolate(s)
    tang = np.array(axis.interpolate(min(axis.length, s + 25)).coords[0]) - np.array(
        axis.interpolate(max(s - 25, 0.)).coords[0])
    norm = np.array([-tang[1], tang[0]]) / np.linalg.norm(tang)
    line = sh.LineString(np.array(a.coords[0]) + np.array([[-500.], [500.]]) * norm)
    segments = [g for g in sh.get_parts(water.intersection(line))
                if g.geom_type == "LineString" and g.distance(a) < 1.e-6]
    return dict(pin_wet=water.contains(pt), axis_wet=water.contains(a),
                width_m=max([g.length for g in segments], default=None),
                shore_m=pt.distance(water.boundary), offset_m=pt.distance(a),
                along_m=s, fraction=s / axis.length)


def survey(archive, pins):
    assert sha(archive) == LINES
    shore = REGION / "display_water.json"
    water = shape(json.loads(shore.read_bytes())["geojson"]["features"][0]["geometry"])
    water = sh.transform(water, UTM, interleaved=False)
    out = {}
    for name, (k, station, rounded) in REGISTRIES.items():
        p = sh.Point(*UTM(*station))
        lines = axes(archive, p.buffer(5000))
        axis = lines[k]
        a = pins["stations"][name]
        assert abs(axis.length - a["historical_axis"]["length"]) < .01
        pts = {"map": station, "cdec": a["location"][::-1], "reclamation": rounded}
        pos = {}
        for source, xy in pts.items():
            pt = sh.Point(*UTM(*xy))
            r = pos[source] = locate(axis, pt, water)
            r["lon_lat"] = xy
            r["nearby_m_id"] = sorted((other.distance(pt), j) for j, other in lines.items())[:3]
            r["map_distance_m"] = pt.distance(p)
        assert abs(pos["map"]["along_m"] - a["historical_axis"]["projected_m"]) < .01
        out[name] = dict(axis_m=axis.length, channel=k, positions=pos)
    return dict(shore=sha(shore), archive=LINES, pins=sha(METER), sites=out)


def best(endpoints, obs):
    return np.clip(obs, np.min(endpoints, axis=1), np.max(endpoints, axis=1))


def sign_test(flow, q, v):
    valid = np.isfinite(q + v) & (abs(q) > 5.) & (abs(v) > .05) & (q * v > 0)
    conflicts = np.all((flow * q[:, None] < 0.) & (abs(flow) > 5.), axis=1)
    return dict(n=int(valid.sum()), unavoidable=int((conflicts & valid).sum()),
                opposite=int((np.all(flow * q[:, None] < 0., axis=1) & valid).sum()))


def compare(endpoints, z, q, v, fractions):
    valid = np.isfinite(z + q + v)
    q, z = np.where(valid, q, np.nan), np.where(valid, z, np.nan)
    out = {}
    for i, (name, y) in enumerate([("flow", q), ("stage", z)]):
        e = endpoints[:, :, i]
        values = {k: e[:, 0] * (1 - f) + e[:, 1] * f for k, f in fractions.items()}
        if not i:
            values["oracle"] = best(e, y)
        out[name] = score(y, values, bool(i))
    out["signs"] = {k: sign_test(endpoints[s, :, 0], q[s], v[s])
                    for k, s in (("all", slice(None)), ("week1", slice(0, 672)), ("week2", slice(672, None)))}
    return out


def run(archive, private, meter):
    pins = json.loads(METER.read_bytes())
    survey_data = survey(archive, pins)
    results = {}
    for key in DATES:
        t = times(key)
        p = meter / (key + ".json")
        assert sha(p) == pins["pages"][p.name]["sha256"]
        obs, _ = parse(json.loads(p.read_bytes()), t)
        result = results[key] = {}
        with np.load(private / (key + ".npz"), allow_pickle=False) as f:
            np.testing.assert_array_equal(t, f["t"])
            for site in SITES:
                gauges = [obs[site, k] for k in (1, 20, 21)]
                points = survey_data["sites"][site]["positions"]
                fractions = {key: info["fraction"] for key, info in points.items()}
                fractions.update(midpoint=.5, upstream=0., downstream=1.)
                result[site] = {m: compare(f[site + "_" + m], *gauges, fractions) for m in MODES}
    out = {}
    for site in SITES:
        for m in MODES:
            rows = [d[site][m] for d in results.values() if d[site][m]["flow"]["covered"]]
            summary = out[site + "_" + m] = {k: combine([r[k] for r in rows], "all") for k in ("flow", "stage")}
            summary["signs"] = {key: sum(r["signs"]["all"][key] for r in rows) for key in ("n","opposite","unavoidable")}
    return dict(map=survey_data, dates=results, pooled=out)


if __name__ == "__main__":
    print(json.dumps(run(*map(Path, sys.argv[1:])), indent=1, allow_nan=False))
