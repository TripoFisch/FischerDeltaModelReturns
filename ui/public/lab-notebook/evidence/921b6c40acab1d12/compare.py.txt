"""Synthetic control and candidate. No weather forecast or real station records."""

from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from fdmr_plugins.dsm2 import operated_quality as quality
from fdmr_runner import delta

ISSUE = int(datetime(2020, 1, 1, 12, tzinfo=timezone.utc).timestamp())
START = ISSUE - 2 * delta.STEP
STARTED = ISSUE + 12 * 60


class Readings:
    def __init__(self, offset):
        self.offset = offset

    def values(self, source, site, parameter, start, end, present):
        baseline = {"air_pressure": 1000., "cloud_cover": .2, "wind_speed": 2.}.get(parameter, 10.)
        readings = [(START, baseline), (ISSUE - 600, baseline)]
        if self.offset is not None:
            readings.append((ISSUE + self.offset, baseline * 1.2))
        return [SimpleNamespace(t=t, value=v) for t, v in readings if start <= t < end]


def force(folder, cutoff, offset):
    store = Readings(offset)
    site = {"source": "synthetic", "site": "upstream", "parameter": "temperature"}
    wx, _ = delta.weather(store, {"stations": [{"nws": "generated"}]}, START, 5, cutoff, False)
    water, _ = delta.carried_on(store, site, START, 5, cutoff, False)
    mud, _ = delta.ssc_series(store, dict(site, parameter="ssc"), START, 5, cutoff)
    quality.write_inputs(folder, START, ISSUE, wx, {"inlet": water}, {"inlet": mud})
    return (folder / quality.INPUT).read_bytes(), [wx["air_temperature"][2], water[2], mud[2]]


def compare():
    receipt = {}
    with TemporaryDirectory() as root:
        for label, cutoff in (("wall_clock", STARTED), ("published_issue", ISSUE)):
            base, before = force(Path(root), cutoff, None)
            late, after = force(Path(root), cutoff, 600)
            exact, on_time = force(Path(root), cutoff, 0)
            receipt[label] = dict(cutoff=cutoff, issue=ISSUE, baseline=before, with_late=after,
                                  with_exact=on_time, late_changes_bytes=late != base,
                                  exact_changes_bytes=exact != base)
            assert (late != base) == (label == "wall_clock")
            assert on_time == [12., 12., 12.] and exact != base
            assert after == ([11., 11., 11.] if label == "wall_clock" else before)
    return receipt


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
