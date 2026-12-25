"""Check wave-direction resolution, grid sensitivity and the gauge outage."""

import json
from unittest.mock import patch

import numpy as np
from storm import KB, usgs
from support import DATA, save, utc

import waves


def gauge():
    meta = json.loads((DATA / "sixth/keansburg.json").read_bytes())
    levels = [
        x["properties"]["id"]
        for x in meta["features"]
        if x["properties"]["unit_of_measure"] == "ft"
        and x["properties"]["computation_period_identifier"] == "Points"
    ]
    assert len(levels) == 1
    times = np.array([x[0] for x in usgs("sandy", KB)])
    i = np.argmax(np.diff(times))
    return {
        "series": levels[0],
        "last_before": utc(times[i]),
        "first_after": utc(times[i + 1]),
        "missing": int((times[i + 1] - times[i]) / 360) - 1,
    }


if __name__ == "__main__":
    save("station", gauge())
    angles = np.radians(np.arange(0, 360, 7.5))
    with (
        patch.object(waves, "BEARINGS", angles),
        patch.object(waves, "V", np.column_stack((np.sin(angles), np.cos(angles)))),
    ):
        waves.run("sandy", "sandy_5")
