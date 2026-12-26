"""Test whether the single model reach chokes flow through the fan of distributaries."""

import json
import subprocess
from functools import lru_cache

import numpy as np
import sections
from support import ROOT

BASE = "46415202e930e60d36b22ffc6aa4a61957d2b2b1"
REGION = sections.REGION
BAY = "wax-to-bay"


@lru_cache
def original():
    return subprocess.check_output(
        ["git", "show", BASE + ":regions/" + REGION.name + "/tidal.json"], cwd=ROOT
    )


def targets(folder):
    fit = sections.anchors(folder)
    year, h, w, a = sections.visits(folder, sections.WAX)
    train = (year >= 2022) & (year < 2024)
    fit[sections.WAX].update(
        visits=int(train.sum()),
        depth_m=float(np.median((a / w - h + 1)[train])),
        width_m=float(np.median(w[train])),
    )
    return fit


def shape(target, fan_width):
    # The old cut and its reference stage are kept. A single terminal
    # width stands in for the distributaries that conduct water in parallel.
    base = json.loads(original())
    if target:
        fresh = sections.network(target, "cut")
        for c, new in zip(base["channels"], fresh["channels"], strict=True):
            if c["id"] in sections.ARMS[sections.WAX]:
                assert c["id"] == new["id"]
                c["sections"] = new["sections"]
    if not fan_width:
        return base
    c = next(c for c in base["channels"] if c["id"] == BAY)
    end = c["sections"][-1]
    factor = fan_width / np.interp(1, end["z"], end["w"])
    apex = c["sections"][6]["at_m"]
    for s in c["sections"]:
        if s["at_m"] <= apex:
            continue
        blend = (s["at_m"] - apex) / (c["length_m"] - apex)
        w = np.round(np.array(s["w"]) * (1 + blend * (factor - 1)), 3)
        p = w[0] + np.r_[0, np.cumsum(np.hypot(np.diff(w), 2 * np.diff(s["z"])))]
        s["w"], s["p"] = w.tolist(), np.round(p, 3).tolist()
        s["banks_m"] = [-float(w[-1]) / 2, float(w[-1]) / 2]
    return base


def area_checks(folder, built):
    c = next(c for c in built["channels"] if c["id"] == BAY)
    sec = c["sections"][0]
    out = {}
    for recent in (False, True):
        y, h, w, a = sections.visits(folder, sections.WAX, recent)
        keep = y >= 2024
        e = np.array([sections.area(sec, z) for z in h[keep]]) - a[keep]
        out["2026" if recent else "2024-25"] = dict(
            n=len(e), rmse_m2=float(np.mean(e**2) ** 0.5)
        )
    return out


def compound(sec, ratio=4):
    # At the reference level preserve wide-channel Manning conveyance
    # (width * depth**(5/3)) when narrowing the permanently flooded part.
    z, w = np.array(sec["z"]), np.array(sec["w"])
    low = z < 1
    core_z = np.r_[1 + (z[low] - 1) * ratio**0.6, 1.0, 4.0]
    core_w = np.r_[w[low], np.interp([1.0, 4.0], z, w)] / ratio
    levels = np.r_[core_z, np.arange(41, 51) / 10, np.arange(55, 101, 5) / 10]
    widths = np.interp(
        levels, np.r_[core_z, 5.0, 10.0], np.r_[core_w, np.interp(5, z, w), w[-1]]
    )
    levels, widths = np.round(levels, 3), np.round(widths, 3)
    perimeter = (
        widths[0] + np.r_[0, np.cumsum(np.hypot(np.diff(widths), 2 * np.diff(levels)))]
    )
    # Add core and overbank conveyances. Using the entire inundated bank
    # as friction against deep water would cause a spurious drop at bankfull.
    cut = len(core_z) - 1
    area = np.r_[0, np.cumsum(0.5 * (widths[1:] + widths[:-1]) * np.diff(levels))]
    a = area[cut] + (levels[cut + 1 :] - 4) * widths[cut]
    b = area[cut + 1 :] - a
    k = a * (a / perimeter[cut]) ** (2 / 3) + b * (
        b / (perimeter[cut + 1 :] - perimeter[cut])
    ) ** (2 / 3)
    perimeter[cut + 1 :] = area[cut + 1 :] * (area[cut + 1 :] / k) ** 1.5
    sec.update(z=levels.tolist(), w=widths.tolist(), p=np.round(perimeter, 3).tolist())
    if not all(np.all(np.diff(sec[key]) > 0) for key in ("z", "w", "p")):
        raise ValueError("nonmonotone section")


def revised(target, w=350, ratio=4):
    built = shape(target, w)
    if ratio:
        channel = next(c for c in built["channels"] if c["id"] == "atch-morg-basin")
        for sec in channel["sections"]:
            compound(sec, ratio)
    return built


def package(target):
    # Keep earlier effective sections for simulations preceding the surveys.
    built = revised(target)
    old = json.loads(original())
    for c, before in zip(built["channels"], old["channels"], strict=True):
        if c != before:
            if c["id"] not in {BAY, "wax-lake-outlet", "atch-morg-basin"}:
                raise ValueError(c["id"])
            c["section_vintage"] = {
                "from_utc": "2024-01-01T00:00:00Z",
                "earlier": before["sections"],
            }
    return built
