"""Include the complete parallel connection at Big Break in one restart."""

from copy import deepcopy
from unittest.mock import patch

import numpy as np

from common_west import restart, series, western


def connection(g, tr, ids):
    path = []
    for i, ch in enumerate(ids):
        k = g.channel_ids.index(ch)
        assert np.all(tr.v[g.net.first[k] : g.net.last[k] + 1] > 0)
        a, b = (g.node_ids[n[k]] for n in (g.net.up, g.net.down))
        if i == 0:
            path = [a, b]
        else:
            assert a == path[-1]
            path.append(b)
    return path


def routes(case, st, arm):
    g, tr = st[2], st[5]
    assert connection(g, tr, [275]) == [223, 45] and connection(g, tr, [215, 260]) == [
        223,
        76,
        45,
    ]
    entries = deepcopy(western.CFG["salt_start"])
    s = next(e for e in entries if e["site"] == "DSJ")
    assert 275 in s["channels"] and {215, 260}.isdisjoint(s["channels"])
    s["channels"].extend([215, 260])
    if arm == "broad":
        s["channels"].remove(275)
    elif arm != "both":
        raise ValueError(arm)
    old = series(case, "west")[0]["western"]
    audit = {}
    apply = western.apply

    def witness(state):
        r = apply(state)
        for new, prior in zip(r["gauges"], old["gauges"], strict=True):
            if new["site"] != "DSJ":
                assert new == prior
            else:
                for key in new.keys() - {"added", "limited"}:
                    assert new[key] == prior[key]
        audit.update(r)
        audit["extra_inventory"] = r["added"] - old["added"]
        return r

    with (
        patch.dict(western.CFG, salt_start=entries),
        patch.object(western, "apply", witness),
    ):
        obs = restart(case, st, exact=False)
    assert audit
    return obs, audit
