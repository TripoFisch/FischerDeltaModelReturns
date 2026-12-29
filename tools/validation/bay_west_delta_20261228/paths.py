"""Flow-weighted donor ledgers on exactly the previous 25-hour restart."""

import json
import sys
from unittest.mock import patch

import numpy as np
import supply
from transport_trials import qd, water_check

from common_west import DSJ, EMM, HERE, frozen, restart, series

TARGETS = {
    222: [274],
    223: [274],
    416: [495],
    353: [495],
    45: [275, 260],
    352: [432, 433],
}


def run(case):
    st, proof = frozen(case)
    w, src, g, issue, last, tr, clock, *_ = st
    obs = restart(case, st)
    watch = {}
    for name, ch in [(DSJ, 274), (EMM, 495)]:
        _, k, x = next(o for o in obs if o[0] == name)
        assert g.channel_ids[k] == ch
        watch[name] = [float(x), float(g.net.length[k])]
    with patch.object(supply, "TARGETS", TARGETS):
        audit = supply.Ledger(tr, g)
        rr, y, _, budget = qd.run(w, src, g, issue, last, obs, every=3, start=tr)
    previous = series(case, "prior")[1]
    np.testing.assert_array_equal(clock[rr], previous["t"])
    np.testing.assert_allclose(y, previous["y"], rtol=0, atol=1e-5)
    residual = abs(budget["unaccounted"]) / budget["mass_start"]
    assert residual < 1e-6
    water_check(w, proof)
    nodeg = [g.node_ids.index(n) for n in TARGETS]
    ext = [
        (str(name), int(g.node_ids[v]))
        for v, pool, name in zip(g.qext_at, g.qext_pool, g.qext_names, strict=True)
        if not pool and v in nodeg
    ]
    np.savez_compressed(
        HERE / (case + "-paths.npz"),
        keys=audit.keys,
        ports=audit.log,
        totals=audit.totals,
        t=clock[rr],
        residual=residual,
        locations=json.dumps(watch),
        external=json.dumps(ext),
    )
    print(case, watch, residual, ext[:4])


if __name__ == "__main__":
    run(sys.argv[1])
