"""Public recomputation of the independent-channel support screen."""

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from records import finish, load


def inspect(folder):
    rows = load(folder / "newwater.json")
    prior = load(ROOT.parent / "heat216_residence_20261230/pondchannels.json")
    hours = load(ROOT.parent / "heat216_weather_20261230/skyspan.json")["issues"]
    assert rows["sources"]["thermometers"] == prior["archive"]
    assert sum(rows["counts"].values()) == rows["total"]
    counts = Counter()
    channels = set()
    stamps = {}
    for k, a in rows["locations"].items():
        failed = []
        if a["distance"] > 100:
            failed.append("distance")
        if a["runner_up"] - a["distance"] < 100:
            failed.append("competing")
        if min(a["along"], a["length"] - a["along"]) < 100:
            failed.append("junction")
        if a["channel"] in rows["previous"]:
            failed.append("prior_channel")
        if k in rows["boundaries"]:
            failed.append("driver")
        if k == "usgs:11447650" and "cdec:FPT" in rows["boundaries"]:
            failed.append("driver_location")
        assert failed == a["reasons"]
        counts["candidate" if not failed else "screened_out"] += 1
        if failed:
            assert "starts" not in a
            continue
        starts = a["starts"]
        assert starts.keys() == hours.keys()
        support = 0
        matched = 0
        timely = 0
        for d, r in starts.items():
            for q in ("prior", "later"):
                items = r[q]
                assert items["raw"] == sum(items["excluded"].values()) + items["valid"]
            assert (
                r["prior"]["valid"] <= 672
                and r["later"]["valid"] <= hours[d]["common_s"] // 900
            )
            ok = (
                r["age"] is not None
                and 0 <= r["age"] <= 14400
                and r["later"]["valid"] >= 168
                and r["dates"] >= 7
            )
            assert ok == r["usable"]
            if ok:
                support += 1
                matched += r["later"]["valid"]
                timely += int(r["verified_latest_receipt"])
        stamps[k] = {
            "channel": a["channel"],
            "launches": support,
            "matched": matched,
            "timely": timely,
        }
        if support >= 5:
            channels.add(a["channel"])
    assert all(v == rows["counts"][k] for k, v in counts.items())
    return {
        "series": stamps,
        "qualifying_channels": sorted(channels),
        "passes": len(channels) >= 3,
    }


if __name__ == "__main__":
    finish("newwater", inspect)
