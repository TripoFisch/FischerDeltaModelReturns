"""Represent each solver transfer once. Positive means flow out of the junction."""

from pathlib import Path
from tempfile import TemporaryDirectory

import fdmr_py
import numpy as np
from fdmr_plugins.transport import reach
from scipy.sparse import csr_matrix


def verify(g, w, cuts):
    # Verify the actual writer on six consecutive quarters, independent of midnight.
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        reach.write(g.net, w, d, g.qext_at, g.qext_pool, step=900, records=cuts[:7])
        files = sorted(p for p in d.glob("*.fdf") if p.name.count(".") == 1)
        rows = []
        for p in files:
            spec = fdmr_py.read_field_file(str(p))
            assert spec[6] == 900
            fields = {
                name: np.asarray(v).reshape(-1, spec[2]) for name, unit, v in spec[7]
            }
            rows.append(np.stack([fields["flow_up"], fields["flow_down"]], axis=2))
        actual = np.concatenate(rows)
        np.testing.assert_array_equal(actual, w.flow[cuts[:7]])
        return int(actual.size)


class System:
    def __init__(self, g, w, cuts):
        self.g = g
        self.count = len(cuts) - 1
        self.written = verify(g, w, cuts)
        net = g.net
        n = net.nodes
        p = len(net.up)
        self.p = p
        nextgroup = n
        indices = []
        stores = []
        cols = []
        groups = []
        kinds = []
        ncol = 0
        volumes = []
        scale = []
        self.allfaces = 0
        window = slice(int(cuts[0]), int(cuts[-1] + 1))

        def add(q, group, a, kind, b=None):
            nonlocal ncol
            v = q[window]
            assert v.ndim == 2 and np.isfinite(v).all()
            self.allfaces += v.shape[1]
            use = np.flatnonzero((v != 0).any(axis=0))
            if not len(use):
                return
            ix = np.arange(ncol, ncol + len(use))
            ncol += len(use)
            cols.append(v[:, use])
            groups.extend(np.asarray(group)[use])
            kinds.extend([kind] * len(use))
            for sign, at in [(1, a), (-1, b)]:
                if at is None:
                    continue
                valid = np.asarray(at)[use] >= 0
                stores.extend(np.asarray(at)[use][valid])
                indices.extend(ix[valid])
                scale.extend([sign] * int(valid.sum()))

        add(w.flow[:, :, 0], net.up, np.arange(p), "channel")
        add(-w.flow[:, :, 1], net.down, np.arange(p), "channel")
        add(w.opening_flow, net.open_node, p + net.open_pool, "pool")
        external = np.array(g.qext_at, dtype=int)
        topool = np.asarray(g.qext_pool, dtype=bool)
        targets = np.where(topool, p + external, -1)
        external[topool] = np.arange(nextgroup, nextgroup + topool.sum())
        nextgroup += int(topool.sum())
        add(np.where(topool[None, :], w.qext, -w.qext), external, targets, "external")
        volumes.extend([w.volume[window], w.pool_volume[window]])
        b0 = p + net.pools
        for i, b in enumerate(net.basins):
            m = len(b.face_a)
            add(
                w.basin_flow[i][:, :m],
                np.arange(nextgroup, nextgroup + m),
                b0 + b.face_b,
                "face",
                b0 + b.face_a,
            )
            nextgroup += m
            add(w.basin_flow[i][:, m:], b.bank_node, b0 + b.bank_cell, "bank")
            volumes.append(w.basin_volume[i][window])
            b0 += b.cells
        self.groups = np.array(groups)
        self.kinds = np.array(kinds)
        self.q = np.column_stack(cols).astype(float)
        self.v = np.column_stack(volumes).astype(float)
        assert np.isfinite(self.v).all() and self.v.shape == (self.count * 3 + 1, b0)
        self.base = net
        self.n = n
        self.incidence = csr_matrix(
            (np.array(scale, float), (stores, indices)), shape=(b0, ncol)
        )
        self.junction = csr_matrix(
            (np.ones(ncol), (self.groups, np.arange(ncol))), shape=(nextgroup, ncol)
        )
        self.boundary = np.array(net.is_boundary, dtype=bool)
        self.reference = self.q[1:].reshape((self.count, 3, ncol))
        self.mean = self.reference.mean(axis=1, keepdims=True)
        self.event = (
            np.sign(self.reference[:, 1:]) != np.sign(self.reference[:, :-1])
        ).any(axis=1)
        self.graph = self.junction[:n, :]
        self.node_event = (self.junction @ self.event.T).T > 0
        self.activevol = np.flatnonzero(np.diff(self.incidence.indptr) > 0)
        self.storage = self.incidence[self.activevol, :]
        self.vsmall = self.v[:, self.activevol]
        self.links = abs(self.storage)
        self.basevolume = self.balance(self.reference)

    def balance(self, q):
        m = (self.storage @ q.reshape(-1, q.shape[-1]).T).T
        passed = 300 * m.reshape(self.count, 3, -1).cumsum(axis=1)
        return (
            self.vsmall[:-1:3, None, :]
            + passed
            - self.vsmall[1:].reshape(self.count, 3, -1)
        )

    def info(self):
        return {
            "quarters": self.count,
            "channels": self.p,
            "groups": self.n,
            "connections": self.allfaces,
            "active": len(self.kinds),
            "active_stores": len(self.activevol),
            "stores": self.v.shape[1],
            "stored_verified": self.written,
            "groups_active": len(set(self.groups)),
            "counts": {
                kind: int(np.sum(self.kinds == kind))
                for kind in ["channel", "pool", "external", "bank", "face"]
            },
        }
