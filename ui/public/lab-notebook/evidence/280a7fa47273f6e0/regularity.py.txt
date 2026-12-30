"""Binary shoreline inference from censored stage observations. No hydraulic flux."""

from dataclasses import dataclass
from itertools import product

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow


@dataclass(frozen=True)
class Network:
    kept: np.ndarray
    a: np.ndarray
    b: np.ndarray
    count: int

    @classmethod
    def build(cls, mask, group):
        if (
            mask.ndim != 2
            or mask.shape != group.shape
            or mask.dtype != bool
            or not mask.any()
        ):
            raise ValueError("Expected a nonempty two-dimensional active region")
        ids = np.full(mask.shape, -1, dtype=int)
        n = int(mask.sum())
        ids[mask] = np.arange(n)
        left = []
        right = []
        for off in (0, 1):
            i = ids.swapaxes(0, off)
            g = group.swapaxes(0, off)
            ok = (i[1:] >= 0) & (i[:-1] >= 0) & (g[1:] == g[:-1])
            left.extend(i[:-1][ok])
            right.extend(i[1:][ok])
        return cls(
            mask.copy(), np.asarray(left, dtype=int), np.asarray(right, dtype=int), n
        )

    def solve(self, dry, wet, wants_water, weight):
        # Lexicographic objective. First minimize observation conflicts and
        # exposed edges, then the number of departed prior decisions.
        factor = self.count + 1
        if weight < 0 or 4.0 * weight != round(4.0 * weight):
            raise ValueError("Costs must be whole quarters of one mismatch")
        if any(v.shape != (self.count,) for v in (dry, wet, wants_water)):
            raise ValueError("Incorrect number of costs")
        if not all(
            np.issubdtype(v.dtype, np.integer) and (v >= 0).all() for v in (dry, wet)
        ):
            raise ValueError("Non-negative integer costs required")
        if max(float(dry.max()), float(wet.max()), weight) * 4 * factor + 1 >= 2**31:
            raise ValueError("Cost exceeds the exact capacity range")
        a, b = self.a, self.b
        edge = np.full(len(a), round(4 * weight) * factor, dtype=np.int64)
        base = 4 * factor
        cost_dry = base * dry.astype(np.int64) + wants_water
        cost_wet = base * wet.astype(np.int64) + (~wants_water)
        n = self.count
        source = n
        sink = n + 1
        vertices = np.arange(n)
        capacity = csr_matrix(
            (
                np.r_[edge, edge, cost_dry, cost_wet],
                (
                    np.r_[a, b, np.full(n, source), vertices],
                    np.r_[b, a, vertices, np.full(n, sink)],
                ),
            ),
            shape=(n + 2, n + 2),
        )
        capacity.eliminate_zeros()
        flow = maximum_flow(capacity, source, sink)
        residual = capacity - flow.flow
        residual.eliminate_zeros()
        assert (residual.data >= 0).all()
        reached = breadth_first_order(
            residual, source, directed=True, return_predecessors=False
        )
        assert sink not in reached
        flags = np.zeros(n + 2, dtype=bool)
        flags[reached] = True
        answer = flags[:n]
        score = int(
            np.where(answer, cost_wet, cost_dry).sum()
            + edge[answer[a] != answer[b]].sum()
        )
        assert score == flow.flow_value
        proposed = np.zeros(self.kept.shape, bool)
        proposed[self.kept] = answer
        return proposed


@dataclass(frozen=True)
class Surface:
    levels: np.ndarray
    prefixes: np.ndarray
    suffixes: np.ndarray
    preference: np.ndarray

    @classmethod
    def fit(cls, h, ok, wet, reference):
        h = np.asarray(h, dtype=float)
        if (
            h.ndim != 1
            or len(h) < 2
            or not np.isfinite(h).all()
            or not np.isfinite(reference)
            or ok.ndim != 2
            or len(h) != ok.shape[0]
            or wet.shape != ok.shape
        ):
            raise ValueError("Missing or nonfinite training support")
        s = np.unique(h)
        levels = np.unique(
            np.r_[
                -np.inf,
                reference,
                s.min() - 0.01,
                0.5 * (s[:-1] + s[1:]),
                s.max() + 0.01,
                np.inf,
            ]
        )
        err = np.stack([(ok & ((h[:, None] > v) != wet)).sum(axis=0) for v in levels])
        sort = np.argsort(abs(levels - reference), kind="stable")
        best = levels[sort[err[sort].argmin(axis=0)]]
        return cls(
            levels,
            np.minimum.accumulate(err, axis=0),
            np.minimum.accumulate(err[::-1], axis=0)[::-1],
            best,
        )

    def costs(self, h):
        if not np.isfinite(h):
            raise ValueError("Nonfinite target level")
        k = np.searchsorted(self.levels, h, side="left")
        lost = self.prefixes[k - 1]
        left = self.suffixes[k]
        low = np.minimum(lost, left)
        return left - low, lost - low, self.preference < h


def checks():
    n = Network.build(np.ones((2, 3), bool), np.array([[0, 0, 1], [0, 0, 1]]))
    assert len(n.a) == 5
    known = np.zeros((4, 6), bool)
    known[:, :] = True
    known[0, 0] = False
    visible = np.array(
        [
            [0, 0, 0, 0, 0, 1],
            [1, 0, 0, 1, 0, 1],
            [0, 1, 0, 1, 1, 1],
            [1, 1, 0, 1, 1, 1],
        ],
        bool,
    )
    z = np.array([1.0, 2.0, 3.0, 4.0])
    a = Surface.fit(z, known, visible, 2.5)
    b = Surface.fit(z[::-1] + 10.0, known[::-1], visible[::-1], 12.5)
    visited = 0
    for cost in (0.0, 0.25, 0.5, 1.0):
        prev = np.zeros((2, 3), bool)
        for height in np.arange(0.5, 5.0, 0.25):
            dry, wet, preference = a.costs(height)
            chosen = n.solve(dry, wet, preference, cost)
            assert np.array_equal(chosen, n.solve(*b.costs(height + 10.0), cost))
            if cost == 0:
                assert np.array_equal(chosen[n.kept], preference)
            assert not np.any(prev & ~chosen)
            prev = chosen

            def objective(mask):
                loss = (
                    np.where(mask, wet, dry).sum()
                    + cost * (mask[n.a] != mask[n.b]).sum()
                )
                return loss, int((mask != preference).sum())

            assert objective(chosen[n.kept]) == min(
                objective(np.asarray(u)) for u in product([False, True], repeat=6)
            )
            visited += 1
    blank = np.ones((1, 3), bool)
    blank[0, 1] = False
    separate = Network.build(blank, blank)
    assert not len(separate.a)
    return dict(
        scenarios=visited,
        patterns_under_each=64,
        translated=True,
        reordered=True,
        no_crossing=True,
    )
