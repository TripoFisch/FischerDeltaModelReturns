"""Paired checks for the high-flow fork treatment, including all earlier seasons."""

import json
import sys
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from fdmr_plugins import open_network as op
from support import DATA
import fetch
import extra
import freshet
from fork import original, build, REGION
import replay as r

BASE = original()
LIVE = op.load(REGION, "tidal")[1]
SETS = {
    "early": freshet.EARLY,
    "late": freshet.LATE,
    "screen": [d for d in fetch.BLOCKS if d.year == 2024],
    "old": [d for d in fetch.BLOCKS if d.year > 2024],
    "new": extra.BLOCKS,
    "blind": extra.BLIND,
    "weekly": ["2026-12-05", "2026-12-12", "2026-12-19"],
    "continuous": ["2026-12-12"],
}
KEYS = ("control", "updated")


def data(group, day, folder):
    if group in ("weekly", "continuous"):
        x = r.december(DATA / "gauge.zip", day)
        if group == "continuous":
            return (*x[:3], r.stamp("2026-12-05"), x[4], r.stamp("2026-12-26"))
        return x
    d = {
        "old": DATA / "inputs",
        "screen": DATA / "inputs",
        "new": DATA / "extra",
        "blind": DATA / "extra",
    }.get(group, folder)
    return r.season(d, day)


def strata(x, pairs):
    _, q, h, _, a, b = x
    times = np.array(
        sorted(set(range(a, b, 900)) & q[r.WAX].keys() & q[r.MORGAN].keys())
    )
    days = times // r.DAY
    eligible = np.array([d for d in np.unique(days) if (days == d).sum() >= 72])
    # All groups depend on measured daily totals alone. Stage has its own clock.
    high = np.array(
        [pairs["total"][0, days == d].mean() >= 8000 for d in eligible], dtype=bool
    )
    out = {}
    for name, mask in (("high", high), ("low", ~high)):
        if not mask.any():
            continue
        selected = eligible[mask]
        values = {}
        for k, v in pairs.items():
            if k == "share_pp":
                take = mask
            elif k.endswith("_m"):
                sid = r.WAX if k == "wax_m" else r.MORGAN
                t = np.array(sorted(t for t in h[sid] if a <= t < b and t % 300 == 0))
                take = np.isin(t // r.DAY, selected)
            else:
                take = np.isin(days, selected)
            if take.sum():
                values[k] = v[:, take]
        out[name] = values
    return out


def run(arg):
    group, day, folder = arg
    x = data(group, day, folder)
    pairs, info = {}, {}
    for key, built in zip(KEYS, (BASE, LIVE), strict=True):
        values, details = r.run(x, deepcopy(built), True)
        info[key] = details
        pairs[key] = {"all": values} if values else {}
        if values:
            info[key]["scores"] = r.readout(values)
            if group in ("early", "late"):
                pairs[key].update(strata(x, values))
                for band in ("high", "low"):
                    if band in pairs[key]:
                        info[key][band] = r.readout(pairs[key][band])
        elif "excluded" not in details:
            raise ValueError(day)
    left, right = map(pairs.get, KEYS)
    if left.keys() != right.keys() or not left and info["control"] != info["updated"]:
        raise ValueError("coverage mismatch")
    for band, metrics in left.items():
        for k, v in metrics.items():
            if not np.array_equal(v[0], right[band][k][0]):
                raise ValueError("mismatched checks")
    return group, day, pairs, info


def verify(result):
    issues = []
    groups = result["pooled"]
    for key in ("early", "late"):
        if result["periods"][key] < 4:
            issues.append(key + " coverage")
    if groups["high"]["control"]["share_pp"]["n"] < 28 or result["periods"]["high"] < 3:
        issues.append("high coverage")
    for name in (
        "early",
        "late",
        "high",
        "low",
        "all",
        "old",
        "new",
        "blind",
        "weekly",
        "continuous",
        "screen",
    ):
        a, b = map(groups[name].get, KEYS)
        if b["share_pp"]["rmse"] >= a["share_pp"]["rmse"]:
            issues.append(name + " share")
        for k in ("wax", "morgan", "total"):
            strict = k != "total" and name in ("high", "all")
            if (
                b[k]["rmse"] >= a[k]["rmse"]
                if strict
                else b[k]["rmse"] > 1.05 * a[k]["rmse"]
            ):
                issues.append(name + " " + k)
        if name in ("high", "all") and abs(b["wax"]["bias"]) >= abs(a["wax"]["bias"]):
            issues.append(name + " deficit")
        for k in ("wax_m", "morgan_m"):
            if k in a and b[k]["rmse"] > a[k]["rmse"] + 0.05:
                issues.append(name + " " + k)
    return issues


def compare(folder):
    if build(BASE) != LIVE:
        raise ValueError("unexpected production geometry")
    if op.sections_at(LIVE, 0) != op.sections_at(BASE, 0):
        # The provenance tables may differ, but physical channels must match.
        def active(b):
            return [
                {k: v for k, v in c.items() if k != "section_vintage"}
                for c in op.sections_at(b, 0)["channels"]
            ]

        assert active(LIVE) == active(BASE)
    out = {
        "hashes": {
            k: sha256((folder / (k + ".json")).read_bytes()).hexdigest()
            for k, _ in freshet.urls()
        },
        "windows": {},
    }
    kept = {}
    days = set()
    tasks = [(k, str(d), folder) for k, ds in SETS.items() for d in ds]
    with ProcessPoolExecutor(6) as pool:
        for group, day, pairs, info in pool.map(run, tasks):
            out["windows"].setdefault(group, {})[day] = info
            if group not in ("weekly", "continuous"):
                scores = set(
                    range(r.stamp(day) + 8 * r.DAY, r.stamp(day) + 22 * r.DAY, r.DAY)
                )
                assert not days.intersection(scores)
                days.update(scores)
            for key, parts in pairs.items():
                for band, values in parts.items():
                    for g in (
                        [group, "all"]
                        if band == "all" and group in ("early", "late")
                        else [group]
                        if band == "all"
                        else [band]
                    ):
                        kept.setdefault(g, {}).setdefault(key, {})[day] = values
    out["periods"] = {g: len(sets["control"]) for g, sets in kept.items()}
    out["pooled"] = {
        g: {k: r.pool(v) for k, v in sets.items()} for g, sets in kept.items()
    }
    previous = json.loads(
        (Path(__file__).parent.parent / "twentysecond/final.json").read_bytes()
    )
    for g in SETS:
        if g in previous:
            assert out["pooled"][g]["control"] == previous[g]["updated"]["pooled"], g
    out["issues"] = verify(out)
    return out


if __name__ == "__main__":
    result = compare(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
        newline="\n",
    )
    for name, group in result["pooled"].items():
        print(
            name,
            result["periods"][name],
            group["control"]["share_pp"]["n"],
            *[[round(s["rmse"], 3) for s in q.values()] for q in group.values()],
        )
    if result["issues"]:
        raise SystemExit(result["issues"])
