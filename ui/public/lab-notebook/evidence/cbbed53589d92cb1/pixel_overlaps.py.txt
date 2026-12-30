"""Conservative map from shared-edge quadrilaterals to square camera pixels.

All coordinates use the same planar length unit. The source is a structured
mesh with a simple exterior. Outer coordinates are pixel edges, not centers.
Every active source cell must be inside the camera extent.
"""

import numpy as np
from scipy.sparse import coo_matrix
from shapely.geometry import LinearRing


def quadrilaterals(x, y, active):
    if (
        active.dtype != bool
        or x.shape != y.shape
        or x.shape != tuple(i + 1 for i in active.shape)
    ):
        raise ValueError("Expected a shared edge grid and an aligned boolean mask")
    if (
        x.ndim != 2
        or not active.any()
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Empty or invalid mesh")

    def ring(v):
        return np.concatenate((v[0, :], v[1:, -1], v[-1, -2::-1], v[-2:0:-1, 0]))

    # The exterior is simple and every quadrilateral below has the same
    # strict orientation. Thus adjoining cells cannot fold back on the mesh.
    edge = LinearRing(np.column_stack((ring(x), ring(y))))
    if not edge.is_valid or not edge.is_simple:
        raise ValueError("Self-intersecting exterior")
    px = [(v[:-1, :-1], v[:-1, 1:], v[1:, 1:], v[1:, :-1]) for v in (x, y)]
    sign = None
    for j in range(4):
        a, b, c = j, (j + 1) % 4, (j + 2) % 4
        x0, x1, x2 = px[0][a], px[0][b], px[0][c]
        y0, y1, y2 = px[1][a], px[1][b], px[1][c]
        turn = (x1 - x0) * (y2 - y1) - (x2 - x1) * (y1 - y0)
        if sign is None:
            sign = np.sign(turn[0, 0])
        if np.any(sign * turn <= 1.0e-14):
            raise ValueError("Degenerate, overlapping or folded mesh")
    return tuple(np.stack([v[active] for v in corners], axis=1) for corners in px)


def unit_overlap(x, y):
    """Exact polygon/pixel intersection area by a clipped line integral.

    Integrate clamp(x,0,1) dy on the part of each oriented segment with y
    between 0 and 1. Its x derivative is the indicator of the unit square.
    The integral on an edge is a trapezoid plus any saturated rectangle.
    """
    total = np.zeros(len(x))
    for a in range(4):
        b = (a + 1) % 4
        dx = x[:, b] - x[:, a]
        dy = y[:, b] - y[:, a]
        low = np.maximum(0.0, np.minimum(y[:, a], y[:, b]))
        high = np.minimum(1.0, np.maximum(y[:, a], y[:, b]))
        weight = np.sign(dy) * np.maximum(0.0, high - low)

        def abscissa(v):
            t = np.divide(v - y[:, a], dy, out=np.zeros_like(dy), where=weight != 0.0)
            return x[:, a] + dx * t

        first = abscissa(low)
        last = abscissa(high)
        u = np.minimum(first, last)
        v = np.maximum(first, last)
        left = np.clip(u, 0.0, 1.0)
        right = np.clip(v, 0.0, 1.0)
        flat = np.maximum(0.0, v - np.maximum(1.0, u))
        integral = flat + (right - left) * (0.5 * (right + left))
        mean = np.divide(
            integral, v - u, out=(left + right) * 0.5, where=(v - u) > 1.0e-12
        )
        total += weight * mean
    return np.abs(total)


def grid_weights(east, north, mask, west, top, size, shape):
    """Return sparse pixel fractions and the independent source polygon areas."""
    if (
        not np.isfinite([west, top, size]).all()
        or size <= 0
        or len(shape) != 2
        or not all(isinstance(v, int) and v > 0 for v in shape)
    ):
        raise ValueError("Invalid camera grid")
    height, width = shape
    x, y = quadrilaterals((east - west) / size, (top - north) / size, mask)
    xa = x - x[:, :1]
    ya = y - y[:, :1]
    full = np.abs((xa[:, :-1] * ya[:, 1:] - xa[:, 1:] * ya[:, :-1]).sum(axis=1)) * 0.5
    if x.min() < 0 or y.min() < 0 or x.max() > width or y.max() > height:
        raise ValueError("An active cell would be truncated")
    rows = []
    cols = []
    weights = []
    lo_x = x.min(axis=1).astype(int)
    lo_y = y.min(axis=1).astype(int)
    hi_x = np.ceil(x.max(axis=1)).astype(int)
    hi_y = np.ceil(y.max(axis=1)).astype(int)
    if int(np.max(hi_x - lo_x)) * int(np.max(hi_y - lo_y)) > 1024:
        raise ValueError("Subdivide unusually large source cells")
    for j in range(int(np.max(hi_y - lo_y))):
        for i in range(int(np.max(hi_x - lo_x))):
            ix = lo_x + i
            iy = lo_y + j
            src = np.flatnonzero((ix < hi_x) & (iy < hi_y))
            pixel = unit_overlap(x[src] - ix[src, None], y[src] - iy[src, None])
            use = pixel > 1.0e-14
            index = src[use]
            rows.append(iy[index] * width + ix[index])
            cols.append(index)
            weights.append(pixel[use])
    m = coo_matrix(
        (np.concatenate(weights), (np.concatenate(rows), np.concatenate(cols))),
        shape=(height * width, len(x)),
    ).tocsr()
    a = np.asarray(m.sum(axis=0)).ravel()
    b = np.asarray(m.sum(axis=1)).ravel()
    if np.max(np.abs(a - full)) > 1.0e-10 or np.max(b) > 1.0 + 1.0e-10:
        raise ArithmeticError("Nonconservative projection or double assignment")
    return m, full * size**2


def synthetic():
    from shapely.geometry import Polygon, box

    # Analytic squares, a half-pixel translation and a diamond spanning
    # four recipients, each receiving exactly one eighth of a pixel.
    def run(a, b, w=0.0, t=0.0, size=1.0, shape=(4, 4)):
        return grid_weights(
            a, b, np.ones((a.shape[0] - 1, a.shape[1] - 1), bool), w, t, size, shape
        )

    y, x = np.indices((2, 2), dtype=float)
    a, z = run(x, -y)
    assert a[0, 0] == 1.0 and z[0] == 1.0 and a.nnz == 1
    b, z = run(x + 0.5, -y - 0.5)
    assert np.allclose(b.data, 0.25) and b.nnz == 4
    c, z = run(1.0 + (x - y) * 0.5, -0.5 - (y + x) * 0.5)
    assert c.nnz == 4 and np.allclose(c.data, 0.125)
    yy, xx = np.indices((5, 5), dtype=float)
    xx = xx / 4 + 0.5
    yy = -yy / 4 - 0.5
    d, _ = run(xx + 70000.0, yy + 90000.0, 70000.0, 90000.0)
    assert np.allclose(d @ np.ones(16), b.toarray().ravel())
    e, z = run(x + 0.5, -y - 0.5, size=0.5, shape=(8, 8))
    assert np.allclose(
        (e @ np.ones(1)).reshape(4, 2, 4, 2).mean(axis=(1, 3)).ravel(),
        b.toarray().ravel(),
    )
    # Independent polygon clipping oracle for translated, rotated and sheared cells.
    rand = np.random.default_rng(114)
    largest = 0.0
    for _ in range(80):
        t = rand.uniform(-np.pi, np.pi)
        r = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
        q = r @ np.array(
            [
                [rand.uniform(0.05, 1.5), rand.uniform(-0.35, 0.35)],
                [0.0, rand.uniform(0.05, 1.5)],
            ]
        )
        corners = np.stack((x - 0.5, y - 0.5)).reshape(2, -1)
        east, south = (q @ corners + rand.uniform(1.5, 2.5, (2, 1))).reshape(2, 2, 2)
        matrix, area = run(east, -south)
        polygon = Polygon(np.column_stack((east.ravel(), south.ravel()))[[0, 1, 3, 2]])
        known = np.array(
            [
                polygon.intersection(box(j, i, j + 1, i + 1)).area
                for i in range(4)
                for j in range(4)
            ]
        )
        largest = max(largest, float(np.max(np.abs(matrix.toarray().ravel() - known))))
        assert np.isclose(area[0], polygon.area)
    assert largest < 1.0e-11
    for grid in [[0.0, 1.0, 0.0], [0.0, 1.0, 0.8], [0.0, 0.0, 1.0], [-0.5, 0.5, 1.0]]:
        aspect = np.tile(np.array(grid), (2, 1))
        try:
            run(aspect, -np.indices(aspect.shape, dtype=float)[0])
        except ValueError:
            pass
        else:
            raise AssertionError("Overlapping or clipped input accepted")
    try:
        grid_weights(x, -y, np.zeros((1, 1), bool), 0.0, 0.0, 1.0, (2, 2))
    except ValueError:
        pass
    else:
        raise AssertionError("Empty mesh")
    return dict(
        square=True,
        diamond=True,
        offset=True,
        clipping_cases=80,
        max_clipping_difference=largest,
        resolution=True,
        overlap_rejected=True,
        empty_rejected=True,
    )


if __name__ == "__main__":
    print(synthetic())
