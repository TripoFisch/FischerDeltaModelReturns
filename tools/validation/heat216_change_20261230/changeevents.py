"""Public four-cell extraction, no solver or private records needed."""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BANDS = ("all", "changes", "day_one", "days_8_14")
COLUMNS = {
    "reading": ("pair", "base_mean", "serial_pair", "serial_mean"),
    "water": ("matched", "base_mean_water", "serial_pair_water", "serial_mean_water"),
}


def extract():
    raw = json.loads((ROOT / "changeforcing.json").read_bytes())
    out = {"archive": raw["archive"], "issues": {}}
    for d, item in raw["issues"].items():
        block = out["issues"][d] = {
            "issue": item["issue"],
            "receipt": item["receipt"],
            "sites": {},
        }
        for s, station in item["sites"].items():
            site = block["sites"][s] = {}
            for h, rows in station.items():
                site[h] = {
                    b: [
                        rows[b][0],
                        *[
                            rows[b][1 + raw["methods"].index(m)]
                            for order in COLUMNS.values()
                            for m in order
                        ],
                    ]
                    for b in BANDS
                }
    return out


if __name__ == "__main__":
    path = Path(os.environ["K"]) / "changeevents.json"
    path.write_text(
        json.dumps(extract(), separators=(",", ":"), allow_nan=False) + "\n"
    )
