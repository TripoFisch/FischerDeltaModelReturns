"""Require the archived JSON shape as well as every original sample check."""

import json
from contextlib import chdir
from unittest.mock import patch

import numpy as np

import response
import summer_air
from moorings import lock, save
from summer_air import CREEK, OLD, donor, holdings


def verified(year):
    assert year in (2016, 2017)
    holdings()
    data = {}
    notes = {}
    with chdir(OLD):
        prior = json.loads((OLD / "clock.json").read_bytes())
        assert prior["identity"] == donor.lock("clock.sha256")
        for entry in donor.meter_support.files():
            site = entry["site"]
            if (
                entry["year"] != year
                or entry["parameter"] != "00010"
                or site not in CREEK
            ):
                continue
            gauge = prior["records"][site + "-00010"][str(year)]
            assert gauge["eligible"]
            series, checks = donor.meter_support.unpack(entry, True)
            observed = json.loads(json.dumps(checks, allow_nan=False))
            changed = [k for k in checks if gauge["clock"][k] != checks[k]]
            assert changed == ["locations"] and observed == gauge["clock"]
            maximum = float(np.nanmax(np.abs(series[:, 1])))
            assert maximum <= 90.0 and site not in data
            data[site] = series
            notes[site] = {
                "changed_before_serialization": changed,
                "after_serialization": [],
                "largest_offset_s": maximum,
                "locations": observed["locations"],
            }
    return data, notes


def main():
    log = {"identity": lock("typed"), "years": {}}
    both = {}
    for year in (2016, 2017):
        try:
            summer_air.water(year)
        except AssertionError:
            pass
        else:
            raise ValueError("Unexpected initial success")
        both[year], log["years"][year] = verified(year)
        print("verified", year, list(both[year]), flush=True)
    save("typed", log)
    with patch.object(response, "water", both.__getitem__):
        response.main("warm")


if __name__ == "__main__":
    main()
