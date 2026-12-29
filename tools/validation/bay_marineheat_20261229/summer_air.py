"""The same 2016–17 summer weather and Alviso thermometers as the original study."""

import json
from contextlib import chdir

import numpy as np

from moorings import COORDS, CREEK, DATES, OLD, digest, lock, save, stations

donor = stations.donor


def holdings():
    inventory = json.loads((OLD / "sources.json").read_bytes())
    for name in (
        "archive.json",
        "outage.json",
        "clock.json",
        "weather.json",
        "forcing.json",
        "trial.py",
        "alternatives.py",
        "air_points.py",
    ):
        assert digest(OLD / name) == inventory["evidence"][name], name
    return inventory


def water(year):
    assert year in (2016, 2017)
    holdings()
    data = {}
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
            if not gauge["eligible"]:
                continue
            series, checks = donor.meter_support.unpack(entry, True)
            assert checks == gauge["clock"] and np.nanmax(np.abs(series[:, 1])) <= 90.0
            assert site not in data
            data[site] = series
    return data


def summer_cases():
    archive = json.loads((OLD / "weather.json").read_bytes())
    older = json.loads((OLD / "forcing.json").read_bytes())["cases"]
    assert sorted(older) == list(DATES)
    cases = {}
    for date in DATES:
        columns = {site: {} for site in COORDS}
        parts = []
        for period in ("1-10", "10-16"):
            meta, segments = donor.air_points.field(date, period, COORDS, archive)
            assert meta["modified_after"]
            parts.append(meta)
            for j, h in enumerate(meta["clock"]):
                if h > 336:
                    continue
                for site, values in columns.items():
                    assert h not in values
                    values[h] = segments[site][j].tolist()
        lead = sorted(columns[CREEK[0]])
        assert lead == older[date]["lead_hours"]
        assert (
            len(lead) == 96
            and 0 < min(lead)
            and lead[-1] == 336
            and max(np.diff([0, *lead])) <= 6
        )
        air = {k: [t[h] for h in lead] for k, t in columns.items()}
        for site in CREEK:
            assert older[date]["series"][site] == air[site]
        cases[date] = {
            "lead_hours": lead,
            "fields": parts,
            "supported": True,
            "series": air,
        }
        print(date, len(lead), "Alviso series identical", flush=True)
    return cases


def main():
    holdings()
    save(
        "weather",
        {"identity": lock("weather"), "stations": COORDS, "cases": summer_cases()},
    )


if __name__ == "__main__":
    main()
