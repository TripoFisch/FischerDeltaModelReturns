"""Check the cross-group weather residual diagnostic, without station archives."""

import sys
from math import exp
from pathlib import Path
from statistics import correlation, fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import GROUPS, REACH
from records import ROOT, finish, load

WATER = load(ROOT / "coherentbias.json")
MET = ROOT.parent / "delta_marine_air_20261230"
EARLIER = load(MET / "forecasts.json")
JOIN = load(MET / "join-frozen.json")


def common(day, gauge_group, date, model):
    q = WATER["issues"][day]["stations"]
    sites = (
        REACH["issues"][day]["new"]
        if gauge_group == "new"
        else ["cdec:" + s for s in GROUPS[gauge_group]["sites"]]
    )
    daily = [
        v["days"][date][model + 1]
        for s, v in q.items()
        if s in sites and date in v["days"]
    ]
    return fmean(daily) if daily else None


def association(data):
    if len(data) < 3:
        return None
    x, y = zip(*data, strict=True)
    return {
        "days": len(x),
        "mean_driver": fmean(x),
        "warming_bias": fmean(y),
        "same": fmean(a * b > 0 for a, b in data),
        "r": correlation(x, y) if len(set(x)) >= 2 and len(set(y)) >= 2 else None,
    }


def roll(raw, width, g, key, m):
    result = {}
    memory = exp(-0.5)
    for day, site in raw.items():
        data = site["days"][width]
        last = None
        mass = 0
        state = 0
        rows = {"today": [], "yesterday": [], "two_days": []}
        for label, value in data.items():
            output = common(day, g, label, m)
            valid = value["errors"]
            current = valid[key] if valid else None
            if last is not None and output is not None:
                rows["yesterday"].append((last, output))
            if current is not None:
                mass = mass * memory + 1
                state = memory * state + current
                if output is not None:
                    rows["today"].append((current, output))
                    rows["two_days"].append((state / mass, output))
            else:
                mass = state = 0
            last = current
        result[day] = rows
    summaries = {}
    for period in ("today", "yesterday", "two_days"):
        vector = [p for data in result.values() for p in data[period]]
        summaries[period] = association(vector)
    main = "two_days"
    omissions = [
        association([p for d, q in result.items() if d != day for p in q[main]])
        for day in result
    ]
    corr = [v["r"] for v in omissions if v and v["r"] is not None]
    summaries["omit_range"] = [min(corr), max(corr)] if corr else None
    if key == "energy":
        summaries["launches"] = {k: association(v[main]) for k, v in result.items()}
    return summaries


def inspect(folder):
    raw = load(folder / "energybias.json")
    assert raw.keys() == WATER["issues"].keys()
    for d, q in raw.items():
        assert (
            q["issue"] == WATER["issues"][d]["issue"]
            and q["weather"] == EARLIER["runs"][d]["fields_sha256"]
            and q["wind"] == JOIN[d]["series_sha256"]
        )
        assert q["support"] == q["issue"] + 3600 * (332 if d == "11-19" else 334)
        for part in q["days"].values():
            assert list(part) == [str(i + 1) for i in range(14)]
            for record in part.values():
                assert 2 * record["n"] <= record["complete"] <= 3 * record["n"]
                assert bool(record["errors"]) == (record["n"] >= 4)
    result = {}
    names = [
        "energy",
        "air",
        "dew",
        "wind",
        "sun",
        "only_air",
        "only_dew",
        "only_wind",
        "only_cloud",
    ]
    for width in ("1800", "900"):
        view = result[width] = {}
        for g in ("earlier", "additional", "new"):
            view[g] = {
                model: {
                    k: roll(raw, width, g, k, m)
                    for k in (names if model == "physical" else ["energy"])
                }
                for m, model in enumerate(WATER["methods"])
            }
    return result


if __name__ == "__main__":
    finish("energybias", inspect)
