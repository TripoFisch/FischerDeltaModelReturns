import json
from collections import Counter
from pathlib import Path

import numpy as np

import gauges as g

meta = g.receipts()
raw = {}
for site, records in meta["sites"].items():
    flags = Counter()
    for name in records:
        document = json.loads((g.a.FLOW / name).read_bytes())
        for row in document["features"]:
            p = row["properties"]
            flags[
                (str(p["approval_status"]), str(p["qualifier"]), p["value"] is not None)
            ] += 1
    y, q = g.station(site, records)
    if not np.isfinite(q["mean_m3s"]):
        assert np.isfinite(y).sum() == 0
        q["mean_m3s"] = None
    q["status_rows"] = [[*k, n] for k, n in flags.items()]
    raw[site] = q
    print(site, q["retained"], repr(flags))
assert raw["11313433"]["retained"] == [0, 0]
g.a.store(
    "station-audit",
    {
        "sites": raw,
        "supported": False,
        "attempt": "four-water diagnostic stopped in strict JSON when a station had no approved observations",
        "lock": g.a.sha(Path("gauges.sha256")),
        "day_count": 0,
    },
)
