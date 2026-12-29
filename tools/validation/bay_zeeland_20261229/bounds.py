"""Acquire source metadata, before limiting tile requests by survey extent."""

import time

from collect import BASE, LAB, read_one, save

URL = BASE + "fileServer/opendap/rijkswaterstaat/vaklodingen/catalog.nc"

if __name__ == "__main__":
    dataset = LAB / "grid"
    jobs = {
        "bounds": URL,
        "rws_parent": BASE + "catalog/opendap/rijkswaterstaat/catalog.xml",
    }
    log = {}
    for key, url in jobs.items():
        log[key] = read_one(
            url,
            dataset / ("bounds.nc" if key == "bounds" else "rws_parent.xml"),
            limit=2_500_000,
        )
        save(log, "bounds")
        time.sleep(3)
