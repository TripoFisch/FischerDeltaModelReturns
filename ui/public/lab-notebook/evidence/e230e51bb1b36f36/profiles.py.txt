"""Same graph, two independent vertical velocity assumptions."""
import json
from pathlib import Path
import sys

import numpy as np

from fork_project import SITES as FORK, DATES
from shear import advance, coefficients, DT
from shear_score import get, evaluate
from components import OMEGA

MODES = ("identity", "memory", "power", "penetration")


def physics(shape, weight):
    # Convert the implicit update weight to the dimensionless diffusion rate.
    rate = weight / (1 - weight)
    fraction = np.minimum(1., np.sqrt(2 * rate / (np.pi**2 * OMEGA * DT)))
    active_rate = np.divide(rate, fraction**2, out=np.zeros_like(rate), where=fraction > 0.)
    assert np.all((0 <= fraction) & (fraction <= 1))
    return {"identity": (np.zeros_like(shape), weight),
            "memory": (shape, weight),
            "power": (np.full_like(shape, 1 / 63), weight),
            "penetration": (shape * (2 * fraction - fraction**2), active_rate / (1 + active_rate))}, fraction


def replay(day, src, folder):
    net, q, sites = get(day)
    main_count = len(sites)
    if day in DATES:
        added = np.array([list(net["codes"]).index(c) for c in FORK.values()])
        sites = np.r_[sites, added]
        net["fractions"] = np.r_[net["fractions"], np.full(len(added), .5)]
    _, _, shape, weight = coefficients(net)
    trials, fractions = physics(shape, weight)
    out, checks, fork = {}, {}, {}
    for mode in MODES:
        change, checks[mode] = advance(net, q, sites, *trials[mode])
        out[mode] = change[:, :main_count]
        if day in DATES:
            fork[mode] = change[:, main_count:]
    if day in DATES:
        name = DATES[day]
        with np.load(src / (name + ".npz"), allow_pickle=False) as f:
            saved = dict(f)
        np.testing.assert_array_equal(net["clock"], saved["t"])
        np.testing.assert_allclose(saved["base"], saved["base"] + fork["identity"], atol=1e-10)
        np.testing.assert_allclose(saved["shear"], saved["base"] + fork["memory"], atol=1e-10)
        for mode in ("power", "penetration"):
            saved[mode] = saved["base"] + fork[mode]
        np.savez(folder / (name + ".npz"), **saved)
        meta = src / (name + ".json")
        (folder / meta.name).write_bytes(meta.read_bytes())
    result = evaluate(day, net, out, checks)
    result["less_than_full"] = int(np.sum(fractions < 1))
    result["minimum_fraction"] = float(fractions.min())
    result["fractions_at_sites"] = fractions[sites].tolist()
    return result


if __name__ == "__main__":
    from fork_grade import run

    folder = Path(sys.argv[2])
    for day in sys.argv[3:]:
        record = replay(day, Path(sys.argv[1]), folder)
        (folder / (day + ".json")).write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")
        print(day, record["less_than_full"], round(record["minimum_fraction"], 5))
    (folder / "paired.json").write_text(json.dumps(run(folder, ("power", "penetration")), indent=1,
                                                  allow_nan=False) + "\n")
