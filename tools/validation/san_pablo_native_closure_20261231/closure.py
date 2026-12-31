"""Finite-volume and P1 transport corrections on a fixed, closed wet submesh."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve


def require(ok, message):
    if not ok:
        raise ValueError(message)


def dot(a, b):
    return np.sum(a * b, axis=-1)


def connected(mesh, selected, distance):
    """Connected candidate nearest the surveyed centerline, free of dry edges."""
    cells = np.flatnonzero(selected)
    require(len(cells) > 0, "empty wet patch")
    mapping = np.full(len(mesh.triangles) + 1, -1)
    mapping[cells] = np.arange(len(cells))
    adjacent = mapping[mesh.neighbours[cells]]
    i, edge = np.where(adjacent >= 0)
    graph = coo_matrix((np.ones(len(i)), (i, adjacent[i, edge])), shape=(len(cells),)*2)
    _, labels = connected_components(graph, directed=False)
    return cells[labels == labels[np.argmin(distance[cells])]]


class Patch:
    """Volumes belong to triangles. Only internal faces carry a correction."""
    def __init__(self, mesh, cells):
        self.cells = cells
        self.nodes, inverse = np.unique(mesh.triangles[cells].ravel(), return_inverse=True)
        self.tri = inverse.reshape((-1, 3))
        self.xy = mesh.xy[self.nodes]
        self.bed = mesh.depth_m[self.nodes]
        self.rest = self.bed[self.tri].mean(axis=1)
        xyz = self.xy[self.tri]
        self.center = xyz.mean(axis=1)
        delta = np.roll(xyz, -1, axis=1) - xyz
        self.normal = np.stack((delta[..., 1], -delta[..., 0]), axis=-1)
        self.area = (delta[:, 0, 0]*delta[:, 1, 1] - delta[:, 0, 1]*delta[:, 1, 0]) / 2
        require(np.min(self.area) > 0, "ill-oriented cell")
        local = np.full(len(mesh.triangles)+1, -1)
        local[cells] = np.arange(len(cells))
        adjacent = local[mesh.neighbours[cells]]
        self.i, self.side = np.where(adjacent > np.arange(len(cells))[:, None])
        self.j = adjacent[self.i, self.side]
        self.face = self.normal[self.i, self.side]
        self.a = self.tri[self.i, self.side]
        self.b = self.tri[self.i, (self.side + 1) % 3]
        self.distance = np.linalg.norm(self.center[self.i] - self.center[self.j], axis=1)
        self.faces = np.linalg.norm(self.face, axis=1)
        boundary_cell, boundary_side = np.where(adjacent < 0)
        self.boundary = np.column_stack((self.tri[boundary_cell, boundary_side],
                                        self.tri[boundary_cell, (boundary_side + 1) % 3]))
        self.inside = np.setdiff1d(np.arange(len(self.nodes)), np.unique(self.boundary))
        require(len(self.inside) > 0, "no interior degrees of freedom")
        require(np.isin(self.nodes[self.inside], mesh.interior_nodes(cells)).all(), "node leak")
        # Signed cell-face incidence. The left face normal is outward.
        edge = np.arange(len(self.i))
        sign = np.ones(len(edge))
        self.B = coo_matrix((np.r_[sign, -sign], (np.r_[self.i, self.j], np.tile(edge, 2))),
                            shape=(len(cells), len(edge))).tocsr()
        self.R = self.B[1:]
        # Clockwise rotation of grad(P1). psi[b]-psi[a] is the volume per
        # second crossing oriented edge a->b out of the left triangle.
        coeff = (np.roll(xyz, 1, axis=1) - np.roll(xyz, -1, axis=1)) / (2*self.area[:, None, None])
        rows = np.repeat(np.arange(2*len(cells)), 3)
        cols = np.repeat(self.tri, 2, axis=0).ravel()
        G = coo_matrix((coeff.transpose(0, 2, 1).ravel(), (rows, cols)),
                       shape=(2*len(cells), len(self.nodes))).tocsr()
        self.G = G[:, self.inside]
        self.coeff = coeff
        # Given balanced outward flows on the three sides, recover the
        # constant cell transport vector. The third condition is redundant.
        self.invert = np.linalg.pinv(self.normal)
        reverse = adjacent[self.j]
        side = np.argmax(reverse == self.i[:, None], axis=1)
        require(np.all(reverse[np.arange(len(side)), side] == self.i), "broken shared face")
        self.back = side

    def direct(self, target):
        return dot(.5*(target[self.i] + target[self.j]), self.face)

    def pressure(self, flux, depth):
        """Project over interior faces. A single pressure reference fixes the gauge."""
        conductance = .5*(depth[self.a]+depth[self.b])*self.faces/self.distance
        M = self.R.multiply(conductance[None, :]).tocsr()
        head = spsolve((M @ self.R.T).tocsc(), self.R @ flux)
        return flux - M.T @ head

    def reconstruct(self, flux):
        signed = np.zeros((len(self.cells), 3))
        signed[self.i, self.side] = flux
        signed[self.j, self.back] = -flux
        q = np.einsum("nij,nj->ni", self.invert, signed)
        np.testing.assert_allclose(np.einsum("nij,nj->ni", self.normal, q),
                                   signed, rtol=1.e-8, atol=max(1., np.max(abs(flux)))*1.e-8)
        return q

    def p1(self, target, h):
        """Minimum integrated squared velocity mismatch with zero boundary psi."""
        weight = np.repeat(self.area/h, 2)
        W = self.G.T.multiply(weight[None, :]).tocsr()
        psi = np.zeros(len(self.nodes))
        psi[self.inside] = spsolve((W @ self.G).tocsc(), W @ target.ravel())
        return psi

    def recover(self, psi):
        flux = psi[self.b] - psi[self.a]
        q = (self.G @ psi[self.inside]).reshape(-1, 2)
        require(np.all(psi[self.boundary] == 0), "external transport changed")
        np.testing.assert_allclose(dot(q[self.i], self.face), flux, rtol=1e-9, atol=1e-8)
        return flux, q

    def field_residual(self, delta, depth):
        """Reintegrate the P1 velocity anomaly times the P1 wet depth on each face."""
        u = delta[self.tri]
        v = np.roll(u, -1, axis=1)
        a = depth[self.tri][:, :, None]
        b = np.roll(a, -1, axis=1)
        q = ((2*a + b)*u + (a + 2*b)*v)/6
        faces = dot(q, self.normal)
        return float(abs(faces.sum(axis=1)).max()), float(abs(faces).max())

    def to_nodes(self, q, volume):
        """Volume-weighted sampling at strictly interior nodes for the v1 test."""
        accum = np.zeros((len(self.nodes), 2))
        for k in range(3):
            np.add.at(accum, self.tri[:, k], q*self.area[:, None])
        den = np.bincount(self.tri.ravel(), weights=np.repeat(volume, 3), minlength=len(accum))
        result = accum / den[:, None]
        result[self.boundary] = 0.
        return result

    def salt_test(self, volume, flux, salinity, dt=3600):
        """One frozen-geometry transport step with a strict local donor CFL."""
        source = np.where(flux > 0, self.i, self.j)
        dest = np.where(flux > 0, self.j, self.i)
        rate = abs(flux)
        n = len(volume)
        outgoing = np.bincount(source, weights=rate, minlength=n)
        steps = max(1, int(np.ceil(np.max(dt*outgoing/volume) / .8)))
        require(steps <= 2000, "excessive CFL")
        water = volume * salinity
        before = np.sum(water)
        for _ in range(steps):
            moved = (dt/steps)*rate*(water/volume)[source]
            water += (np.bincount(dest, weights=moved, minlength=n)
                      - np.bincount(source, weights=moved, minlength=n))
        result = water / volume
        bound = max(0., salinity.min() - result.min(), result.max() - salinity.max())
        return float(abs(np.sum(water)-before)/max(1.,abs(before))), float(bound), steps
