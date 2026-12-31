"""Reconstruct common-normal transports on six triangles per fine element.

A vertex control volume contains one quadrilateral per incident element.
On each quadrilateral use the two original medians and recover the primal
half-edge pair by a star solve. Split the quadrilateral along the remaining
diagonal and use the three outward fluxes as the degrees of freedom of RT0.
"""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from scipy import sparse
from support_grid import cross


def normal(tangent):
    return np.column_stack((tangent[:, 1], -tangent[:, 0]))


def topology(fine):
    p = fine.tri.copy()
    xy = fine.xy[p]
    signed = cross(xy[:, 1] - xy[:, 0], xy[:, 2] - xy[:, 0])
    ensure(np.all(abs(signed) > 0), "degenerate element")
    reverse = signed < 0
    p[reverse] = p[reverse][:, [0, 2, 1]]
    cell = np.repeat(np.arange(len(p)), 3)
    face = np.arange(len(cell)).reshape(-1, 3)
    j = np.roll(face, -1, axis=1).ravel()
    k = np.roll(face, 1, axis=1).ravel()
    node = p.ravel()
    n = len(fine.xy)
    degree = np.bincount(node, minlength=n)
    ensure(np.min(degree) > 0 and np.max(degree) <= 32, "unsupported vertex star")
    # Find the neighbor across each primal edge using undirected indices.
    key = np.minimum(node, node[j]).astype(np.int64) * n + np.maximum(node, node[j])
    _, first, owner, count = np.unique(
        key, return_counts=True, return_index=True, return_inverse=True
    )
    ensure(np.max(count) <= 2, "multiple ownership")
    shared = count[owner] == 2
    dual = np.full(len(cell), -1, int)
    later = np.flatnonzero(first[owner] != np.arange(len(cell)))
    earlier = first[owner[later]]
    dual[later] = earlier
    dual[earlier] = later
    ensure(np.all(node[shared] == node[j[dual[shared]]]), "orientation mismatch")
    # The sector across the outgoing edge must use the same vertex.
    next_star = np.where(shared, j[dual], -1)
    prev_star = dual[k]
    ensure(np.all(prev_star[next_star[shared]] == np.flatnonzero(shared)), "star mismatch")
    start = prev_star < 0
    cyclic = np.bincount(node[start], minlength=n) == 0
    _, choice = np.unique(node, return_index=True)
    choice[node[start]] = np.flatnonzero(start)
    # One ordered path per boundary vertex, one cycle per interior vertex.
    table = np.full((degree.max(), n), len(cell), int)
    now = choice.copy()
    for level in range(len(table)):
        keep = level < degree
        ensure(
            np.all(now[keep] >= 0) and np.all(node[now[keep]] == np.flatnonzero(keep)),
            "disconnected star",
        )
        table[level, keep] = now[keep]
        now[keep] = next_star[now[keep]]
    ensure(np.all(now == np.where(cyclic, choice, -1)), "unclosed vertex")
    active = table < len(cell)
    ensure(np.all(np.bincount(table[active], minlength=len(cell)) == 1), "branching star")
    sector = np.repeat(abs(signed) / 6, 3)
    dual_area = np.bincount(node, sector, minlength=n)
    points = fine.xy[node]
    centre = fine.xy[p].mean(axis=1)[cell]
    mid = (points + points[j]) / 2
    return SimpleNamespace(
        p=p,
        reverse=reverse,
        node=node,
        cell=cell,
        sector=sector,
        dual_area=dual_area,
        mid=mid,
        centre=centre,
        points=points,
        next=j,
        prev=k,
        outward=normal(mid - points),
        median=normal(centre - mid),
        next_star=next_star,
        prev_star=prev_star,
        shared=shared,
        degree=degree,
        cyclic=cyclic,
        table=table,
        active=active,
    )


