"""Match the earlier midpoint interpolation for every supported USGS interval."""

import sys
from replay_tide import CH, CASES, HERE as TR
from breach import HERE, save
import numpy as np
import json


def net_volume(arms):
    points = json.loads((TR / "public-flow.json").read_text())
    out = {}
    for c in CASES:
        with np.load(TR / (c + "-usgs.npz")) as z:
            t = z["t"]
            rows = out[c] = {}
            for ch, observed in zip(z["keys"].tolist(), z["flow"].T, strict=True):
                ok = np.isfinite(observed)
                f = points[str(ch)]["fraction"]
                truth = float(observed[ok].sum() * 900)
                r = rows[str(ch)] = {"n": ok.sum(), "observed_m3": truth}
                for a in arms:
                    with np.load(HERE / (c + "-" + a + ".npz")) as block:
                        step = block["ends"][:, CH.index(ch)] @ np.array([1 - f, f])
                        q = np.interp(
                            t, t[-1] - 150 + np.arange(1 - len(step), 1) * 300, step
                        )
                        total = q[ok].sum() * 900
                        r[a] = dict(
                            net_m3=total,
                            error_m3=total - truth,
                            gross_m3=abs(q[ok]).sum() * 900,
                        )
    return out


if __name__ == "__main__":
    arms = sys.argv[2:]
    table = net_volume(["loopzero", *arms])
    save(sys.argv[1] + "-signed.json", table)
    for a in ["loopzero", *arms]:
        diff = np.array([r["310"][a]["error_m3"] for r in table.values()])
        if a == "loopzero":
            ref = diff
        print(
            a, int((abs(diff) <= abs(ref)).sum()), np.round(diff * 1.0e-6, 2).tolist()
        )
