"""Extra release check at 24 past the hour using exact observed targets and the full store API."""

import json
import sys
from bisect import bisect_left
from pathlib import Path

import numpy as np
import tomllib
from confirm import NEW
from fetch import SITES, iso

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "python"))
from fdmr_runner.gauge_forecast import build
from fdmr_store import Value
from puget import compare, interpolate, last, series
from support import ROOT, stamp

REGION = ROOT / "regions" / "puget-sound"
CFG = tomllib.loads((REGION / "tidal.toml").read_text())["gauge_forecast"]
DATUM = {
    s["site"]: s.get("datum_offset_m", 0.0)
    for s in tomllib.loads((REGION / "region.toml").read_text())["stations"]
}


class Archive:
    def __init__(self, m):
        self.data = {}
        for s in SITES:
            for name, k in [
                ("water_level", "water_level"),
                ("tide_prediction", "predictions"),
            ]:
                items = series(("" if k == "water_level" else "q") + m + "01", s, k)
                self.data[s, name] = [Value(t, v + DATUM[s], "NAVD") for t, v in items]

    def values(self, source, site, key, start, end, present):
        assert source == "noaa-tides" and present
        if key == "water_level":
            assert end <= self.issue - 1800 + 1
        data = self.data[site, key]

        def pos(t):
            return bisect_left(data, t, key=lambda v: v.t)

        return data[pos(start) : pos(end)]


def evaluate(m):
    db = Archive(m)
    target = stamp(iso(m + "05")) + np.arange(336) * 3600 + 24 * 60
    points = {}
    for u in range(int(target[0]) - 3 * 3600, int(target[-1]), 3600):
        db.issue = u
        f = build(db, CFG, u)
        if f:
            for station in f["stations"]:
                for h, (a, b) in enumerate(
                    zip(station["level_m"], station["table_m"], strict=True), 1
                ):
                    points[(u + 3600 * h, station["site"], h)] = (a, b)
    scores = []
    for s in SITES[1:]:
        rows = [(v.t, v.value) for v in db.data[s, "water_level"]]
        y = interpolate(rows, target, 0)
        for h in (1, 2, 3):
            model, table = np.asarray(
                [points.get((t, s, h), (np.nan, np.nan)) for t in target]
            ).T
            _, persist = last(rows, target - h * 3600 - 1800)
            scores.append(
                {
                    "date": iso(m + "05"),
                    "site": s,
                    "lead": h,
                    **compare(y, table, model - table, persist),
                }
            )
    return scores


if __name__ == "__main__":
    rows = [r for m in NEW for r in evaluate(m)]
    result = {
        "minute": 24,
        "delay_min": 30,
        "passed": sum(r["passes"] for r in rows),
        "total": len(rows),
        "min_coverage": min(r["coverage"] for r in rows),
        "scores": rows,
    }
    print(result["passed"], result["total"], result["min_coverage"])
    Path(sys.argv[1]).write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
