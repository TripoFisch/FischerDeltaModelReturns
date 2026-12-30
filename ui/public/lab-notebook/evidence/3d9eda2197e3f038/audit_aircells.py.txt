"""Compare forecast air with the verified earlier meteorological clocks."""

import math
import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import ROOT, finish, load

WEATHER = load(ROOT.parent / "delta_marine_air_20261230" / "forecasts.json")
SITES = ("KSAC", "KSCK", "KSUU", "SFXC1")
MODES = ("old", "raw", "site", "regional", "advection", "difference")


def scores(raw, width, m):
    out = {}
    full = {}
    for band in ("all", "day_one", "early", "late"):
        pairs = {d: v["match"][width]["bands"][band][m] for d, v in raw.items()}
        values = {d: fmean(y for n, y in z if y is not None) for d, z in pairs.items()}
        site = {
            s: fmean(x[j][1] for x in pairs.values() if x[j][1] is not None)
            for j, s in enumerate(SITES)
        }
        if band == "all":
            full = values
        out[band] = {
            "mean": fmean(values.values()),
            "site": site,
            "n": sum(n for rows in pairs.values() for n, y in rows if y is not None),
        }
    dates = {
        d: [row[m] for row in v["match"][width]["days"].values()]
        for d, v in raw.items()
    }
    error = {d: math.sqrt(fmean(v * v for v in values)) for d, values in dates.items()}
    return {
        "air": out,
        "daily": fmean(error.values()),
        "days": sum(len(a) for a in dates.values()),
        "launch": full,
        "day_launch": error,
    }


def inspect(folder):
    raw = load(folder / "aircells.json")
    assert raw.keys() == WEATHER["runs"].keys()
    for d, v in raw.items():
        assert (
            v["source"] == WEATHER["runs"][d]["fields_sha256"]
            and v["issue"] == WEATHER["runs"][d]["issue"]
        )
        assert len(v["prediction"]) == 64
        for q in v["match"].values():
            for b in q["bands"].values():
                assert set(b) == set(MODES)
                assert len({tuple(n for n, e in pairs) for pairs in b.values()}) == 1
    result = {}
    for width in ("1800", "900"):
        data = {m: scores(raw, width, m) for m in MODES}
        original = data["old"]
        for r in data.values():
            changes = {d: e - original["launch"][d] for d, e in r["launch"].items()}
            wins = sum(e < 0 for e in changes.values())
            omit = max(
                fmean(v for day, v in changes.items() if day != d) for d in changes
            )
            early = r["air"]["all"]["mean"] < original["air"]["all"]["mean"]
            daily = r["daily"] < original["daily"]
            r.update(
                wins=wins,
                worst_omission=omit,
                passes=early and daily and wins >= 5 and omit < 0,
            )
        result[width] = data
    return result


if __name__ == "__main__":
    finish("aircells", inspect)
