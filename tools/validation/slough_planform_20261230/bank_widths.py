"""Screen the bank shape independently of any observed flow scores."""
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh
from shapely.geometry import shape

from terrain import axes, UTM, LINES, REGION
from get_meter import sha

REACHES = [*range(375, 391), *range(418, 424), 172, 117, 144, 106, 90]
STARTS = ("09-03", "10-03", "11-02")
SCALES = (.5, 1., 2.)


def sample(line, water, size, dx):
    count = 1 + int(np.floor((line.length - 2 * size) / dx))
    if count <= 0:
        return np.array([])
    d = (np.arange(count) - (count - 1) / 2) * dx + line.length / 2
    points = line.interpolate(d)
    center = sh.get_coordinates(points)
    tangent = sh.get_coordinates(line.interpolate(d + size / 2)) - sh.get_coordinates(line.interpolate(d - size / 2))
    mag = np.linalg.norm(tangent, axis=1)
    normal = tangent[:, ::-1] * np.array([-1., 1.]) / np.maximum(mag[:, None], 1.e-8)
    half = 4 * size
    chords = sh.linestrings(np.stack([center - normal * half, center + normal * half], axis=1))
    spans = sh.intersection(chords, water)
    widths = np.full(len(chords), np.nan)
    for i, point in enumerate(points):
        if mag[i] < 1.e-7 or not water.contains(point):
            continue
        for geom in sh.get_parts(spans[i]):
            if geom.geom_type != "LineString" or geom.distance(point) >= 1.e-6:
                continue
            if max(point.distance(sh.Point(c)) for c in geom.coords) < half - 1.e-5:
                widths[i] = geom.length
            break
    return widths


def loss(widths):
    # Do not create a fictitious expansion across a gap in the bank mask.
    relative = (1. / widths) / np.nanmean(1. / widths)
    delta = np.diff(relative)
    finite = delta[np.isfinite(delta)]
    return [float((np.maximum(0., direction * finite)**2).sum()) for direction in (-1., 1.)]


def quality(w, size):
    vals = w[np.isfinite(w)]
    record = dict(samples=len(w), valid=len(vals), reasons=[])
    bad = record["reasons"]
    if len(vals) < 5:
        bad.append("short")
    if len(vals) < .9 * len(w):
        bad.append("gaps")
    if len(vals):
        middle = float(np.median(vals))
        record.update(median_m=middle, min_m=float(vals.min()), max_m=float(vals.max()))
        if not .5 <= middle / size <= 2:
            bad.append("scale")
        if vals.min() < .4 * middle or vals.max() > 2.5 * middle:
            bad.append("outlier")
    if not bad:
        record["forward_reverse"] = loss(w)
    record["widths_m"] = [None if np.isnan(x) else float(x) for x in w]
    return record


def survey(archive, root):
    assert sha(archive) == LINES
    shore = REGION / "display_water.json"
    water = shape(json.loads(shore.read_bytes())["geojson"]["features"][0]["geometry"])
    water = sh.transform(water, UTM, interleaved=False)
    traces = axes(archive, water.envelope)
    dates = {}
    for day in STARTS:
        p = root / (day + ".npz")
        with np.load(p, allow_pickle=False) as net:
            j = [list(net["codes"]).index(k) for k in REACHES]
            dates[day] = dict(digest=sha(p), widths=net["width"][j].tolist(),
                              depths=(net["area"][j] / net["width"][j]).tolist(),
                              lengths=net["length"][j].tolist())
    rows = {}
    for i, k in enumerate(REACHES):
        size = float(np.mean([d["widths"][i] for d in dates.values()]))
        line = traces[k]
        mask = water.intersection(line.envelope.buffer(5 * size))
        sh.prepare(mask)
        row = rows[str(k)] = dict(length_m=line.length, scale_m=size, profiles={})
        for factor in SCALES:
            w = sample(line, mask, size, size * factor)
            row["profiles"][str(factor)] = quality(w, size)
    return dict(archive=LINES, shore=sha(shore), order=REACHES, inputs=dates, stations=rows)


def report(result):
    print("Reach  reference width m   forward/reverse loss by spacing in widths (0.5, 1, 2)")
    for k, row in result["stations"].items():
        data = []
        for p in row["profiles"].values():
            if p["reasons"]:
                data.append("/".join(p["reasons"]))
            else:
                data.append("%.4f/%.4f" % tuple(p["forward_reverse"]))
        print(k, round(row["scale_m"], 2), *data)


if __name__ == "__main__":
    out = survey(Path(sys.argv[1]), Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(json.dumps(out, allow_nan=False, indent=1) + "\n")
    report(out)
