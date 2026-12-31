"""Score ordered shoreline return on early and delayed receipt clocks."""
from pathlib import Path
import sys
import tomllib

import numpy as np

from grid import HOUR, check, clock, cycle, save
from prism import METHODS
from response import examine
from seal import HIST_END, raw_times, source
from verification import observed_depth, sealed, sensors


def compare(rows, key, site, controls):
    receipts = [row["anchor"]-info["t"] for row in rows for info in row["input"].values()]
    audit = [result for row in rows for result in row["audit"].values()]
    check(all(item["error"] <= 1.e-9 for item in audit), "storage balance")
    if key == "fresh":
        for row in rows:
            other = controls[site, row["anchor"]]
            for field, values in row["forecast"].items():
                same = np.array(other["forecast"][field])[:, :8]
                check(np.allclose(same, np.array(values)[:, :8], rtol=0, atol=1.e-9),
                      "common controls changed")
    return dict(oldest_h=max(receipts)/HOUR, youngest_h=min(receipts)/HOUR,
                largest_fraction=max(item["peak_store"] for item in audit),
                max_error=max(item["error"] for item in audit))


def verify(base, dest):
    previous, archived = sealed(dest, "history")
    specs, response = sealed(dest, "supply")
    settings, extra = sealed(dest, "prism")
    controls = {(name, r["anchor"]):r for (_, name, _), items in response.items() for r in items}
    reach, _, _ = cycle(base)
    stations = previous["stations"]
    limits = tomllib.loads((base/"model/regions/sf-bay-delta/fishing.toml").read_text())[
        "green_sturgeon"]["temperature_c"]
    start = clock("2026-12-19T00:00Z")
    obs = sensors(base, stations, start, HIST_END)
    depths, _ = observed_depth(base/"china219/SCQC1.ocean", obs["SCQC1"])
    raw = source(reach, raw_times(start, HIST_END))
    result = dict(seal=settings["sha256"], prior=specs["sha256"], fresh={}, delayed={})
    for (key, site, radius), rows in sorted(extra.items()):
        original = {r["anchor"]:r for r in archived["archive", site, radius]}
        model = raw[:, stations[site]["node"]]
        data = result[key][site] = {"audit":compare(rows, key, site, controls)}
        for name in stations[site]["fields"]:
            data[name] = examine(site, name, rows, obs[site], depths, limits, original, start, model,
                                 methods=METHODS, max_age=(6 if key == "fresh" else 72)*HOUR)
    return result


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = verify(root, private)
    save(private/"return.json", result)
    print(result["delayed"]["exploratorium-seabird"]["salinity"]["all"]["rmse"])
