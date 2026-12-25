"""Acquire and replay only the four periods named in the protocol."""

import json
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta
from functools import lru_cache
from unittest.mock import patch

import bay_data
import collect
import rotterdam
from collect import URL, rws_query, usgs
from flushing import trial
from rhine import simulate
from support import DATA, save, stamp

NL = {"jan24": "2024-01-01", "aug25": "2025-08-01"}
BAY = {"oct24": "2024-10-01", "feb25": "2025-02-01"}
ARCHIVE = DATA / "fifth"
DATES = {
    k: (v, (datetime.fromisoformat(v) + timedelta(days=18)).date().isoformat())
    for k, v in BAY.items()
}


def jobs():
    for key, a in NL.items():
        t = stamp(a) - 3600
        for s in (rotterdam.MOUTH, rotterdam.UPSTREAM, "spijkenisse.oudemaas"):
            yield key + s + "water_level", *rws_query(s, "water_level", t, t + 864000)
        for s in (
            rotterdam.LEK,
            rotterdam.MOUTH,
            rotterdam.BRB,
            "spijkenisse.oudemaas.brug",
        ):
            yield key + s + "chloride", *rws_query(s, "chloride", t, t + 864000)
    for key, (a, b) in DATES.items():
        for s in ("11447650", "11453000", "11303500", "11455780"):
            yield (
                key + s,
                usgs(
                    s,
                    "continuous",
                    parameter_code="00095" if s == "11455780" else "00060",
                    time=a + "T00:00:00Z/" + b + "T00:00:00Z",
                ),
                None,
            )
        for s in ("9415144", "9414290"):
            for product in ("water_level", "predictions"):
                yield (
                    key + s + product,
                    URL
                    + "?"
                    + urllib.parse.urlencode(
                        {
                            "product": product,
                            "begin_date": a.replace("-", ""),
                            "end_date": b.replace("-", ""),
                            "station": s,
                            "units": "metric",
                            "time_zone": "gmt",
                            "application": "Sturgeon",
                            "datum": "NAVD",
                            "format": "json",
                        }
                    ),
                    None,
                )


@contextmanager
def inputs():
    old = bay_data.load

    @lru_cache(None)
    def load(k):
        if k.startswith(tuple(NL) + tuple(BAY)):
            return json.loads((ARCHIVE / (k + ".json")).read_bytes())
        return old(k)

    with (
        patch.object(bay_data, "load", load),
        patch.object(rotterdam, "load", load),
        patch.dict(rotterdam.EXTRA, NL),
        patch.dict(bay_data.DATES, DATES),
    ):
        yield


def execute(p, mode):
    with inputs():
        if p in BAY:
            r = bay_data.control(p, "mixed") if mode == "mixed" else trial(p, mode)
        elif p in NL:
            r = (
                rotterdam.run(p, "control" if mode == "base" else "dispersion")
                if mode in ("base", "dispersion")
                else simulate(p, mode)
            )
        else:
            raise ValueError(p)
    print(
        p,
        mode,
        [
            (k, v["n"], round(v["rmse"]))
            for k, v in r.get("all", r.get("scores", {})).items()
        ],
        flush=True,
    )
    save("blind_" + p + "_" + mode, r)


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        ARCHIVE.mkdir(exist_ok=True)
        with patch.object(collect, "DATA", ARCHIVE), ThreadPoolExecutor(3) as pool:
            list(pool.map(collect.download, jobs()))
        print(
            "missing",
            [k for k, _, _ in jobs() if not (ARCHIVE / (k + ".json")).exists()],
        )
    else:
        for p in sys.argv[2:]:
            execute(p, sys.argv[1])
