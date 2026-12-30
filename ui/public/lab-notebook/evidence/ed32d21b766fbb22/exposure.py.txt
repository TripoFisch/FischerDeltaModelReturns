"""Check the exchange partition during warmup on identical pre-issue weather."""

import json
import sys
from pathlib import Path

import numpy as np
from memory import SITES, digest, oq, pass_water
from trace_heat import KEYS, load

EXTRA = ("blend", "bulk")


def activate(sky, initial, key, cut):
    assert key in EXTRA
    # "future" chooses a flux law. It does not select measured vs predicted
    # weather. Both weather arrays have identical data up through the issue.
    assert not sky.future[: cut + 1].any()
    for name in ("air", "dew", "cloud", "sun", "wind"):
        a = getattr(sky, name)
        b = getattr(sky.other, name)
        np.testing.assert_array_equal(a[: cut + 1], b[: cut + 1])
    assert np.all((sky.pressure[: cut + 1] > 70000) & (sky.pressure[: cut + 1] < 110000))
    sky.future[: cut + 1] = True
    if key == "bulk":
        blend = sky.flux
        original = oq.surface_exchange.Atmosphere.flux
        sky.flux = lambda i, t: 2 * blend(i, t) - original(sky, i, t)
    return sky


def run(day, work, root, out):
    assert day in KEYS
    case = load(day, work, root / "season" / "09-18")
    _, sha, cfg, data, g, _, _, clock = case
    end = int(np.searchsorted(clock, data["issue"]))
    assert clock[end] == data["issue"] and end % 3 == 0
    ref = json.loads((out / (day + ".json")).read_bytes())
    assert ref["water"] == sha and ref["issue"] == data["issue"]
    cols = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    rows = [cols[s] for s in SITES]
    outputs = {}
    budgets = {}
    for key in EXTRA:
        # Same legacy branch and thermal transport. Change pre-issue flux only.
        def make(sky, initial, arm=key):
            return activate(sky, initial, arm, end)

        v, _, budget = pass_water(case, 1, end, layer=make)
        assert budget["relative_error"] < 1e-7 and np.isfinite(v).all()
        assert float(v[0, 0]) == ref["initial"]
        outputs[key] = v[:, rows]
        budgets[key] = budget
        print(day, key, flush=True)
    path = out / (day + "-air.npz")
    np.savez(path, times=clock[: end + 1 : 3], sites=SITES, **outputs)
    (out / (day + "-air.json")).write_text(
        json.dumps({"budgets": budgets, "arrays": digest(path)}, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