def recover(t, height, u, mode, closed=None):
    """Conserve each vertex budget without referring to the next water level."""
    point = height[t.node]
    mid = 0.5 * (point + point[t.next])
    mean = height[t.p].mean(1)[t.cell]
    velocity = u[t.cell]

    def dot(a):
        return np.einsum("ki,ki->k", velocity, a)

    r0 = 0.5 * (point + mid) * dot(t.outward)
    l0 = 0.5 * (point + mid[t.prev]) * dot(t.outward[t.prev])
    if closed is not None:
        ensure(np.all(~t.shared[closed]), "internal bank")
        r0[closed] = 0
        l0[closed[t.prev]] = 0
    if mode == "linear":
        depth = 0.5 * (mid + mean)
    elif mode == "element":
        depth = mean
    else:
        raise ValueError("unknown median depth")
    median = depth * dot(t.median)
    # External half edges retain the element trace, irrespective of mode.
    fixed = median - median[t.prev] + np.where(t.shared, 0, r0) + np.where(t.prev_star >= 0, 0, l0)
    density = np.bincount(t.node, fixed, minlength=len(t.dual_area)) / t.dual_area
    target = t.sector * density[t.node]
    rhs = target - fixed
    partial = np.append(rhs, 0.0)[t.table].cumsum(axis=0)
    r = np.empty_like(target)
    r[t.table[t.active]] = partial[t.active]
    # A single undetermined circulation per closed star. Minimize the
    # squared deviation from the raw opposing traces, with equal weights.
    goal = 0.5 * (r0 - l0[t.next_star])
    shift = np.bincount(t.node, goal - r, minlength=len(t.degree)) / t.degree
    r += np.where(t.cyclic, shift, 0)[t.node]
    r[~t.shared] = r0[~t.shared]
    left = np.where(t.prev_star >= 0, -r[t.prev_star], l0)
    # J is outward on the triangle V, outgoing midpoint, centroid.
    j = 0.5 * target - r - median
    err = max(
        float(abs(r + median + j - 0.5 * target).max()),
        float(abs(left - median[t.prev] - j - 0.5 * target).max()),
    )
    ensure(err < 1e-7, "unbalanced subtriangle")
    ensure(
        np.max(abs(r[t.shared] + left[t.next_star[t.shared]]), initial=0) < 1e-8,
        "edge discontinuity",
    )
    return SimpleNamespace(
        density=density,
        target=target,
        r=r,
        left=left,
        j=j,
        median=median,
        balance=err,
        jump=float(np.max(abs(r - r0))),
    )


def split(s, t):
    """A median subtriangle is one ordering of three barycentric weights."""
    a = s.a.copy()
    b = s.b.copy()
    flip = t.reverse[s.cell]
    a[flip] = a[flip][:, [0, 2, 1]]
    b[flip] = b[flip][:, [0, 2, 1]]
    da = a - np.roll(a, -1, axis=1)
    db = b - np.roll(b, -1, axis=1)
    roots = np.divide(da, da - db, out=np.zeros_like(a), where=da != db).clip(0, 1)
    cuts = np.sort(np.column_stack((np.zeros(len(a)), roots, np.ones(len(a)))), axis=1)
    spans = np.diff(cuts, axis=1)
    i, k = np.nonzero(spans > 1e-12)
    length = spans[i, k] * s.L[i]
    ensure(
        np.max(abs(np.bincount(i, length, minlength=len(a)) - s.L)) < 1e-7, "incomplete subsegment"
    )
    mid = (cuts[i, k] + cuts[i, k + 1]) / 2
    bary = a[i] * (1 - mid[:, None]) + b[i] * mid[:, None]
    order = np.argsort(-bary, axis=1)
    sector = 3 * s.cell[i] + order[:, 0]
    positive = t.next[sector] == 3 * s.cell[i] + order[:, 1]
    ids = 3 * s.cell[i, None] + np.arange(3)
    point = np.einsum("ki,kij->kj", bary, t.points[ids])
    return SimpleNamespace(
        edge=s.edge[i], point=point, sector=sector, positive=positive, length=length
    )


def integrator(s, t, o):
    pieces = split(s, t)
    sector = pieces.sector
    edge = pieces.edge
    plus = pieces.positive
    point = t.points[sector]
    right = t.mid[np.where(plus, sector, t.prev[sector])]
    # RT0 basis for the flux across the face opposite P is (x - P)/(2 A).
    # Twice the subtriangle area equals one sector area. The signed normal
    # integral along each segment is its midpoint value times its length.
    normal = o.n[edge] * (pieces.length / t.sector[sector])[:, None]

    def dot(x):
        return np.einsum("ki,ki->k", x, normal)

    def op(weight):
        return sparse.csr_matrix((weight, (edge, sector)), shape=(len(o.L), len(t.sector)))

    primal = dot(point - t.centre[sector])
    diagonal = dot(point - right)
    return SimpleNamespace(
        r=op(np.where(plus, primal, 0.0)),
        left=op(np.where(plus, 0.0, primal)),
        j=op(np.where(plus, diagonal, -diagonal)),
        target=op(0.5 * dot(pieces.point - point)),
        count=len(plus),
    )


def flux(operator, q):
    return operator.r @ q.r + operator.left @ q.left + operator.j @ q.j + operator.target @ q.target
