"""Diagnostic reconstruction only. Last measured instant is the issue, revisions may be later."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta
from fdmr_store import Value

ISSUE = 1795089600


class Archive:
    def __init__(self, path):
        self.db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
        self.latest = 0
        self.retrieved_later = 0

    def values(self, source, site, parameter, start, end, present=False):
        readings = []
        for t, v, q, fetched in self.db.execute(
                "SELECT o.t,o.value,o.qualifier,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? ORDER BY t",
                (source, site, parameter, start, min(end, ISSUE + 1))):
            if not present or v is not None:
                self.latest = max(self.latest, t)
                self.retrieved_later += int(fetched > ISSUE)
                readings.append(Value(t, v, q))
        return readings


def prepare(path, folder):
    archive = Archive(path)
    cfg = delta.load(Path("regions/sf-bay-delta"))
    start, n = ISSUE - 9 * 86400, 24 * 96 + 1
    weather, methods = delta.weather(archive, cfg["temperature"], start, n, ISSUE, use_forecast=False)
    water = {f["name"]: delta.carried_on(archive, f, start, n, ISSUE, use_river_forecasts=False)[0]
             for f in cfg["temperature"]["water"]}
    sediment = {f["name"]: delta.ssc_series(archive, f, start, n, ISSUE)[0] for f in cfg["sediment"]["water"]}
    oq.write_inputs(folder, start, ISSUE, weather, water, sediment)
    with path.open("rb") as f:
        receipt = dict(gauges_sha256=hashlib.file_digest(f, "sha256").hexdigest(),
                       issue=ISSUE, latest_observation=archive.latest, rows_retrieved_later=archive.retrieved_later,
                       weather=methods, input_sha256=hashlib.sha256((folder / oq.INPUT).read_bytes()).hexdigest())
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
