"""Recover the candidate benefit under every predeclared outage."""

import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import (
    ADDED,
    CLUSTERS,
    OLD,
    ROOT,
    close,
    contrast,
    difference,
    load,
    read,
    samples,
)

SOLVED = load(ROOT / "changeforcing.json")
ORDER = load(OLD / "jointclock.json")["omit"]
BANDS = ("all", "changes", "days_8_14")


def table(raw, h, k):
    t = {"methods": ["physical", "pair", "trial"], "issues": {}}
    stats = {name: [] for name in sorted(ADDED)}
    fallback = 0
    for day, row in raw["issues"].items():
        rows = {}
        for name, sites in row["sites"].items():
            assert list(sites[h]) == ORDER
            r = sites[h][k]
            fallback += int(r["available"] < 3)
            for b in BANDS:
                control = SOLVED["issues"][day]["sites"][name][h][b]
                assert len(r[b]) == 4 and r[b][0] == control[0] and min(r[b][1:]) >= 0
                if k == "all":
                    assert all(
                        abs(a - control[j]) < 1e-9
                        for a, j in zip(r[b][1:], (4, 6, 7), strict=True)
                    )
            if name in ADDED:
                stats[name].append(r)
            else:
                rows[name.removeprefix("cdec:")] = r
        t["issues"][day] = {"scores": rows}
    extra = {
        name: {b: [fmean(x[b][j] for x in rows) for j in (1, 2, 3)] for b in BANDS}
        for name, rows in stats.items()
    }
    return t, extra, fallback


def inspect(folder):
    raw = read(folder, "changesupply")
    out = {}
    for h in ("0", "4"):
        results = out[h] = {}
        for k in ORDER:
            t, extra, n = table(raw, h, k)
            group = results[k] = {"new": extra, "fallback": n}
            for g in CLUSTERS:
                group[g] = {}
                for b in BANDS:
                    view = samples(t, g, b)
                    pairs = {
                        a: difference(view, "trial", a) for a in ("physical", "pair")
                    }
                    coverage = contrast(view, "trial", "pair", "physical")
                    group[g][b] = {
                        "n": view["n"],
                        "scores": view["mean"],
                        "compare": coverage,
                        "paired": pairs,
                        "better": coverage["mean"] < 0,
                    }
    return out


if __name__ == "__main__":
    close("changesupply", inspect)
