"""Fixed-positive-coefficient manufactured operator, never a native solver mode."""
from dataclasses import dataclass

import numpy as np
from scipy.linalg import cho_factor, cho_solve


@dataclass
class Graph:
    storage: np.ndarray
    area: np.ndarray
    distance: np.ndarray
    edges: np.ndarray
    depth: np.ndarray
    external_nodes: int = 0
    gravity: float = 9.81

    def __post_init__(self):
        self.storage, self.area, self.distance, self.depth = [
            np.array(x, dtype=float, copy=True) for x in (self.storage, self.area, self.distance, self.depth)
        ]
        raw_edges = np.asarray(self.edges)
        n, f = len(self.storage), len(self.area)
        if not isinstance(self.external_nodes, int) or self.external_nodes < 0:
            raise ValueError("external_nodes must be a nonnegative integer")
        if not np.isfinite(self.gravity) or self.gravity <= 0:
            raise ValueError("gravity must be finite and positive")
        for x, shape in ((self.storage, (n,)), (self.area, (f,)), (self.distance, (f,)), (self.depth, (n,))):
            if x.shape != shape or not np.all(np.isfinite(x)) or not np.all(x > 0):
                raise ValueError("fixed coefficients must be finite positive vectors")
        if n == 0 or f == 0 or raw_edges.shape != (f, 2) or not np.issubdtype(raw_edges.dtype, np.integer):
            raise ValueError("edges must be integer source/destination pairs")
        self.edges = np.array(raw_edges, dtype=int, copy=True)
        if np.any(self.edges < 0) or np.any(self.edges >= n + self.external_nodes) or np.any(self.edges[:, 0] == self.edges[:, 1]):
            raise ValueError("invalid edge endpoint")
        self.incidence = np.zeros((f, n + self.external_nodes))
        self.incidence[np.arange(f), self.edges[:, 0]] = -1
        self.incidence[np.arange(f), self.edges[:, 1]] = 1
        if np.any(np.all(self.incidence[:, :n] == 0, axis=1)):
            raise ValueError("each face must have an internal owner")
        self.internal = self.incidence[:, :n]
        self.external = self.incidence[:, n:]
        self.stiffness = self.internal.T @ ((self.area / self.distance)[:, None] * self.internal)
        self._factors = {}

    def inputs(self, eta, velocity, h, boundary, source):
        eta, velocity, boundary, source = [np.asarray(x, dtype=float) for x in (eta, velocity, boundary, source)]
        if not np.isfinite(h) or h <= 0:
            raise ValueError("step must be finite and positive")
        for x, shape in ((eta, self.storage.shape), (velocity, self.area.shape),
                         (boundary, (self.external_nodes,)), (source, self.storage.shape)):
            if x.shape != shape or not np.all(np.isfinite(x)):
                raise ValueError("invalid state or forcing")
        if np.any(self.depth + eta <= 0):
            raise ValueError("unsupported dry initial state")
        return eta, velocity, boundary, source

    def midpoint(self, eta, velocity, h, boundary=None, source=None):
        boundary = np.zeros(self.external_nodes) if boundary is None else boundary
        source = np.zeros_like(self.storage) if source is None else source
        eta, velocity, boundary, source = self.inputs(eta, velocity, h, boundary, source)
        boundary_gradient = self.external @ boundary
        rhs = self.storage * eta + h / 2 * (self.internal.T @ (self.area * velocity) + source)
        rhs -= h*h*self.gravity/4 * (self.internal.T @ (self.area/self.distance * boundary_gradient))
        matrix = np.diag(self.storage) + h*h*self.gravity/4 * self.stiffness
        # Retained clocks contain many slightly different h. Bound this cache.
        if h not in self._factors:
            if len(self._factors) >= 64:
                self._factors.clear()
            self._factors[h] = cho_factor(matrix, lower=True, check_finite=True)
        middle = cho_solve(self._factors[h], rhs, check_finite=True)
        new_velocity = velocity - h*self.gravity/self.distance * (self.internal @ middle + boundary_gradient)
        new_eta = 2*middle - eta
        if not np.all(np.isfinite(new_eta)) or not np.all(np.isfinite(new_velocity)) or np.any(self.depth + new_eta <= 0):
            raise ValueError("unsupported candidate state; no accepted update")
        amount = h*self.area*(velocity + new_velocity)/2
        residual = np.linalg.norm(matrix @ middle - rhs, np.inf)
        scale = np.linalg.norm(matrix, np.inf)*np.linalg.norm(middle, np.inf) + np.linalg.norm(rhs, np.inf)
        return new_eta, new_velocity, amount, float(residual/max(scale, np.finfo(float).tiny))

    def kick_drift_mathematical(self, eta, velocity, h):
        """Unconstrained linear baseline; negative physical depth is recorded, not hidden."""
        new_velocity = velocity - h*self.gravity/self.distance * (self.internal @ eta)
        amount = h*self.area*new_velocity
        new_eta = eta + (self.internal.T @ amount)/self.storage
        return new_eta, new_velocity, amount, 0.
