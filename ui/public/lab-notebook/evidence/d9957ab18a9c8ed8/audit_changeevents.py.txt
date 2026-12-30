"""Compare fixed and changing station masks and symmetric mechanism ordering."""

import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changeevents import BANDS, extract
from point_stats import ADDED, GROUPS, close, read, sample


def split(a, b, c, d):
    temporal = 0.5 * ((c - a) + (d - b))
    before = 0.5 * ((b - a) + (d - c))
    interaction = d - c - b + a
    assert abs(temporal + before - (d - a)) < 1e-9
    return a, d, temporal, before, interaction, d - a


def report(raw, allowed, h, band, medium):
    order = ("baseline", "trial", "persistence", "before", "interaction", "total")
    records = {}
    first = 1 if medium == "reading" else 5
    for date, issue in raw["issues"].items():
        for name, station in issue["sites"].items():
            if name not in allowed:
                continue
            row = station[h][band]
            records[date, name] = (row[0], split(*row[first : first + 4]))
    launches = sorted({d for d, k in records})
    sites = sorted({k for d, k in records})

    def mean(data):
        return dict(
            zip(order, (fmean(v) for v in zip(*data, strict=True)), strict=True)
        )

    trial = {
        k: mean([v for (d, s), (_, v) in records.items() if d == k]) for k in launches
    }
    fixed = {
        k: mean([v for (d, s), (_, v) in records.items() if s == k]) for k in sites
    }
    a = mean([list(x.values()) for x in trial.values()])
    b = mean([list(x.values()) for x in fixed.values()])
    return {
        "n": sum(v[0] for v in records.values()),
        "sites": sites,
        "launch_mean": a,
        "gauge_mean": b,
        "launch": {k: v["total"] for k, v in trial.items()},
        "gauge": {k: v["total"] for k, v in fixed.items()},
        "paired": sample([v["total"] for v in trial.values()]),
    }


def inspect(folder):
    raw = read(folder, "changeevents")
    assert raw == extract()
    common = set.intersection(*(set(item["sites"]) for item in raw["issues"].values()))
    groups = {}
    for group in ("earlier", "additional"):
        allowed = {"cdec:" + s for s in GROUPS[group]["sites"]}
        groups[group] = allowed
        groups[group + "_fixed"] = allowed & common
    assert groups["additional_fixed"] == {"cdec:" + s for s in GROUPS["fixed"]["sites"]}
    groups.update({site: {site} for site in sorted(ADDED)})
    return {
        h: {
            g: {
                m: {b: report(raw, c, h, b, m) for b in BANDS}
                for m in ("reading", "water")
            }
            for g, c in groups.items()
        }
        for h in ("0", "4")
    }


if __name__ == "__main__":
    close("changeevents", inspect)
