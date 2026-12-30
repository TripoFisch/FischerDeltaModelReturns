"""Compare site and launch evidence to three prior sets on identical support."""

import math
import sys
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "heat216_weather_20261230"))
sys.path.insert(0, str(ROOT.parent / "heat216_residence_20261230"))
from records import PRIOR, load
from thermblocks import contrast as sample
from weather_review import (
    BANDS,
    GROUPS,
    avg,
    contrast,
    decide,
    group_stats,
    groups,
    totals,
)

REACH = load(ROOT / "tidalreach.json")
ROLL = load(PRIOR / "coolwindow.json")
DAILY = load(PRIOR / "cooldonors.json")
BASE = REACH["methods"]


def at(ref, d, s, b, key):
    return ref["issues"][d]["scores"][s][b][1 + ref["methods"].index(key)]


def verify(row, d, s, methods):
    band = row["band"]
    assert set(band) == set(BANDS) | {"day_14"}
    assert band["all"][0] == sum(
        band[b][0] for b in ("day_one", "days_2_7", "days_8_14") if band[b]
    )
    for e, m, b in zip(band["all"][1:], row["mae"], row["bias"], strict=True):
        assert abs(b) <= m + 1e-10 <= e + 2e-10
    key = s.removeprefix("cdec:")
    for b, v in band.items():
        if v:
            assert (
                len(v) == 1 + len(methods)
                and v[0] > 0
                and all(math.isfinite(z) and z >= 0 for z in v)
            )
        if s in REACH["issues"][d]["new"]:
            r = REACH["issues"][d]["new"][s]["scores"][b]
            control = [r["n"], *r["rmse"]] if r else None
        elif b != "day_14":
            r = ROLL["issues"][d]["scores"][key][b]
            control = (
                [
                    r[0],
                    *(at(ROLL, d, key, b, x) for x in ("channel", "hold", "damped")),
                    at(DAILY, d, key, b, "daily0"),
                    at(ROLL, d, key, b, "daily0"),
                ]
                if r
                else None
            )
        else:
            continue
        assert (v is None) == (control is None)
        if v:
            assert len(control) == 1 + len(BASE) and v[0] == control[0]
            assert max(abs(v[i] - u) for i, u in enumerate(control)) < 1e-7
    return key


def unpack(raw, modes):
    methods = raw["methods"]
    assert methods == BASE + list(modes) and len(set(methods)) == len(methods)
    assert (
        raw["archive"] == REACH["archive"]
        and raw["issues"].keys() == REACH["issues"].keys()
    )
    base = {"methods": methods, "issues": {}}
    extra = {}
    for d, entry in raw["issues"].items():
        earlier = ROLL["issues"][d]
        link = REACH["issues"][d]
        assert (
            entry["receipt"] == link["meta"]["extended"]
            and entry["issue"] == link["meta"]["issue"]
        )
        assert set(entry["sites"]) == {"cdec:" + s for s in earlier["scores"]} | set(
            link["new"]
        )
        table = {}
        for s, item in entry["sites"].items():
            row = item["scores"]
            k = verify(row, d, s, methods)
            if s in link["new"]:
                extra.setdefault(s, {})[d] = row["band"]
                continue
            table[k] = row["band"] | {
                kind: [row["band"]["all"][0], *row[kind]] for kind in ("mae", "bias")
            }
        base["issues"][d] = {"scores": table}
    return base, extra


def individual(extra, methods, modes):
    report = {}
    for k, dates in extra.items():
        by_date = {
            d: dict(zip(methods, r["all"][1:], strict=True)) for d, r in dates.items()
        }
        report[k] = {
            "starts": len(dates),
            "n": sum(r["all"][0] for r in dates.values()),
            "full": avg(list(by_date.values())),
            "late": avg(
                [
                    dict(zip(methods, r["days_8_14"][1:], strict=True))
                    for r in dates.values()
                    if r["days_8_14"]
                ]
            ),
            "matched": {
                m: {
                    "wins": sum(
                        row[m] < min(row["hold"], row["channel"])
                        for row in by_date.values()
                    ),
                    "rolling": sample(
                        [row[m] - row["rolling"] for row in by_date.values()]
                    ),
                }
                for m in modes
            },
        }
    return report


def compare(raw, modes):
    base, extra = unpack(raw, modes)
    g = groups(base)
    for group in g:
        for b in ("day_14", "mae", "bias"):
            g[group][b] = group_stats(base, group, b)
    result = totals(g)
    for group, row in g.items():
        stats = row["all"]
        old = {
            d: fmean(
                at(ROLL, d, s, "all", "previous")
                for s in GROUPS[group]["sites"]
                if s in ROLL["issues"][d]["scores"]
            )
            for d in stats["launch"]
        }
        result[group].update(
            launch=stats["launch"],
            site=stats["site"],
            previous=fmean(old.values()),
            tests={},
        )
        for m in modes:
            checks = decide(g, group, m)
            controls = {k: contrast(stats, m, k) for k in ("rolling", "daily")}
            paired = {
                key: sample(
                    [
                        r[m] - (old[d] if key == "previous" else r[key])
                        for d, r in stats["launch"].items()
                    ]
                )
                for key in ("hold", "channel", "rolling", "previous")
            }
            cond = checks["criteria"]
            cond["rolling"] = controls["rolling"]["mean"] < 0
            cond["daily"] = controls["daily"]["mean"] < 0
            cond["previous"] = paired["previous"]["mean"] < 0
            cond["rolling_omission"] = (
                max(controls["rolling"][k] for k in ("date_omission", "site_omission"))
                < 0
            )
            cond["interval"] = all(r["central_95"][1] < 0 for r in paired.values())
            if group == "additional":
                cond["fixed_rolling"] = (
                    g["fixed"]["all"]["mean"][m] < g["fixed"]["all"]["mean"]["rolling"]
                )
            checks.update(paired=paired, controls=controls, passes=all(cond.values()))
            result[group]["tests"][m] = checks
    result["new"] = individual(extra, raw["methods"], modes)
    return result
