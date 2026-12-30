"""Frozen cross-study comparison of prior weather, water and gauge corrections."""

from pathlib import Path
import json
from statistics import mean
import sys
import numpy as np

from clock_scores import SITES, KEYS, HERE as CYCLES, study
from parcels import verify
from agreement import apply as adjust


HERE = Path(__file__).resolve().parent
AIR = HERE.parent / "delta_spatial_air_20261230" / "results.json"
MODES = ("I", "D", "N", "P")


def inputs(root):
    verify(root)
    receipts = json.loads(AIR.read_bytes())["receipts"]
    for key in KEYS:
        file = root / "spatialair" / (key + ".json")
        checked = receipts[key]
        assert checked == json.loads(file.read_bytes())
        assert len(checked["budgets"]) == 6
        for b in checked["budgets"].values():
            assert max(b["relative_error"], b["restart_relative"]) < 1.0e-7
        with (
            np.load(file.with_suffix(".npz")) as m,
            np.load(root / "travelsky" / (key + ".npz")) as t,
        ):
            assert tuple(m["sites"]) == tuple(t["sites"]) == tuple(SITES)
            for a, b in (("times", "times"), ("TL", "eligible"), ("without", "paired")):
                np.testing.assert_array_equal(m[a], t[b])


def weather(replay, origin, lead):
    key, root, j, _ = replay
    with np.load(root / "spatialair" / (key + ".npz")) as packet:
        assert tuple(packet["sites"]) == tuple(SITES)
        np.testing.assert_array_equal(packet["times"][: len(lead)], origin + lead)
        return {n: packet[n][: len(lead), j].astype(float) for n in MODES}


def apply(origin, lead, past, held, model, anchor, shifted, *, replay):
    earlier, _ = adjust(origin, lead, past, held, model, anchor, shifted, replay=replay)
    raw = weather(replay, origin, lead)
    out = dict(previous=earlier["discount"], **raw)
    weights = {}
    for k, f in raw.items():
        row, details = adjust(
            origin,
            lead,
            past,
            held,
            f,
            anchor,
            f - f[:100].mean() + anchor,
            replay=replay,
        )
        out["adjusted_" + k] = row["discount"]
        weights[k] = details["weight"]
    return out, dict(weights=weights)


def reference(tables, name, control):
    v = tables["all"]
    gains = {k: r[control] - r[name] for k, r in v["starts"].items()}
    omitted = {k: mean(x for j, x in gains.items() if k != j) for k in gains}
    return dict(
        wins=sum(g > 0 for g in gains.values()),
        gain=mean(gains.values()),
        omitted=omitted,
        station_ratios={s: r[name] / r[control] for s, r in v["sites"].items()},
        lead_ratios={
            s: r["equal"][name] / r["equal"][control] for s, r in tables.items()
        },
    )


def result(root, archive):
    inputs(root)
    v = study(root, archive, apply)
    other = json.loads(AIR.read_bytes())["cases"]
    previous = json.loads((CYCLES / "agreement.json").read_bytes())["records"]
    for key, issue in v["records"].items():
        for win, rows in issue.items():
            for site, z in rows.items():
                assert z["previous"] == previous[key][win][site]["discount"]
                if win == "all":
                    for mode in MODES:
                        assert z[mode] == other[key]["all"][site][mode]
    for mode in MODES:
        name = "adjusted_" + mode
        check = v["checks"][name]
        prior = reference(v["summary"], name, "previous")
        check["uniform_discount"] = prior
        check["same_weather"] = reference(v["summary"], name, mode)
        check["passes_spatial"] = (
            check["passes"] and prior["gain"] > 0 and prior["omitted"]["08-19"] > 0
        )
    return v


if __name__ == "__main__":
    print(json.dumps(result(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
