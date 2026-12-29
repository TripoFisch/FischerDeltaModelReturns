"""Analytical reduction, restricted to Liberty's one existing free aperture."""

import copy
from math import fsum, isclose
import numpy as np


def reduce_ports(ports, initial):
    q, z = [], []
    first = ports[0]
    for a, s in zip(ports, initial[1:], strict=True):
        node, cin, cout, gate, other = a
        if gate != -1 or other or min(cin, cout) < 0:
            raise ValueError("unsupported aperture")
        if cin == cout == s == 0:
            continue
        if (
            node != first[0]
            or min(cin, cout) <= 0
            or not isclose(cin * first[2], cout * first[1], rel_tol=1e-14)
        ):
            raise ValueError("distinct apertures")
        q.append(s)
        z.append(a)
    return [(first[0], fsum(a[1] for a in z), fsum(a[2] for a in z), -1, [])], [
        initial[0],
        fsum(q),
    ]


def exact(net, h, apply):
    out = {}
    for mode in ("null", "closed", "bothfixed"):
        n, r = copy.deepcopy((net, h))
        edit = apply(n, r, mode)
        p = net.pool_names.index("liberty")
        curve, ports, source = n.pools[p]
        try:
            single, init = reduce_ports(ports, r.initial[2][p])
        except ValueError:
            assert mode == "bothfixed"
            out[mode] = {"distinct": True}
            continue
        assert mode != "bothfixed" and single == net.pools[p][1]
        assert (
            init == list(h.initial[2][p])
            and n.pool_columns[p][:1] == net.pool_columns[p]
        )
        n.pools[p] = (curve, single, source)
        n.pool_columns[p] = n.pool_columns[p][:1]
        r.initial[2][p] = init
        # The other pools, network and rules have not been edited.
        np.testing.assert_equal(n.pool_columns, net.pool_columns)
        np.testing.assert_equal(n.pools[p][1], net.pools[p][1])
        np.testing.assert_equal(r.initial[2], h.initial[2])
        v = np.array([-101.25, -1.0, 0.0, 1.0, 101.25, init[1]])
        scatter = np.array([v * a[1] / single[0][1] for a in ports])
        gap = np.max(abs(scatter.sum(0) - v) / np.maximum(1.0, abs(v)))
        assert gap < 5.0e-16
        out[mode] = dict(
            canonical=True,
            columns=len(ports),
            scatter_error=gap,
            start=edit["initial_total_q_m3s"],
        )
    return out
