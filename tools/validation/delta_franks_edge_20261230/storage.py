"""Audit assumed footprints against hydraulic sections, storage and actual acoustic depths."""

import json
import pickle
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from edge import SURVEY
from fdmr_plugins.dsm2.operated_quality import clock_of
from forms import CHANNELS, LEGACY
from replay import DATES, REFERENCE, digest
from stage import integral


def stats(array):
    v = np.asarray(array, float)
    return {
        "min": float(v.min()),
        "mean": float(v.mean()),
        "max": float(v.max()),
        "mae": float(np.abs(v).mean()),
    }


def pressure(data, nodes, ids, z):
    """Use independent opening stages as a broad envelope, never a measured pool level."""
    seen = {}
    for node in nodes:
        values = []
        for e in data["elements"]:
            if e["id"] not in ids:
                continue
            j = ids.index(e["id"])
            for k, key in enumerate(("up", "down")):
                if e[key] == node:
                    values.append(z[j][:, k])
        if values:
            seen[node] = np.median(values, axis=0)
    if set(seen) != set(nodes):
        raise ValueError("An opening has no adjacent channel")
    return np.stack(list(seen.values()))


def compare(inputs, w, dest):
    geo = json.loads((dest / "geometry.json").read_bytes())
    sweep = json.loads((dest / "soundings.json").read_bytes())
    meta = geo["receipt"]
    archive = inputs / "extract.zip"
    assert (
        digest(archive) == meta["paths_sha256"]
        and digest(SURVEY) == sweep["receipt"]["soundings"]["sha256"]
    )
    with ZipFile(archive) as zf:
        data = json.loads(zf.read("geometry.json"))
    area = meta["area_m2"]
    heights = sweep["receipt"]["soundings"]["wet_bin_depth_m"]
    compare = {
        "prism_at_zero_m3": -area * meta["bottom_m"],
        "survey_bin_estimate_m3": area * heights,
        "terrain": {},
        "dates": {},
    }
    seen = {}
    legacy = json.loads(LEGACY.read_bytes())
    for date in DATES:
        p = (w if date == "11-19" else w / date) / "network.pickle"
        assert digest(p) == legacy[date]["runs"]["7"]["water"]
        with p.open("rb") as stream:
            g, water, ch, z = pickle.load(stream)
        j = g.pool_names.index("franks_tract")
        u = pressure(data, meta["opening_ids"], g.channel_ids, z)
        pool = water.pool_volume[:, j].astype(float)
        issue = json.loads(REFERENCE.read_bytes())["inputs"][date]["issue"]
        relevant = clock_of(g, water) > issue
        u = u[:, relevant]
        pool = pool[relevant]
        section, vals = {}, {}
        for n in CHANNELS:
            pos = g.channel_ids.index(n)
            pair = ch[pos][4]
            length = g.net.length[pos]
            for h in (0.0, 0.5):
                top = np.mean([np.interp(h, s[0], s[1]) for s in pair])
                volume = np.mean([integral(s[0], s[1], h) for s in pair])
                section.setdefault(h, {})[str(n)] = {
                    "surface_m2": float(top * length),
                    "volume_m3": float(volume * length),
                }
            vals[str(n)] = {
                "levels_m": stats(z[pos][relevant]),
                "volume_m3": stats(water.volume[relevant, pos]),
            }
        if seen:
            assert section == seen
        else:
            seen = section
        stage = np.median(u, axis=0)
        implied_floor = pool / area - stage
        spread = u.max(axis=0) - u.min(axis=0)
        proxies = {}
        for tag, bed in {
            "nominal": -meta["bottom_m"],
            "survey_bins": heights,
            "cost": geo["audit"]["cost"]["measured_m3"] / area,
        }.items():
            lev = pool / area - bed
            proxies[tag] = {
                "relative_to_openings_m": stats(lev - stage),
                "inside_envelope": float(
                    ((lev >= u.min(axis=0)) & (lev <= u.max(axis=0))).mean()
                ),
            }
        compare["dates"][date] = {
            "working_surface_m2": area,
            "channel": vals,
            "storage_m3": stats(pool),
            "opening_range_m": stats(spread),
            "median_level_m": stats(stage),
            "constant_area_apparent_depth_at_zero_m": stats(implied_floor),
            "estimates": proxies,
        }
    compare["channel_tables"] = {str(h): v for h, v in seen.items()}
    for name, ref in {**geo["audit"], **sweep["audit"]}.items():
        h = ref["level"]
        pet = ref["measured_m3"]
        channels = ref["branches"]
        target = seen[h]
        deltas = {}
        for key, r in channels.items():
            a = target[key]["surface_m2"]
            v = target[key]["volume_m3"]
            deltas[key] = {
                "area_fraction": r["exclusive_m2"] / a,
                "volume_fraction": r["exclusive_m3"] / v,
                "mean_depth_difference_m": v / a
                - r["exclusive_m3"] / r["exclusive_m2"],
            }
        compare["terrain"][name] = {
            "terrain_mean_depth_m": pet / ref["reserved_m2"],
            "prism_depth_difference_m": h - meta["bottom_m"] - pet / ref["reserved_m2"],
            "bin_depth_difference_m": h + heights - pet / ref["reserved_m2"],
            "coverage": deltas,
        }
    return compare


if __name__ == "__main__":
    a, b, c = map(Path, sys.argv[1:])
    result = compare(a, b, c)
    (c / "storage.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(result["channel_tables"])
    for day, l in result["dates"].items():
        print(
            day,
            l["constant_area_apparent_depth_at_zero_m"],
            l["opening_range_m"],
            l["estimates"],
        )
    print(result["terrain"])
