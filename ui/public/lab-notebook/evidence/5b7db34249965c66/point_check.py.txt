"""Evaluate point transfer against every available optical reading, including extremes."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import replay
import score_wake as scorer
from read_points import ALTERNATIVES, MODES
from river_events import SPECS, event, observations


def reader(folder, modes, d):
    assert modes[: len(MODES)] == MODES
    # An unmodified channel run, with no intervention control. Validate
    # against the older, independent all-channel digest in the manifest.
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    both = json.loads((folder / f"{d}-both.json").read_bytes())
    if (
        both["channel_hash"] != ref["sediment"]["channel_sha256"]
        or both["water"] != ref["water_sha256"]
        or both["source"] != ref["input_sha256"]
        or both["closure"]["relative_error"] > 1e-7
        or abs(both["local"]["error_kg"]) > 1e-5
    ):
        raise ValueError("Control run changed")
    r = {"both": both}
    with np.load(folder / f"{d}-both.npz") as control:
        np.testing.assert_array_equal(
            control["times"], np.arange(ref["issue"] + 900, ref["last"] + 1, 900)
        )
        assert control["sites"].tolist() == list(SPECS)
        state = {"both": control["ssc"].astype(float)}
    if state["both"].min() < 0 or not np.isfinite(state["both"]).all():
        raise ValueError("Invalid concentration")
    state["zero"] = state["both"]
    r["geometry"] = json.loads((folder / (d + "-geometry.json")).read_bytes())
    with np.load(folder / f"{d}-samples.npz") as z:
        for k in ALTERNATIVES:
            state[k] = np.column_stack([z[s + "_" + k] for s in SPECS])
            assert np.isfinite(state[k]).all() and np.min(state[k]) >= 0
    return state, r


def envelope(x, y, mask):
    if not mask.any():
        return {"n": 0}
    low = x[mask].min(axis=1)
    high = x[mask].max(axis=1)
    a = y[mask]
    return {
        "n": len(a),
        "fraction_bounded": np.mean((low <= a) & (a <= high)),
        "above_max": int((a > high).sum()),
        "below_min": int((a < low).sum()),
        "mean_low": low.mean(),
        "mean_high": high.mean(),
        "mean_observed": a.mean(),
    }


def compare(web, folder, modes, source):
    with patch.object(scorer, "trusted", source):
        records, replays = scorer.compare(web, folder, modes)
    results = scorer.summarize(records, modes)
    results["replays"] = replays
    results["zero_role"] = (
        "Reference alias required for paired scorer, no alternate run"
    )
    values = {}
    for d, s, (t, raw, proxy, *_) in observations(web):
        if d not in replay.DATES:
            continue
        l = event(raw[100:], 6)[0]
        with np.load(folder / f"{d}-samples.npz") as z:
            np.testing.assert_array_equal(z["times"], t[100:])
            x = z[s]
        values[d + "-" + s] = {
            name: envelope(x, proxy[100:], mask)
            for name, mask in (("all", l >= 0), ("high", l > 0), ("sustained", l == 4))
        }
    criterion = [
        v["high"]["fraction_bounded"]
        for k, v in values.items()
        if k.endswith("-OH4") and v["high"]["n"]
    ]
    results["envelope"] = values
    results["captures_oh4"] = bool(len(criterion) >= 2 and min(criterion) >= 0.5)
    for mode in modes[2:]:
        result = results["guards"][mode]
        result["event_ok"] = all(
            results["all"][tag][mode][e] < results["all"][tag]["both"][e]
            for tag in ("ordinary", "sustained")
            for e in ("mae", "rmse")
        )
        result["all_required"] = result["event_ok"] and result["passes"]
    return results


if __name__ == "__main__":
    r = compare(Path(sys.argv[1]), Path(sys.argv[2]), MODES, reader)
    Path(sys.argv[3]).write_text(json.dumps(r, allow_nan=False, indent=2) + "\n")
    scorer.display(r)
    for s, x in r["envelope"].items():
        if s.endswith("OH4"):
            print(s, x["high"], x["sustained"])
