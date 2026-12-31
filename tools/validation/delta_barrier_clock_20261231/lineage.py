"""Reconstruct the November 19 Martinez input without comparing unlike datums."""
from pathlib import Path
import sqlite3
import tomllib
from types import SimpleNamespace

import numpy as np

from timing import sf
from fdmr_runner import delta


class Store:
    """Borrow the runner's public read interface without opening a writable store."""

    def __init__(self, db):
        self.db = db

    def values(self, source, site, parameter, start, end, present=False):
        query = ("select t,value from obs join series on series.id=series_id "
                 "where source=? and site=? and parameter=? and t>=? and t<?" +
                 (" and value is not null" if present else "") + " order by t")
        records = self.db.execute(query, (source, site, parameter, int(start), int(end)))
        return [SimpleNamespace(t=t, value=v) for t, v in records]


def lineage(store, meta, data):
    folder = store / meta["package"]
    settings = tomllib.loads((folder / "region/dsm2.toml").read_text())
    station, = [r for r in settings["live"] if r.get("site") == "MRZ" and r.get("parameter") == "gage_height"]
    sf.require(station["forecast"] == {"source": "noaa-tides", "station": "9415102"}, "prediction source")
    file = (folder / "gauges.sqlite").resolve()
    n = 7 * 96
    now = meta["issue"]
    start = now - n * 900
    # The time interpolation in shifted() needs a prediction beyond the
    # last evaluation time. Do not truncate it to the last scored sample.
    length = n + len(data["time"]) + 5
    source_clock = {}
    with sqlite3.connect(file.as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for site, parameter, end in (("MRZ", "gage_height", now), ("9415102", "tide_prediction", meta["end"] + 3600)):
            rows = db.execute("select unit, qualifier, min(t),max(t),min(fetched_at),max(fetched_at),count(*) "
                              "from series join obs on series.id=series_id where series.site=? and parameter=? "
                              "and t between ? and ? and value is not null group by 1,2",
                              (site, parameter, start, end)).fetchall()
            sf.require(len(rows) == 1 and rows[0][0] == "m", "one gauge datum")
            unit, datum, first, last, receipt, updated, count = rows[0]
            sf.require(site == "MRZ" or datum == "MLLW", "unexpected tide datum")
            source_clock[site] = dict(unit=unit, qualifier=datum, first=first, last=last, receipt=receipt,
                                      latest_receipt=updated, count=count, all_by_issue=updated <= now)
        array, basis = delta.carried_on(Store(db), station, start, length, now, True, True)
    reconstructed = np.array(array[n + 1:n + 1 + len(data["time"])]) / sf.FOOT
    maximum = float(np.max(abs(reconstructed - data["MRZ_dss"])))
    sf.require(maximum < .0001 and source_clock["MRZ"]["last"] <= now, "unexplained tide")
    return dict(asof=now, file=sf.digest(file), code=sf.digest(Path(delta.__file__)), sources=source_clock,
                basis=basis, reconstructed_max_ft=maximum)
