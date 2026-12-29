"""Hold the spatial survey operator fixed while refining the hydraulic mesh."""

import itertools
from functools import lru_cache
from unittest.mock import patch

import numpy as np

import branches
import profiled
from flats import positive
from harness import save
from profiled import (
    CELLSIZE,
    CUTS,
    LEVELS,
    characteristics,
    distance,
    endpoints,
    identity,
    lonlat,
    profile,
    volume,
)
from qualification import STEPS, evaluate, files, read, refinement
from trials import suite


def split_table(a, b):
    z = np.union1d(a["z"], b["z"])

    def curve(k):
        return np.mean(
            [np.interp(z, section["z"], section[k], left=0.0) for section in (a, b)],
            axis=0,
        )

    table = {
        "z": z.tolist(),
        "w": curve("w").tolist(),
        "p": curve("p").tolist(),
        "at_m": 0.5 * (a["at_m"] + b["at_m"]),
    }
    table["bank_to_bank_m"] = characteristics(table, 0.0)[1]
    return table


def dense(channels):
    new = []
    for source in channels:
        sections = source["sections"]
        out = []
        for a, b in itertools.pairwise(sections):
            out.extend([a, split_table(a, b)])
        out.append(sections[-1])
        trial = {**source, "sections": out}
        for h in LEVELS:
            before = volume([source], [], h)
            after = volume([trial], [], h)
            assert max(abs(before[k] - after[k]) for k in before) < 1.0e-4
        new.append(trial)
    return new


def fixed(key, xy, bed, s, dx):
    start, end = endpoints(key)
    length = distance(xy)[-1]
    n = max(2, round(length / dx))
    step = length / n
    positions = np.linspace(0, length, n + 1)
    weights = np.maximum(0.0, 1.0 - np.abs(positions[:, None] - s[None, :]) / 3000.0)
    dxs = np.full(n + 1, step)
    dxs[[0, -1]] *= 0.5
    norm = dxs @ weights
    assert np.all(norm > 0)
    sections = []
    for j, at in enumerate(positions):
        keep = weights[j] > 0.0
        width = CELLSIZE * weights[j, keep] / norm[keep]
        section = profile(bed[keep], width)
        a, w = characteristics(section, 0.0)
        assert a > 0 and w > 0 and section["z"][0] < -3.0
        section.update(at_m=at, bank_to_bank_m=w)
        sections.append(section)
    return {
        "id": "os-zs-" + key,
        "from": identity(start),
        "to": identity(end),
        "coords": [lonlat(*p) for p in xy],
        "length_m": length,
        "sections": sections,
        "unsurveyed_m": 0.0,
    }


def label(cut):
    return f"braid{cut}" + ("finite" if cut else "full")


@lru_cache(maxsize=15)
def scene(design, cut, spacing):
    original, pools = positive("braid", cut, 1500)
    if design == "bisect":
        return dense(original), pools
    if design == "builtin":
        source, _ = profiled.build("braid", cut, spacing)
        return source, pools
    if design == "footprint":
        with patch.object(profiled, "build_channel", fixed):
            source, _ = profiled.build("braid", cut, spacing)
        return source, pools
    raise ValueError(design)


def geometry():
    result = {}
    for design, dx in (
        ("builtin", 1500),
        ("builtin", 750),
        ("bisect", 750),
        ("footprint", 1500),
        ("footprint", 750),
    ):
        for cut in CUTS:
            sources, pools = scene(design, cut, dx)
            channels = {}
            for j, channel in enumerate(sources, 1):
                section = channel["sections"]
                area = np.array([characteristics(s, 0.0)[0] for s in section])
                width = np.array([characteristics(s, 0.0)[1] for s in section])
                channels[channel["id"]] = {
                    "index": j,
                    "station_m": [s["at_m"] for s in section],
                    "effective_depth_m": (area / width).tolist(),
                    "area_m2": area.tolist(),
                    "minimum_area_m2": area.min(),
                    "max_adjacent_factor": np.exp(np.max(abs(np.diff(np.log(area))))),
                }
            stats = {str(h): volume(sources, pools, h) for h in LEVELS}
            assert abs(stats["0.0"]["total_area_m2"] - 313794400.0) < 1.0e-3
            assert abs(stats["0.0"]["total_m3"] - 2769778168.0) < 1.0
            result[f"{design}_{dx}_{cut}"] = {"channels": channels, "levels": stats}
    save("footprint-inputs", result)


def run(period, series, step, gate, spec):
    design, cut, _, spacing = spec

    def graphs(key, width, dx):
        assert key == "braid" and width == cut and dx == spacing
        return scene(design, cut, spacing)

    with patch.object(branches, "scenario", graphs):
        return branches.run(period, series, step, gate, ("braid", cut, 1, spacing))


def check():
    outcome = {}
    for cut in CUTS:
        before = "braidwet" if cut else "braid"
        for gate in ("current", "geometry", "effective"):
            key = f"{label(cut)}_{gate}"
            for group, new in ((before, "bisect"), ("fixedmesh", "halved")):
                coarse = evaluate(group, files(group), key)
                fine = refinement(coarse, new, key)
                complete = all(
                    "failure" not in read(f"{new}-{period}-{step}")[key]
                    for period in ("continuous", "pia", "ordinary")
                    for step in STEPS
                )
                success = (
                    complete and coarse["full_series_pass"] and fine["full_series_pass"]
                )
                outcome[f"{new}_{key}"] = {
                    "original": coarse,
                    "refined": fine,
                    "complete": complete,
                    "passed": success,
                }
    save("footprint-checks", outcome)
    print("stable and eligible", [k for k, x in outcome.items() if x["passed"]])


if __name__ == "__main__":
    geometry()
    for name, method, dx in (
        ("bisect", "bisect", 750),
        ("fixedmesh", "footprint", 1500),
        ("halved", "footprint", 750),
    ):
        tests = {label(c): (method, c, 1, dx) for c in CUTS}
        suite(name, tests, runner=run, gates=("current", "geometry", "effective"))
    check()
