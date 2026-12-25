"""Additional independent drought windows selected on sea gauge availability only."""

import subprocess

from collect import DATA, ThreadPoolExecutor, download, rws_query, usgs
from support import stamp

TEST = {"aug": "2022-08-12", "sep": "2022-09-04", "extra": "2025-07-05"}
CHECK = {"june": "2022-06-01", "late": "2022-09-16"}
BLIND = {"sep24": "2024-09-01", "jan25": "2025-01-01"}


def jobs():
    for k, a in {**TEST, **CHECK, **BLIND, "oct": "2022-10-01"}.items():
        for site, p in [
            ("hoekvanholland", "chloride"),
            ("hoekvanholland", "water_level"),
            ("krimpenaandelek.lek", "water_level"),
            ("spijkenisse.oudemaas", "water_level"),
            ("spijkenisse.oudemaas.brug", "chloride"),
            ("rotterdam.lekhaven", "chloride"),
            ("rotterdam.brienenoordbrug", "chloride"),
        ]:
            if k == "oct" and site != "rotterdam.brienenoordbrug":
                continue
            yield (
                k + site + p,
                *rws_query(site, p, stamp(a) - 3600, stamp(a) + 864000 - 3600),
            )
    for s in ("01407081", "01406710", "01408050"):
        yield (
            "all" + s,
            usgs(s, "continuous", time="2012-10-29T21:00:00Z/2012-10-30T04:00:00Z"),
            None,
        )
    yield (
        "test_rotterdam.brienenoordbrug",
        *rws_query(
            "rotterdam.brienenoordbrug",
            "chloride",
            stamp("2022-10-01"),
            stamp("2022-10-02"),
        ),
    )
    for m in ("06", "07", "08", "09"):
        for d in ("01", "16"):
            a = "2022-" + m + "-" + d
            yield (
                "avail" + a,
                *rws_query(
                    "hoekvanholland",
                    "chloride",
                    stamp(a) - 3600,
                    stamp(a) - 3600 + 86400 * 15,
                ),
            )


if __name__ == "__main__":
    path = DATA / "martinez_datums.json"
    if not path.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--max-time",
                "35",
                "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9415102/datums.json?units=metric",
                "-o",
                str(path),
            ],
            check=True,
        )
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(download, jobs()))
