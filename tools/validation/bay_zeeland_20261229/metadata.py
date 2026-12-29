"""Inspect the public grid metadata before requesting elevation subsets."""

import time

from collect import BASE, LAB, read_one, save

BASE_DIR = LAB / "grid"
TILE = "vaklodingenKB117_4746.nc"
DAP = BASE + "dodsC/opendap/rijkswaterstaat/vaklodingen/"


if __name__ == "__main__":
    results = {}
    for suffix in ("dds", "das", "ascii?time"):
        key = suffix.split("?")[0]
        results[key] = read_one(
            DAP + TILE + "." + suffix, BASE_DIR / ("example." + key), limit=120_000
        )
        save(results, "dap")
        time.sleep(3)
