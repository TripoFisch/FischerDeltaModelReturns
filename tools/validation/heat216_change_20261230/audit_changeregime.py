"""Daily air forecasts must beat the stronger fixed persistence comparator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from statistics import fmean

from air_stats import summarize
from point_stats import close

KEYS = ("dynamic", "rolling", "hourly_lag")


def inspect(folder):
    out = summarize(folder, "changeregime", ("frozen", *KEYS))
    # Supersede comparisons against regional alone with the declared fixed
    # persistent mean and earlier equal pair.
    out.pop("passes")
    for item in out.values():
        item["regional_sensitivity"] = item.pop("tests")
        checks = item["tests"] = {}
        for k in KEYS:
            t = checks[k] = {}
            for band in ("all", "late", "daily"):
                data = [r[band] for r in item["launch"].values()]
                deltas = [[x[k] - x[m] for x in data] for m in ("frozen", "pair")]
                wins = sum(x[k] < min(x["frozen"], x["pair"]) for x in data)
                omission = max(
                    fmean(v[:j] + v[j + 1 :]) for j in range(7) for v in deltas
                )
                t[band] = {
                    "wins": wins,
                    "omit": omission,
                    "passes": wins >= 5
                    and omission < 0
                    and all(fmean(v) < 0 for v in deltas),
                }
    out["passes"] = {
        k: all(s["passes"] for item in out.values() for s in item["tests"][k].values())
        for k in KEYS
    }
    return out


if __name__ == "__main__":
    close("changeregime", inspect)
