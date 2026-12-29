"""Independent 20 m bed profiles and mean-surface accounting on the old route."""

from copy import deepcopy

import numpy as np
from scipy import ndimage
from zeenetwork import component

from audit import channel as inventory
from terrain import X0, Y0, bed, component_wet, path_coordinates

END = "os-stavenisse-marollegat"
KOM = "oosterschelde-kom-pool"
TRUE = np.array([72005.0, 388404.0])
# North/south topology ablation only. Do not use this synthetic route with
# its inherited geometry as a replacement network.
INNER_AXIS = np.array(
    [
        [53562, 405814],
        [53100, 403800],
        [55300, 400500],
        [55800, 397800],
        [57500, 395400],
        [60500, 394200],
        [63600, 393100],
        [66700, 392500],
        [67800, 391000],
        [68100, 389900],
        [69600, 389500],
        TRUE,
    ]
)
MODES = ("whole", "deepest", "mobile")
CONTRASTS = ("topology", "topology_length")


def sample(z, water, c, s):
    xy = path_coordinates(c)
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]

    def at(d):
        return np.array([np.interp(d, a, v) for v in xy.T])

    p = s["at_m"] / c["length_m"] * a[-1]
    tangent = at(p + 500) - at(p - 500)
    normal = np.array([-tangent[1], tangent[0]]) / np.linalg.norm(tangent)
    offsets = np.arange(-2590, 2600, 20)
    inds = np.floor((at(p) + offsets[:, None] * normal - [X0, Y0]) / 20).astype(int)
    rows, cols = inds[:, 1], inds[:, 0]
    assert (rows >= 0).all() and (cols >= 0).all()
    assert (rows < z.shape[0]).all() and (cols < z.shape[1]).all()
    sections = z[rows, cols]
    mask = water[rows, cols]
    return sections, mask


def profile(levels):
    assert np.isfinite(levels).all() and levels.max() < 0.0 and levels.min() < -3.0
    bottom = np.floor(4 * levels.min()) / 4 - 0.25
    z = np.r_[np.arange(bottom, 0.1, 0.25), 4.0]
    widths = 20 * np.clip((z[:, None] - levels[None, :]) / 0.25 + 0.5, 0.0, 1.0).sum(
        axis=1
    )
    widths[z >= 0] = 20.0 * len(levels)
    perimeter = np.r_[0.0, np.cumsum(np.hypot(np.diff(widths), 2 * np.diff(z)))]
    return {
        "z": z.tolist(),
        "w": widths.tolist(),
        "p": perimeter.tolist(),
        "bank_to_bank_m": 20.0 * len(levels),
    }


def make(reach, z, mask, kind):
    out = deepcopy(reach)
    rows = []
    for site in out["sections"]:
        d = site["at_m"]
        vector, wet = sample(z, mask, reach, site)
        if kind == "deepest":
            components, n = ndimage.label(wet)
            assert n > 0
            j = np.argmin(np.where(wet, vector, np.inf))
            wet &= components == components[j]
        if kind == "mobile":
            wet &= vector < -4.0
        assert wet.sum() >= 3
        values = vector[wet]
        section = profile(values)
        rows.append(
            {
                "distance_m": d,
                "reference_width_m": section["bank_to_bank_m"],
                "raw_area_m2": -20 * values.sum(),
                "lowest_m": min(values),
            }
        )
        site.clear()
        site.update(at_m=d, **section)
    return out, rows


def split(c, kind):
    c["from"] = "os-zierikzee"
    if kind == "topology_length":
        old = c["length_m"]
        c["length_m"] = float(
            np.sum(np.linalg.norm(np.diff(INNER_AXIS, axis=0), axis=1))
        )
        for s in c["sections"]:
            s["at_m"] *= c["length_m"] / old
            if "from_m" in s:
                s["from_m"] *= c["length_m"] / old
        # Preserve station indices at the same modeled endpoints. This length
        # test only changes hydraulics. Its old map is not a proposed geometry.


def variants():
    z, _info = bed()
    water = component_wet(z)
    _cfg, b = component(300)
    [c] = [x for x in b["channels"] if x["id"] == END]
    [p] = [p for p in b["pools"] if p["id"] == KOM]
    old = inventory(c)
    tests = {}
    notes = {}
    for kind in MODES + CONTRASTS:
        try:
            if kind in MODES:
                branch, rows = make(c, z, water, kind)
            else:
                branch = deepcopy(c)
                split(branch, kind)
                rows = []
            new = inventory(branch)
            recalculated = (
                p["area_m2"]
                + old["profiles"]["0.0"]["plan_m2"]
                - new["profiles"]["0.0"]["plan_m2"]
            )
            assert recalculated > 0
            notes[kind] = {
                "state": "runnable",
                "section_samples": rows,
                "reach": new,
                "old_pool_area_m2": p["area_m2"],
                "new_pool_area_m2": recalculated,
                "total_volume_change_m3": new["profiles"]["0.0"]["volume_m3"]
                - old["profiles"]["0.0"]["volume_m3"]
                - (recalculated - p["area_m2"]) * p["bed"],
            }

            def mutate(cfg, built, branch=branch, area=recalculated):
                for i, reach in enumerate(built["channels"]):
                    if reach["id"] == END:
                        built["channels"][i] = deepcopy(branch)
                for edge in cfg["channels"]:
                    if edge["id"] == END:
                        edge["from"] = branch["from"]
                for pools in (cfg["pools"], built["pools"]):
                    for pool in pools:
                        if pool["id"] == KOM:
                            pool["area_m2"] = area

            tests[kind] = mutate
        except AssertionError:
            notes[kind] = {
                "state": "unsupported",
                "reason": "inadequate surveyed, wet or storage support",
            }
    return tests, notes
