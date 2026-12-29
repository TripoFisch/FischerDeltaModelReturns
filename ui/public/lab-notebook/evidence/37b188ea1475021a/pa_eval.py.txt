"""Score the new observations with the original forecast routines."""

import sys
from datetime import datetime

import numpy as np
from pt_eval import MODES, oxygen, summaries

from pa_lock import verify
from pa_source import (
    YEARS,
    H,
    acquire,
    civil_stamp,
    clock,
    crosscheck,
    frame,
    save,
    timeline,
)


def run(year):
    verify()
    cache = {clock: timeline(year, clock) for clock in (True, False)}
    support = {"primary": cache[False][-1], "alternate": cache[True][-1], "windows": {}}
    all_runs = {}
    alerts = {}
    intervals = {}
    for mode in MODES:
        *args, doc, solo = frame(year, mode, cache)
        support["windows"][mode] = doc
        raw = oxygen(*solo, doc["age"])
        if doc["paired"]:
            score, flags, bands = summaries(*args, doc)
            all_runs[mode] = score | {"oxygen_only": raw}
            alerts[mode] = flags
            intervals[mode] = bands
        else:
            all_runs[mode] = {"paired": False, "oxygen_only": raw}
    for key, value in (
        ("support", support),
        ("replay", all_runs),
        ("alerts", alerts),
        ("range", intervals),
    ):
        save(f"{key}-{year}", value)
    print(year, [(k, v["paired"], v["oxygen"]) for k, v in support["windows"].items()])


def tests():
    entries = {}
    for year, d in ((2024, 3), (2026, 1)):
        assert civil_stamp(datetime(year, 11, d, 1), True) is None
        assert civil_stamp(datetime(year, 11, d, 2), True) == clock(
            f"{year}-11-{d:02d}T02:00"
        )
        assert (
            civil_stamp(datetime(year, 11, d, 0), True)
            == clock(f"{year}-11-{d:02d}") - H
        )
        t = np.arange(clock(f"{year}-10-23") + H, clock(f"{year}-12-23") + 1, H)
        v = np.empty((2, 2, len(t)))
        v[:, 0] = 13.0
        v[:, 1] = 8.0
        cache = {k: (t, v, np.zeros_like(v, bool), {}) for k in (True, False)}
        for mode in MODES:
            *args, doc, _ = frame(year, mode, cache)
            assert doc["paired"] == 44
            if mode != "base":
                continue
            record, _, bounds = summaries(*args, doc)
            assert record["eligible"]["local_analog"] == 26
            assert bounds["T"]["eligible"][-1] == 23
            error = max(
                z["short"]["rmse"]
                for x in record["scores"].values()
                for k, z in x.items()
                if not k.startswith("WQ")
            )
            assert error < 1e-9
            entries[year] = {
                "error": error,
                "eligible": record["eligible"],
                "latest": bounds["T"]["eligible"][-1],
            }
    save("test", entries)


if __name__ == "__main__":
    key = sys.argv[1]
    if key == "tests":
        tests()
    elif key == "acquire":
        acquire()
    elif key == "formats":
        verify()
        save("formats", crosscheck())
    else:
        assert int(key) in YEARS
        run(int(key))
