"""Reconstruct local stage-area relationships from independent USGS surveys."""

import json
import subprocess
from collections import defaultdict
from functools import lru_cache

import numpy as np
from support import DATA, ROOT

BASE = "a614481dee6df596e47a8cbd46e0e7be767c4df4"
REGION = ROOT / "regions/mississippi-atchafalaya"
WAX, MORGAN = "07381590", "07381600"
ARMS = {
    WAX: ("wax-lake-outlet", "wax-to-bay"),
    MORGAN: ("lower-atch-mc", "mc-to-bay"),
}
FT = 0.3048
REFERENCE = 1.0  # metres NAVD88


@lru_cache
def original():
    target = (REGION / "tidal.json").relative_to(ROOT).as_posix()
    return subprocess.check_output(["git", "show", f"{BASE}:{target}"], cwd=ROOT)


def rows(file, site):
    data = json.loads(file.read_bytes())
    if any(x["rel"] == "next" for x in data["links"]):
        raise ValueError("incomplete file: " + str(file))
    for f in data["features"]:
        x = f["properties"]
        if x["monitoring_location_id"] != "USGS-" + site:
            raise ValueError(file)
        yield x


def zero(folder, site):
    meta = json.loads((folder / f"meta-{site}.json").read_bytes())
    x = meta["properties"]
    if x["vertical_datum"] != "NAVD88" or meta["id"] != "USGS-" + site:
        raise ValueError(site)
    return float(x["altitude"]) * FT


def visits(folder, site, recent=False):
    offset = zero(folder, site)
    stages = defaultdict(list)
    for x in rows(DATA / "third" / f"gauge{site}.json", site):
        if (
            x["reading_type"] == "MeanGageHeight"
            and x["parameter_code"] == "00065"
            and x["unit_of_measure"] == "ft"
            and x["value"]
            and (
                x["approval_status"] == "Approved"
                or (recent and x["approval_status"] == "Provisional")
            )
        ):
            k = x["field_visit_id"]
            h = float(x["value"]) * FT + offset
            stages[k].append(h)
    group = defaultdict(list)
    for x in rows(DATA / "more" / f"section{site}.json", site):
        k = x["field_visit_id"]
        if (
            x["channel_measurement_type"] != "adcp"
            or not (
                ("2026" <= x["time"] < "2027")
                if recent
                else ("2015" <= x["time"] < "2026")
            )
            or k not in stages
            or not x["channel_area"]
            or not x["channel_width"]
        ):
            continue
        if x["channel_area_unit"] != "ft^2" or x["channel_width_unit"] != "ft":
            raise ValueError(site)
        w = float(x["channel_width"]) * FT
        a = float(x["channel_area"]) * FT**2
        if w > 0 and a > 0:
            group[k].append([int(x["time"][:4]), np.median(stages[k]), w, a])
    # A field crew may make multiple traversals on a visit. Count that visit once.
    return np.array([np.median(v, axis=0) for v in group.values()]).T


def anchors(folder):
    result = {}
    for site in ARMS:
        year, h, w, a = visits(folder, site)
        fit = year < 2022
        result[site] = dict(
            visits=int(fit.sum()),
            zero_m=zero(folder, site),
            width_m=float(np.median(w[fit])),
            depth_m=float(np.median((a / w - h + REFERENCE)[fit])),
        )
    return result


def area(section, level):
    z, w = map(np.array, (section["z"], section["w"]))
    h = np.r_[z[z < level], level]
    return np.trapezoid(np.interp(h, z, w), h)


def adjust(sec, anchor, weight):
    if weight == 0:
        return
    z, w = map(np.array, (sec["z"], sec["w"]))
    old_width = np.interp(REFERENCE, z, w)
    old_depth = area(sec, REFERENCE) / old_width
    scale = 1 + weight * (anchor["depth_m"] / old_depth - 1)
    width = old_width + weight * (anchor["width_m"] - old_width)
    if not 0 < width < w[-1] or scale <= 0:
        raise ValueError("reference width or depth outside banks")
    # Insert a knot at the survey reference elevation. Preserve the old shape
    # below it, then blend back to the fixed high banks without a width jump.
    below = z < REFERENCE
    above = z > REFERENCE
    new_z = np.r_[REFERENCE + (z[below] - REFERENCE) * scale, REFERENCE, z[above]]
    new_w = np.r_[
        w[below] * width / old_width,
        width,
        width + (w[above] - old_width) * (w[-1] - width) / (w[-1] - old_width),
    ]
    new_z, new_w = np.round(new_z, 3), np.round(new_w, 3)
    # Two symmetric side slopes, including the bottom width just once.
    p = new_w[0] + np.r_[0, np.cumsum(np.hypot(np.diff(new_w), 2 * np.diff(new_z)))]
    for key, values in zip(
        ("z", "w", "p"), (new_z, new_w, np.round(p, 3)), strict=True
    ):
        if not np.all(np.diff(values) > 0) or not np.isfinite(values).all():
            raise ValueError(key)
        sec[key] = values.tolist()


def network(targets, power, paired=False):
    built = json.loads(original())
    if power is None:
        return built
    by_id = {c["id"]: c for c in built["channels"]}
    for site, (up, down) in ARMS.items():
        if site == MORGAN and not paired:
            continue
        for cid in (up, down):
            c = by_id[cid]
            for s in c["sections"]:
                f = s["at_m"] / c["length_m"]
                if cid == down:
                    f = 1 - f
                if power == "cut":
                    # Approximate the excavated corridor on the existing ~3 km
                    # grid. Taper back to the unchanged split and offshore end.
                    transition_m = 8647.6 if cid == up else 15030.5
                    weight = min(1.0, f * c["length_m"] / transition_m)
                else:
                    weight = f**power
                adjust(s, targets[site], weight)
        for key in ("z", "w", "p", "banks_m"):
            if by_id[up]["sections"][-1][key] != by_id[down]["sections"][0][key]:
                raise ValueError("gauge sections must agree")
    return built


def check_areas(folder, built, recent=False):
    by_id = {c["id"]: c for c in built["channels"]}
    result = {}
    for site, (up, _) in ARMS.items():
        sec = by_id[up]["sections"][-1]
        year, h, w, a = visits(folder, site, recent)
        test = year >= 2022
        da = [area(sec, v) for v in h[test]] - a[test]
        dw = np.interp(h[test], sec["z"], sec["w"]) - w[test]
        result[site] = dict(
            n=int(test.sum()),
            area_rmse_m2=float(np.mean(da**2) ** 0.5),
            width_rmse_m=float(np.mean(dw**2) ** 0.5),
        )
    return result
