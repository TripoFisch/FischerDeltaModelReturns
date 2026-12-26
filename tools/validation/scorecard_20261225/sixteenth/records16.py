"""Reconcile independent USGS time series with crest-only metadata."""

import re
import subprocess
import sys
from datetime import datetime, timezone
from statistics import mean

from gates import read
from support import DATA, save

SOURCE = "https://api.waterdata.usgs.gov/stnservices/files/{}/download/"
FILES = {
    26447: "SSS-NJ-MID-001WL",
    26587: "SSS-NY-KIN-003WL",
    26569: "SSS-NY-KIN-001WL",
    26780: "SSS-NY-RIC-001WL",
    26811: "SSS-NY-RIC-003WL",
    26823: "SSS-NY-RIC-004WL",
    26464: "SSS-NJ-MON-002WV",
    26479: "SSS-NJ-MON-003WV",
}


def extract(download=False):
    start = int(datetime(2012, 10, 29, 6, tzinfo=timezone.utc).timestamp())
    sites = read("stations")["sites"]
    result = {}
    for code, site in FILES.items():
        path = DATA / "sixteenth" / (str(code) + ".txt")
        url = SOURCE.format(code)
        if download and not path.exists():
            path.parent.mkdir(exist_ok=True)
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "60",
                    "--retry",
                    "1",
                    url,
                    "-o",
                    str(path),
                ],
                check=True,
            )
        lines = path.read_text().splitlines()
        text = "\n".join(lines[:30])
        assert (
            "Site id = " + site in text
            and "Time datum is GMT" in text
            and "NAVD 88" in text
        )
        limit = float(re.search(r"recordable water elevation is ([0-9.]+) ft", text)[1])
        lat, lon = (
            float(re.search("Sensor location " + axis + r" (-?[0-9.]+)", text)[1])
            for axis in ("latitude", "longitude")
        )
        values = {}
        for line in lines:
            if not line[:1].isdigit():
                continue
            ts, v, *_ = line.split("\t")
            t = (
                int(
                    datetime.strptime(ts, "%m-%d-%Y %H:%M:%S")
                    .replace(tzinfo=timezone.utc)
                    .timestamp()
                )
                - start
            )
            assert t not in values
            values[t] = float(v)
        step = 2 if site.endswith("WV") else 30
        assert all(y - x == step for x, y in zip(values, list(values)[1:]))
        peak = max(values, key=values.get)
        row = result[site] = {
            "source": url,
            "lat": lat,
            "lon": lon,
            "seconds": step,
            "limit_ft": limit,
            "n": len(values),
            "wet": sum(h >= limit for h in values.values()),
            "max_m": values[peak] * 0.3048,
            "time": datetime.fromtimestamp(start + peak, timezone.utc).isoformat(),
        }
        if site.endswith("WV"):
            continue
        x, y, kind, height, stamp = sites[site]
        assert kind == "storm tide" and max(abs(lon - x), abs(lat - y)) < 0.0002
        # A one-hundredth-of-a-foot discrepancy in the archive is retained.
        row["published_minus_series_m"] = height - row["max_m"]
        assert abs(height - row["max_m"]) <= 0.003049
        assert abs(start + peak - datetime.fromisoformat(stamp).timestamp()) <= 60
        # Centres of the model clock, equal support on either side, no extrapolation.
        row["levels"] = []
        for k in range(421):
            samples = [values.get(k * 360 + j, -1000) for j in range(-180, 181, step)]
            row["levels"].append(
                mean(samples) * 0.3048 if min(samples) >= limit else None
            )
    save("records", result)


if __name__ == "__main__":
    extract("download" in sys.argv)
