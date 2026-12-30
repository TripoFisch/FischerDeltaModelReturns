"""Rebuild public campaign scores from matched site summaries. Standard library only."""

import json
import math
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
BEFORE = ROOT.parent / "heat216_residence_20261230"
REFERENCE = json.loads((BEFORE / "thermdecay.json").read_bytes())
GROUPS = json.loads((BEFORE / "thermblocks.json").read_bytes())
BANDS = ("all", "hour_one", "day_one", "days_2_7", "days_8_14", "changes")


def load(path):
    return json.loads(path.read_bytes())


def validate(folder, study):
    raw = load(folder / (study + ".json"))
    methods = raw["methods"]
    assert (
        len(methods) == len(set(methods)) and "hold" in methods and "channel" in methods
    )
    assert (
        raw["archive"] == REFERENCE["archive"]
        and raw["issues"].keys() == REFERENCE["issues"].keys()
    )
    for d, entry in raw["issues"].items():
        source = REFERENCE["issues"][d]
        assert entry["meta"]["issue"] == source["issue"]
        assert entry["scores"].keys() == {
            s for s, r in source["stations"].items() if "bands" in r
        }
        for s, row in entry["scores"].items():
            old = source["stations"][s]["bands"]
            assert set(row) == set(BANDS)
            for b, v in row.items():
                if not v:
                    assert old[b] is None
                    continue
                assert len(v) == 1 + len(methods) and v[0] == old[b]["n"]
                assert all(math.isfinite(z) and z >= 0 for z in v)
                for key, x in zip(methods, v[1:], strict=True):
                    if key in ("channel", "hold", "damped", "routine"):
                        assert abs(x - old[b]["rmse"][key]) < 1e-5
    return raw


def avg(records):
    return {k: fmean(r[k] for r in records) for k in records[0]}


def group_stats(raw, group, band):
    sites = set(GROUPS[group]["sites"])
    values = {
        (d, s): r[band]
        for d, entry in raw["issues"].items()
        for s, r in entry["scores"].items()
        if s in sites and r[band]
    }
    scores = {
        k: dict(zip(raw["methods"], v[1:], strict=True)) for k, v in values.items()
    }
    dates = sorted({d for d, s in scores})

    def by_launch(omit=None):
        out = {}
        for d in dates:
            rows = [r for (q, s), r in scores.items() if d == q and s != omit]
            if rows:
                out[d] = avg(rows)
        return out

    launch = by_launch()
    observed = sorted({s for q, s in scores})
    by_site = {s: avg([r for (d, k), r in scores.items() if k == s]) for s in observed}
    omit_launch = {d: avg([r for q, r in launch.items() if q != d]) for d in dates}
    omit_site = {s: avg(list(by_launch(s).values())) for s in observed}
    return {
        "n": sum(v[0] for v in values.values()),
        "pairs": len(values),
        "mean": avg(list(launch.values())),
        "launch": launch,
        "site": by_site,
        "omit_launch": omit_launch,
        "omit_site": omit_site,
    }


def groups(raw):
    result = {}
    for group in ("additional", "fixed", "earlier"):
        rows = {b: group_stats(raw, group, b) for b in BANDS}
        assert rows["all"]["n"] == GROUPS[group]["comparisons"]["all"]["n"]
        result[group] = rows
    return result


def difference(z, candidate, controls):
    return z[candidate] - min(z[k] for k in controls)


def contrast(stats, candidate, *controls):
    def diff(v):
        return difference(v, candidate, controls)

    return {
        "mean": diff(stats["mean"]),
        "dates": sum(diff(v) < 0 for v in stats["launch"].values()),
        "stations": sum(diff(v) < 0 for v in stats["site"].values()),
        "date_omission": max(diff(v) for v in stats["omit_launch"].values()),
        "site_omission": max(diff(v) for v in stats["omit_site"].values()),
    }


def decide(result, group, key, holding="hold", point="damped"):
    g = result[group]
    full = contrast(g["all"], key, "channel", holding)
    week = contrast(g["days_8_14"], key, "channel", holding)
    event = contrast(g["changes"], key, "channel", holding)
    gates = {
        "mean": full["mean"] < 0,
        "week": week["mean"] < 0,
        "event": event["mean"] < 0,
        "launches": full["dates"] >= 5,
        "sites": full["stations"] * 2 > len(g["all"]["site"]),
        "omissions": full["date_omission"] < 0 and full["site_omission"] < 0,
    }
    if point:
        gates["point"] = g["all"]["mean"][key] < g["all"]["mean"][point]
    if group == "additional":
        fixed = result["fixed"]["all"]["mean"]
        gates["fixed"] = fixed[key] < min(
            fixed["channel"], fixed[holding], fixed[point] if point else math.inf
        )
    if group == "earlier":
        old = load(BEFORE / "pondflux-levels.json")["lead"]["all"]["equal"]["pair"]
        gates["original_point"] = g["all"]["mean"][key] < old
    return {
        "full": full,
        "week": week,
        "changes": event,
        "criteria": gates,
        "passes": all(gates.values()),
    }


def totals(result):
    return {
        k: {
            band: {name: v[name] for name in ("n", "pairs", "mean")}
            for band, v in r.items()
        }
        for k, r in result.items()
    }


def campaign(folder, study, cases, controls=None):
    raw = validate(folder, study)
    g = groups(raw)
    out = totals(g)
    for group in ("additional", "earlier"):
        out[group]["tests"] = {
            m: decide(g, group, m, *(controls or {}).get(m, ())) for m in cases
        }
    return raw, out


def finish(study, inspect):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = inspect(ROOT)
    assert result == load(ROOT / (study + "-checks.json"))
    print(study, "scores verified")
