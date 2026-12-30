"""Reconstitute the two slough end signals after checking every midpoint."""
from pathlib import Path
import pickle
import sys
import json

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of

from fork_project import DATES, SITES, OLD
from shear_score import W, CASES, digest
from get_meter import SITES as PAIR


def sample(day, src, folder):
    label = DATES[day]
    net = W / day / "network.pickle"
    archive = OLD / ("seasonbend-" + label + "-control.npz")
    stamp = json.loads(archive.with_suffix(".json").read_bytes())
    assert digest(archive) == stamp["sources"][archive.name]
    assert digest(net) == CASES[day]["water_sha256"]
    with net.open("rb") as f:
        g, h, _, z = pickle.load(f)
    ticks = clock_of(g, h)
    result = {}
    with np.load(src / (label + ".npz"), allow_pickle=False) as check, np.load(archive, allow_pickle=False) as prior:
        t = result["t"] = check["t"]
        assert t[0] == stamp["origin"] + 900 and t[-1] == stamp["end"] and len(t) == 1344
        ix = np.searchsorted(ticks, t)
        np.testing.assert_array_equal(ticks[ix], t)
        np.testing.assert_array_equal(prior["t"][3::3], t)
        for station in PAIR:
            j = list(SITES).index(station)
            channel = SITES[station]
            k = g.channel_ids.index(channel)
            p = list(prior["ids"]).index(channel)
            up, down = g.node_ids[g.net.up[k]], g.node_ids[g.net.down[k]]
            np.testing.assert_array_equal(prior["edges"][p], [up, down])
            result[station + "_nodes"] = np.array([up, down], dtype=int)
            for method, name in [("base", None), ("earlier", "q"), ("dsm", "ref")]:
                if method == "base":
                    flow = h.flow[ix, k]
                    level = z[k][ix][:, [0, -1]]
                else:
                    flow = prior[name][3::3, p]
                    level = prior["z" if name == "q" else "ref_z"][3::3, p]
                values = np.stack([flow, level], axis=-1).astype(float)
                assert values.shape == (1344, 2, 2) and np.isfinite(values).all()
                np.testing.assert_allclose(values.mean(axis=1), check[method][:, j], atol=1.e-9, rtol=0)
                result[station + "_" + method] = values
    np.savez(folder / (label + ".npz"), **result)
    print(day, "midpoints reproduced", result["SUT_nodes"], result["SSS_nodes"], flush=True)


if __name__ == "__main__":
    for day in DATES:
        sample(day, Path(sys.argv[1]), Path(sys.argv[2]))
