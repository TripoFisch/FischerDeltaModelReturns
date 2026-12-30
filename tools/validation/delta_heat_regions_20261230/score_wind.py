"""Replay weather scores independently of transported temperature scores."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import judge
import numpy as np
import pairing
from audit import scores
from exchange import diagnostics
from fetch import load, stamp
from freeze import connect, stations
from memory import ARCHIVE
from replay_wind import ARMS, KEYS, MARINE
from review import summarize
from verify import match, measurements, metric


def wind(db, day, folder, receipt, earlier):
    output = {"availability": {}, "scores": {}}
    issue = receipt["issue"]
    old = earlier["wind_speed"]["scores"]["1800"]
    with np.load(folder / (day + "-wind.npz"), allow_pickle=False) as f:
        names = f["sites"].tolist()
        assert names == list(stations())
        times = f["times"]
        hours = (times - issue) / 3600
        assert len(times) == 112 and np.all(np.diff(hours) == 3) and 0 < hours[0] < hours[-1] <= 336
        values = {k: f[k] for k in ARMS}
    bands = {"all": (0, 336), "day1": (0, 24), "days2_7": (24, 168), "second_week": (168, 336)}
    out = output["scores"]["1800"] = {}
    for j, name in enumerate(names):
        reports, _a = measurements(db, stations()[name], "wind_speed", issue, issue + 336 * 3600)
        obs, detail = match(reports, times, 1800)
        assert detail == earlier["wind_speed"]["availability"][name]["1800"]
        output["availability"][name] = detail
        for band, (lo, hi) in bands.items():
            expected = (hours > lo) & (hours <= hi)
            valid = expected & np.isfinite(obs)
            t = out.setdefault(band, {"sites": {}, "possible": int(expected.sum())})
            row = t["sites"][name] = {"n": int(valid.sum())}
            oldrow = old[band]["sites"][name]
            assert row["n"] == oldrow["n"]
            if row["n"]:
                y = obs[valid]
                for m in ARMS:
                    row[m] = metric(y, values[m][valid, j])
                assert row["L"] == oldrow["current"]
                row["site"] = oldrow["site"]
                if "hold" in oldrow:
                    row["hold"] = oldrow["hold"]
    return output


def main(folder, archive):
    assert stamp(archive) == ARCHIVE
    db = connect(archive)
    old = load(MARINE / "join-scores.json")
    power = {}
    station = {}
    try:
        for day in KEYS:
            receipt = load(folder / (day + ".json"))
            for suffix, digest in receipt["array_pins"].items():
                assert stamp(folder / (day + suffix + ".npz")) == digest
            station[day] = {"speed": wind(db, day, folder, receipt, old[day])}
            with (
                np.load(folder / (day + "-flux.npz"), allow_pickle=False) as common,
                np.load(folder / (day + ".npz"), allow_pickle=False) as data,
            ):
                power[day] = diagnostics(common, data, receipt)
    finally:
        db.close()
    with patch.dict(judge.ARMS, {"wind_map": ARMS}):
        water = judge.verify("wind_map", folder, archive, KEYS)
    # Recheck the two borrowed sensitivity series against their original measurement rows.
    controls = {}
    with (
        patch.object(pairing, "MODES", ("base", "L", "aligned", "wind_raw")),
        patch.object(pairing, "WINDOWS", KEYS),
    ):
        prior = pairing.summary(folder, archive)
    for control, filename in (("aligned", "aligned.json"), ("wind_raw", "join.json")):
        orig = load(MARINE.parent / "delta_temp_transfer_20261230" / filename)
        for day, row in prior["issues"].items():
            for band, group in row["metrics"].items():
                for site, values in group.items():
                    assert values[control] == orig["issues"][day]["metrics"][band][site][control]
        controls[control] = True
    weather = {}
    for band in ("all", "day1", "days2_7", "second_week"):
        weather[band] = scores(station, "speed", "1800", band)
        del weather[band]["contrast_rmse"], weather[band]["contrast_points"]
    result = {
        "controls": controls,
        "wind": station,
        "wind_summary": weather,
        "heat": power,
        "water": water,
        "observations": ARCHIVE,
    }
    result["summary"] = summarize(result)
    (folder / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
