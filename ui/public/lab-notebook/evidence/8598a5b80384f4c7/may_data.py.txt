"""Use the previous December as history, then the fixed May and June starts."""

import hashlib
from pathlib import Path
import os
from datetime import datetime, UTC
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import earlier_data
import climate_loader
from noaa_air import H, LEADS, archive, capture, audit, HERE
from air_exchange import put, read

YEARS = (2023, 2024)
ROOT = Path(os.environ["RESEARCH"])


def stamp(y, m, d):
    return int(datetime(y, m, d, 8, tzinfo=UTC).timestamp())


def starts(y):
    return [stamp(y, 5, 26) + i * 24 * H for i in range(22)]


def december(y):
    for dur, names in earlier_data.GROUPS:
        key = f"{y}-12-01-{names.split(',')[0]}"
        url = (
            "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
            f"Stations={names}&SensorNums=25&dur_code={dur}&Start={y}-12-01&End={y + 1}-01-01"
        )
        yield key, url, names.split(","), dur


def validate(y):
    # Existing CDEC de-duplication, units, flags and bounds. Keep the
    # extracted December apart from the original training input files.
    old = (climate_loader.batches, climate_loader.HERE, climate_loader.put)
    try:
        climate_loader.batches = december
        climate_loader.HERE = ROOT / "build"
        climate_loader.put = lambda name, d: put(f"december-{y}.json", d)
        climate_loader.unpack(y, ROOT / "input")
    finally:
        climate_loader.batches, climate_loader.HERE, climate_loader.put = old
    with np.load(ROOT / f"build/climate-{y}.npz") as z:
        grouped = {}
        for k, a in z.items():
            grouped[k] = a[
                (a[:, 0] >= stamp(y, 12, 1)) & (a[:, 0] < stamp(y + 1, 1, 1))
            ]
    np.savez_compressed(HERE / f"december-{y}.npz", **grouped)


def frozen():
    paths = ["spring-after", "spring-test", "extended-heat", "may-data", "may-trial"]
    subjects = [s.replace("-", "_") + ".py" for s in paths]
    subjects.extend(
        [
            "weather-fits.json",
            "air-history.json",
            "weather-fortnight.json",
            "weather-choice.json",
            "climate-2022.npz",
            "air-weights.json",
            "thermal_years.py",
            "climate_loader.py",
            "noaa_air.py",
            "weather-2023.npz",
            "weather-2024.npz",
        ]
    )
    subjects.extend(p.name for p in sorted(HERE.glob("delta-may-*-plan.md")))
    subjects += ["../../../python/fdmr_plugins/river_routing/weather_memory.py"]
    return dict(
        starts={str(y): starts(y) for y in YEARS},
        hashes={
            k: hashlib.sha256((HERE / k).read_bytes()).hexdigest() for k in subjects
        },
    )


def main(step):
    if step == "collect-water":
        earlier_data.batches = december
        for y in YEARS:
            earlier_data.get(y - 1)
    elif step == "collect-air":
        with ThreadPoolExecutor(max_workers=5) as pool:
            for y in YEARS:
                for t in starts(y):
                    records = list(pool.map(lambda h: capture(t, h), LEADS))
                    print(archive.date(t), len(records), flush=True)
    elif step == "freeze":
        assert not (HERE / "may-checked.json").exists()
        put("may-checked.json", frozen())
    elif step == "verify":
        assert read("may-checked.json") == frozen()
        for y in YEARS:
            validate(y - 1)
            records = {}
            for t in starts(y):
                raw = {str(h): audit(t, h) for h in LEADS}
                records[archive.date(t)] = dict(
                    start=t,
                    source_issue=t - 20 * H,
                    checks=raw,
                    complete=all(v["status"] == "supported" for v in raw.values()),
                )
            put(f"may-air-{y}.json", records)
            print(y, sum(v["complete"] for v in records.values()), flush=True)
    else:
        raise ValueError(step)


if __name__ == "__main__":
    main(sys.argv[1])
