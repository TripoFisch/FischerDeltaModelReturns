"""Extract supported straight edges and paired strips on a projected image lattice."""

from dataclasses import dataclass
import numpy as np
from scipy.ndimage import label


@dataclass(frozen=True, order=True)
class Edge:
    length: int
    vertical: bool
    line: int
    start: int
    wet_sign: int

    def points(self, offset=0.0, trim=0.0, n=2):
        # In pixel coordinates. Positive offset always points toward the wet side.
        loc = np.full(n, self.line + self.wet_sign * offset)
        along = np.linspace(self.start + trim, self.start + self.length - trim, n)
        return (loc, along) if self.vertical else (along, loc)

    def paired(self, shape, width):
        if len(shape) != 2 or type(width) != int or width < 1:
            raise ValueError("Positive pixel width required")
        valid = []
        for step in range(width):
            pair = []
            for sign in (1, -1):
                x, y = self.points(sign * (step + 0.5), 0.5, self.length)
                pair.append((y.astype(int), x.astype(int)))
            (j, i), (r, c) = pair
            ok = (
                (np.minimum(i, c) >= 0)
                & (np.minimum(j, r) >= 0)
                & (np.maximum(i, c) < shape[1])
                & (np.maximum(j, r) < shape[0])
            )
            valid.append(np.stack([j[ok], i[ok], r[ok], c[ok]]))
        a, b, c, d = np.concatenate(valid, axis=1)
        return (a, b), (c, d)


def runs(wet, dry):
    if (
        wet.ndim != 2
        or wet.shape != dry.shape
        or wet.dtype != bool
        or dry.dtype != bool
        or np.any(wet & dry)
    ):
        raise ValueError("Need disjoint, two-dimensional boolean masks")
    edges = []
    for vertical in (True, False):
        a, b = (wet.T, dry.T) if vertical else (wet, dry)
        for sign, border in [(1, a[1:] & b[:-1]), (-1, a[:-1] & b[1:])]:
            starts, ends = np.nonzero(
                np.diff(np.pad(border.astype(int), ((0, 0), (1, 1))), axis=1)
            )
            assert np.array_equal(starts[::2], starts[1::2])
            for row, i0, i1 in zip(starts[::2], ends[::2], ends[1::2]):
                edges.append(Edge(int(i1 - i0), vertical, int(row + 1), int(i0), sign))
    return sorted(edges, reverse=True)


def supports(positive, negative, edge):
    wet, dry = edge.paired(positive.shape, 1)
    assert positive[wet].all() and negative[dry].all()
    sizes = []
    for conn in (None, np.ones((3, 3), bool)):
        ids, n = label(positive, conn)
        labels = np.unique(ids[wet])
        assert labels.size == 1 and 1 <= labels[0] <= n
        sizes.append(int(np.sum(ids == labels[0])))
    return sizes


def check():
    a = np.zeros((10, 16), bool)
    a[3:8, 1:14] = True
    x = runs(a, ~a)
    assert len(x) == 4 and x[0].length == 13
    b = np.pad(a, ((2, 1), (2, 1)))
    y = runs(b, ~b)
    assert sorted(
        [Edge(i.length, i.vertical, i.line + 2, i.start + 2, i.wet_sign) for i in x]
    ) == sorted(y)
    transpose = runs(a.T, ~a.T)
    assert sorted(
        [Edge(i.length, not i.vertical, i.line, i.start, i.wet_sign) for i in x]
    ) == sorted(transpose)
    assert sorted(
        [Edge(i.length, i.vertical, i.line, i.start, -i.wet_sign) for i in x]
    ) == sorted(runs(~a, a))
    for e in x:
        assert supports(a, ~a, e) == [65, 65]
    mask = ~a
    mask[:, 7] = False
    assert runs(a, mask)[0].length == 6
    try:
        runs(a, a)
    except ValueError:
        pass
    else:
        raise AssertionError("Overlapping masks")
    return dict(
        transpose=True, translated=True, polarities=True, missing=True, edges=True
    )
