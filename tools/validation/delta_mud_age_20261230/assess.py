"""Shared optical support, unweighted site scores, and deletion sensitivity."""

import json
from pathlib import Path
import sys
import tomllib
from unittest.mock import patch

import numpy as np
import score_mud as score
from aging import CHOICES, DRAG, FLOCS
from replay import ROOT, DATES, REFERENCE


def read(folder, obsdir, date, choices):
    manifest = json.loads(REFERENCE.read_bytes())
    ref = manifest["inputs"][date]
    ticks = np.arange(ref["issue"] - 99 * 900, ref["last"] + 1, 900)
    rows = score.archive(obsdir, date, manifest)
    specs = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    arrays = {}
    ledger = {}
    for mode in choices:
        path = folder / (date + "-" + mode)
        with np.load(path.with_suffix(".npz")) as state:
            assert state["sites"].tolist() == [s["site"] for s in specs]
            np.testing.assert_array_equal(state["times"], ticks[100:])
            arrays[mode] = state["ssc"].astype(float)
            assert np.isfinite(arrays[mode]).all() and arrays[mode].min() >= 0
        item = ledger[mode] = json.loads(path.with_suffix(".json").read_bytes())
        assert item["date"] == date and item["mode"] == mode
        assert (
            item["source"] == ref["input_sha256"]
            and item["water"] == ref["water_sha256"]
        )
        assert item["issue"] == ledger["both"]["issue"]
        assert abs(item["closure"]["relative_error"]) < 1e-7
    assert ledger["both"]["channel_hash"] == ref["sediment"]["channel_sha256"]
    sites = {}
    for ix, spec in enumerate(specs):
        site = spec["site"]
        obs, details = score.optics(spec, rows, ticks)
        expected = manifest["results"][date][site]["historical"]
        assert details["measured"] == expected["optical"]["observed"]
        omit = obs.copy()
        if np.isfinite(omit).any():
            omit[np.nanargmax(omit)] = np.nan
        estimates = {k: a[:, ix] for k, a in arrays.items()}
        if details["hold_value"] is not None:
            estimates["hold"] = np.full(len(obs), details["hold_value"])
        scores = {k: score.evaluate(a, obs) for k, a in estimates.items()}
        for k, a in estimates.items():
            scores[k]["drop_max"] = score.errors(a, omit)
        sites[site] = dict(observations=details, scores=scores)
    return dict(sites=sites, ledger=ledger)


def balanced(data, mode, omit="", peak=False, matched=False):
    """Omit one station or one start without reweighting the remaining stations."""
    group = {}
    for date, row in data.items():
        for site, item in row["sites"].items():
            if omit in (date, site) or (matched and "hold" not in item["scores"]):
                continue
            s = item["scores"][mode]
            x = s["drop_max"] if peak else s["error"]["all"]
            if x["n"]:
                group.setdefault(site, []).append([x["mae"], x["rmse"]])
    vals = np.mean([np.mean(a, axis=0) for a in group.values()], axis=0)
    return dict(mae=vals[0], rmse=vals[1], periods=sum(map(len, group.values())))


def summarize(data, choices, trials):
    with patch.object(score, "TRIALS", trials):
        result = score.aggregate(data, choices)
    for k, v in result.items():
        v["leave_out"] = {
            s: balanced(data, k, omit=s) for s in (*DATES, *data[DATES[0]]["sites"])
        }
        v["drop_max"] = balanced(data, k, peak=True)
        v["matched"] = balanced(data, k, matched=True)
    result["hold"] = dict(matched=balanced(data, "hold", matched=True))
    return result


def run(
    folder,
    obsdir,
    out,
    choices=CHOICES + DRAG + FLOCS,
    trials=CHOICES[2:] + DRAG + ("field", "mean", "scaled"),
):
    data = {date: read(folder, obsdir, date, choices) for date in DATES}
    summary = summarize(data, choices, trials)
    for file, d in [("scores", data), ("summary", summary)]:
        (out / (file + ".json")).write_text(
            json.dumps(d, indent=2, allow_nan=False) + "\n"
        )
    for k, v in summary.items():
        print(k, v["matched"], v.get("regressions"), v.get("passes"))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
