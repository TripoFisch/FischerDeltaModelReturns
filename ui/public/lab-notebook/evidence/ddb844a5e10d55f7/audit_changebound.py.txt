"""Reconstruct sensor, UTC-day and reading uncertainty limits on paired errors."""

import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import ADDED, CLUSTERS, GROUPS, PRIOR, close, read


def summary(data, sites, h, b):
    launches = []
    n = 0
    lastday = {}
    permanent = defaultdict(list)
    for date, item in data["issues"].items():
        current = {k: r[h] for k, r in item["sites"].items() if k in sites}
        if not current:
            continue
        count = len(current)
        segment = []
        for k, row in current.items():
            p = row[b]
            frozen = PRIOR["issues"][date]["sites"][k][h]["band"][b]
            assert (
                p["n"] == frozen[0]
                and abs(p["delta"] - (frozen[6] ** 2 - frozen[4] ** 2)) < 1e-9
            )
            assert (
                abs(p["constant"]) <= p["day"] + 1e-9
                and p["day"] <= p["individual"] + 1e-9
            )
            if b == "changes":
                assert abs(p["constant"]) < 1e-9
            assert row["end"] >= row["start"] > lastday.get(k, 0)
            lastday[k] = row["end"]
            n += p["n"]
            permanent[k].append(p["constant"] / count)
            segment.append(p)
        launches.append(
            {t: fmean(s[t] for s in segment) for t in ("delta", "day", "individual")}
        )
    base = fmean(row["delta"] for row in launches)
    constant = sum(abs(sum(s)) for s in permanent.values()) / len(launches)
    scales = {
        "constant": 0 if b == "changes" else constant,
        "day": fmean(x["day"] for x in launches),
        "individual": fmean(x["individual"] for x in launches),
    }
    return {
        "n": n,
        "launches": len(launches),
        "delta": base,
        "limits": {
            cause: {
                "unit": r,
                "to_reverse": abs(base) / r if r > 0 else None,
                "bounds": {
                    str(step): [base - step * r, base + step * r]
                    for step in (0.05, 0.10)
                },
            }
            for cause, r in scales.items()
        },
    }


def inspect(folder):
    src = read(folder, "changebound")
    roster = {g: ["cdec:" + s for s in GROUPS[g]["sites"]] for g in CLUSTERS}
    roster.update({k: [k] for k in sorted(ADDED)})
    out = {}
    for h in ("0", "4"):
        out[h] = {}
        for group, sites in roster.items():
            q = out[h][group] = {
                b: summary(src, sites, h, b) for b in ("all", "changes")
            }
            if group in CLUSTERS:
                assert all(
                    row["n"] == GROUPS[group]["comparisons"][b]["n"]
                    for b, row in q.items()
                )
    return out


if __name__ == "__main__":
    close("changebound", inspect)
