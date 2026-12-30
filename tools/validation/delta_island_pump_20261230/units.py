"""Compare NOAA's metric conversion against native GHCN precipitation units."""

import csv
import sys
from datetime import date
from pathlib import Path

from inventory import keep
from rain import gauge
from rain_source import fetch, retrieve


def units(folder, online=False):
    source = fetch(folder)
    out = {}
    for name, s in source["stations"].items():
        if not s["count"]:
            continue
        endpoint = s["source"].removesuffix("&units=metric")
        assert endpoint != s["source"]
        raw = folder / (name + "-raw.csv")
        h = retrieve(raw, endpoint, 450000, online)
        source_mm, _ = gauge(folder / (name + ".csv"))
        native = list(csv.DictReader(raw.read_text().splitlines()))
        assert len(native) == s["count"]
        pairs = []
        for row in native:
            t = date.fromisoformat(row["DATE"])
            assert row["STATION"] == name
            if t not in source_mm:
                continue
            pairs.append((source_mm[t], float(row["PRCP"])))
        assert len(pairs) == len(source_mm)
        err = max(abs(a - b / 10) for a, b in pairs)
        assert err < 1.0e-6, (name, err)
        out[name] = {
            "url": endpoint,
            "sha256": h,
            "paired": len(pairs),
            "positive": sum(a > 0 for a, b in pairs),
            "maximum_unit_difference_mm": err,
        }
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    pairs = units(Path(sys.argv[1]), sys.argv[2:] == ["fetch"])
    print(pairs)
    keep("units.json", pairs)
