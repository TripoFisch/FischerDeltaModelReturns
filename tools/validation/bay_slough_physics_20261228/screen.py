import os
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2 import network
from replay_tide import CASES, frozen

import cache_hypothesis as basin
from trial_water import save


def screen(pkg, ss):
    net, h = network.read(pkg / "run/output/hist_fc_mss.h5", 100, 4)
    p = net.pool_names.index("liberty")
    pool = net.pools[p]
    z, a = pool[0]
    knots = np.linspace(0.0, 5.0, 5001)
    x = np.array([basin.volume(z, a, k) for k in knots])
    rows = {}
    for c in CASES:
        os.chdir(ss / "hypothesis" / c)
        st, _ = frozen(c)
        w, _src, g, *_ = st
        vol = w.pool_volume[:, g.pool_names.index("liberty")].astype(float)
        start = float(np.interp(vol[0], x, knots))
        assert 0 < start < 5
        h.initial[2][p][0] = start
        r = rows[c] = {}
        for arm in ("direct", "connected", "travel"):
            net.pools[p] = pool
            info = basin.apply(net, h, arm, ss)
            r[arm] = {
                key: info[key]
                for key in (
                    "bookkeeping_bottom_m",
                    "anchor_m",
                    "constant_m3",
                    "matched_m3",
                    "natural_m3",
                    "old_prism_m3",
                    "new_prism_m3",
                )
            }
            assert info["constant_m3"] < vol.min()
        print(
            c,
            start,
            round(vol.min()),
            [(k, round(b["bookkeeping_bottom_m"], 2)) for k, b in r.items()],
        )
    save("storage-screen.json", rows)


if __name__ == "__main__":
    screen(
        Path("/srv/fdmr-compute/salinity/frozen-20261204"), Path(os.environ["RESEARCH"])
    )
