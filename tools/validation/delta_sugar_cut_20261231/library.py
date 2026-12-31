"""DWR Water Data Library supplement. Keep provisional CDEC results separate."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import time

import numpy as np

from entrance import CASES, HERE, digest, read, require, write
from quality import drop_plateaus

CATALOG = "https://data.cnra.ca.gov/dataset/fcba3a88-a359-4a71-a58c-6b0ff8fdc53f/resource/cdb5dd35-c344-4969-8ab2-d0e2d6c00821/download/station-trace-download-links.csv"
ROOT = "https://wdlstorageaccount.blob.core.windows.net/wdlcontinuous/B95415Q/por/"
PST = timezone(timedelta(hours=-8))
FIELDS = {20: ("StreamFlow", "262.00", "Cubic feet/second"),
          1: ("WaterSurfaceElevationNAVD88", "287.00", "NAVD88) (feet"),
          21: ("Velocity", "621.00", "Feet/Second")}


def fetch(path, url):
    if not path.exists():
        raw = subprocess.check_output(["curl", "--silent", "--show-error", "--location", "--fail",
                                       "--max-time", "120", "--max-filesize", "64000000", url])
        with path.open("xb") as f:
            f.write(raw)
    return dict(url=url, sha256=digest(path), size=path.stat().st_size, checked=int(time.time()))


def collect(directory):
    directory.mkdir(exist_ok=True)
    catalog = directory / "catalog.csv"
    records = {"catalog": fetch(catalog, CATALOG)}
    with catalog.open(encoding="latin1") as f:
        links = {r["parameter"]: r["download_link"] for r in csv.DictReader(f)
                 if r["station_number"] == "B95415Q" and r["output_interval"] == "RAW"}
    for variable, _, _ in FIELDS.values():
        name = "B95415Q_" + variable + "_RAW.csv"
        require(links[variable] == ROOT + name, "wrong WDL endpoint")
        records[variable] = fetch(directory / name, links[variable])
    write(directory / "library.json", records)


def accepted(path, sensor, issue, end):
    _, code, unit = FIELDS[sensor]
    data, flags, labels = {}, Counter(), []
    times = Counter()
    with path.open(encoding="latin1") as stream:
        rows = csv.reader(stream)
        require(next(rows)[1] == "B95415Q" and next(rows)[1] == code and next(rows)[2] == "Qual", "trace")
        for line in rows:
            if not line:
                continue
            if len(line) >= 4 and line[3].strip():
                labels.append(line[3].strip())
            if len(line) < 3 or len(line[0]) != 19 or line[0][6:10] != "2026":
                continue
            t = int(datetime.strptime(line[0], "%m/%d/%Y %H:%M:%S").replace(tzinfo=PST).timestamp())
            if t < issue - 21600 or t > end:
                continue
            q = int(line[2])
            flags[q] += 1
            times[t] += 1
            if q in (1, 2) and t % 900 == 0 and line[1].strip():
                x = float(line[1])
                if np.isfinite(x) and x > -9999:
                    data[t] = x
    require("1 - Good data" in labels and "2 - Good quality edited data" in labels and
            any(unit in s for s in labels) and any("Sugar Cut @ Golden Anchor" in s for s in labels), "quality")
    return {t: v for t, v in data.items() if times[t] == 1}, dict(flags)


def series(folder):
    receipt = read(folder / "library.json")
    cases = read(HERE / "entrance-lock.json")["runs"]
    output = {case: {} for case in CASES}
    report = {}
    for sensor, (variable, _, _) in FIELDS.items():
        p = folder / ("B95415Q_" + variable + "_RAW.csv")
        require(digest(p) == receipt[variable]["sha256"], "changed WDL")
        obs, quality = accepted(p, sensor, cases["aug19"]["issue"], cases["nov19"]["end"])
        report[variable] = quality
        for case, meta in cases.items():
            t = np.arange(meta["issue"] - 21600, meta["end"] + 1, 900)
            x = np.array([obs.get(k, np.nan) for k in t])
            flat = drop_plateaus(x, t)
            prev = x[:25][np.isfinite(x[:25])]
            output[case][sensor] = (x[25:], float(prev[-1]) if len(prev) else None, flat)
    return output, report


def confirm_clock(reference, library):
    """Test only sensor-to-sensor agreement. Never align to a prediction."""
    diffs = {}
    for steps in (-4, 0, 4):
        a = library[max(0, steps):len(library)+min(0, steps)]
        b = reference[-min(0, steps):len(reference)-max(0, steps)]
        errors = abs(a - b)
        valid = errors[np.isfinite(errors)]
        diffs[str(steps * 15)] = dict(n=len(valid), median_ft=float(np.median(valid)) if len(valid) else None)
    ok = min(row["n"] for row in diffs.values()) >= 96 and diffs["0"]["median_ft"] < min(
        .1, diffs["60"]["median_ft"], diffs["-60"]["median_ft"])
    return dict(verified=ok, offsets_minutes=diffs)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    collect(**vars(p.parse_args()))
