"""The Woodland inputs, model arms and independent controls."""

from functools import lru_cache
import numpy as np
from scipy.ndimage import distance_transform_edt
from shelfcalc import partitions, learn
from geometry216 import masks
from banks216 import majority, score
from activation216 import upscale
from capacity import components
from fringe_core import reach, fit_patch, paint


@lru_cache(maxsize=1)
def survey():
    groups, z, static = partitions()
    core = groups["shelf"] >= 0
    _, m = masks()
    assert not np.any(m["barrier"] & upscale(core))
    dist = distance_transform_edt(~m["tule"])[1::3, 1::3]
    return dict(
        groups=groups,
        core=core,
        z=z,
        static=static,
        channel=m["tule"],
        barrier=m["barrier"],
        distance=dist,
    )


def upper(exclude):
    available = [
        r
        for t, r in components()[0].items()
        if t[:4] < "2020" and t[:4] != exclude and r["positive"]
    ]
    lower = [row["stage"] for row in available if row["spill"] is None]
    upper = [row["stage"] for row in available if row["spill"] is not None]
    assert len(lower) >= 4 and len(upper) >= 2 and min(upper) > max(lower)
    return dict(bank=max(lower), parallel=min(upper))


def train(records, exclude):
    rows = sorted(records)
    assert max(rows) < "2020" and all(key[:4] != exclude for key in rows)
    terrain = survey()
    groups, core = terrain["groups"], terrain["core"]
    h = np.array([records[k]["stage"] for k in rows])
    ok, water = (np.stack(k) for k in zip(*(records[d]["qa"] for d in rows)))
    persistence = ((ok & water).sum(axis=0) + 1) / (ok.sum(axis=0) + 2)
    distance = terrain["distance"]
    keys = {
        "frequency": [-persistence, distance],
        "channel": [distance],
        "wetland": [-(groups["land"] % 3), -persistence, distance],
    }
    patches = {}
    for origin, name in [("one", "shelf"), ("two", "sides")]:
        parts = groups[name]
        for style, features in keys.items():
            model = origin + "_" + style
            patches[model] = [
                fit_patch(h, ok, water, parts == k, features, 0.65)
                for k in np.unique(parts[core])
            ]
    controls = {name: learn(records, groups[name]) for name in ("block", "combined")}
    return dict(controls=controls, patches=patches, cut=upper(exclude))


def place(area, base, pred):
    """The outer map remains exactly unchanged, even in the contact comparison."""
    g = survey()
    wanted = np.where(area, pred, base)
    direct = majority(wanted)
    protected = reach(wanted, g["channel"], g["barrier"])
    checked = majority(np.where(area, protected, base))
    assert not np.any(checked & ~direct)
    return direct, checked


def infer(fitted, h, q):
    terrain = survey()
    core = terrain["core"]
    base = terrain["z"] < h
    result = {"static": terrain["static"], "original": majority(base)}
    for name, limits in fitted["controls"].items():
        result[name] = np.where(core, limits < h, result["original"])
        result["switch_" + name] = result["original"] if q > 100.0 else result[name]
    fine = upscale(core)
    for arm, patches in fitted["patches"].items():
        proposal = upscale(paint(core.shape, patches, h))
        maps = place(fine, base, proposal)
        for branch, mask in zip(("visible", "routed"), maps):
            key = arm + "_" + branch
            result[key] = mask
            for rule, at in fitted["cut"].items():
                result[key + "_" + rule] = result["original"] if h >= at else mask
    for key, mask in result.items():
        assert key == "static" or not np.any((mask != result["original"]) & ~core)
    return result


def judge(rows, predictions):
    result = {}
    for date, row in rows.items():
        result[date] = dict(
            q=row["discharge"], stage=row["stage"], sensor=row["sensor"], errors={}
        )
        for attr in ("qa", "spectral"):
            if attr in row:
                result[date]["errors"][attr] = {
                    k: score(*row[attr], mask)[:5]
                    for k, mask in predictions[date].items()
                }
    return result


def excluded(data):
    arms = {}
    gates = {}
    for year in sorted(set(k[:4] for k in data)):
        ref = {k: r for k, r in data.items() if k[:4] != year}
        model = train(ref, year)
        gates[year] = model["cut"]
        for k, r in data.items():
            if k.startswith(year):
                arms[k] = infer(model, r["stage"], r["discharge"])
    return arms, gates


def report(cases):
    overall = {}
    for k in ("early", "modern", "low", "moderate", "high", "broad", "all"):
        subset = {
            d: r
            for d, r in cases.items()
            if k == "all"
            or (k == "early" and d[:4] < "2015")
            or (k == "modern" and d[:4] >= "2015")
            or (k == "low" and r["q"] < 50.0)
            or (k == "moderate" and 50.0 <= r["q"] <= 500.0)
            or (k == "high" and r["q"] > 100.0)
            or (k == "broad" and r["q"] > 500.0)
        }
        summary = overall[k] = {}
        for op in ("qa", "spectral"):
            group = [r["errors"][op] for r in subset.values() if op in r["errors"]]
            if not group:
                continue
            summary[op] = dict(
                n=len(group),
                pixels=sum(t["original"][0] for t in group),
                wrong={arm: sum(t[arm][4] for t in group) for arm in group[0]},
            )
    accepted = []
    for key in overall["all"]["qa"]["wrong"]:
        passed = True
        for op in ("qa", "spectral"):
            e = overall["all"][op]["wrong"]
            for baseline in ("static", "original", "switch_block"):
                changes = [
                    r["errors"][op][baseline][4] - r["errors"][op][key][4]
                    for r in cases.values()
                    if op in r["errors"]
                ]
                passed &= e[key] < e[baseline] and sum(changes) > max(changes)
            for group in ("high", "moderate"):
                t = overall[group][op]["wrong"]
                passed &= t[key] <= t["original"]
        if passed:
            accepted.append(key)
    return overall, accepted
