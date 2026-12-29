"""A rotating pressure balance with delayed storage and signed shallow flow."""

import numpy as np
from prism_balance import M2, RHO, Basin, G, Solution, incidence, uniform
from scipy import sparse
from scipy.sparse.linalg import splu


def speedlaw(level, threshold):
    return np.sqrt(G * np.maximum(0.0, level - threshold))


class Wetland(Basin):
    def __init__(self, geometry, active, extra, tau, a, b, width, **options):
        super().__init__(geometry, **options)
        assert len(active) == len(extra) == len(tau) == self.n
        assert np.all(active > 0.0) and np.all(extra >= 0.0) and np.all(tau >= 0.0)
        assert (
            np.all(a != b) and np.all(width >= 0.0) and len(a) == len(b) == len(width)
        )
        assert np.all(a >= 0) and np.all(b >= 0)
        self.active = active
        self.extra = extra
        self.tau = tau
        self.left = a
        self.right = b
        self.coefficient = width
        link = incidence(a, b, self.n)
        self.cross = link @ sparse.diags(width) @ link.T
        self.units = sparse.diags(1.0 / np.sqrt(self.c))

    def capacity(self, w):
        return self.active + self.extra / (1.0 + 1j * w * self.tau)

    def solve(self, w):
        assert w > 0.0
        z = self.load(w)
        qdiag = self.rate + 1j * w + G * z / self.mass
        # Equal and opposite pressure transfers add a positive semidefinite
        # Laplacian. Keep the earlier change of units on both sides.
        store = (
            self.units
            @ (sparse.diags(1j * w * self.capacity(w)) + self.cross)
            @ self.units
        )
        matrix = sparse.bmat(
            [
                [store, self.P],
                [-self.P.T, sparse.diags(qdiag) + self.rotation * self.omega_op],
            ],
            format="csc",
        )
        rhs = np.r_[np.zeros(self.n, complex), self.forcing]
        raw = splu(matrix, permc_spec="COLAMD").solve(rhs)
        eta = raw[: self.n] / np.sqrt(G * self.c)
        q = raw[self.n :] / np.sqrt(self.mass)
        uv = np.column_stack([op @ q for op in self.estimate])
        return Solution(eta, q, uv, self.audit(w, z, eta, q))

    def crossflow(self, stage):
        delta = stage[self.left] - stage[self.right]
        rate = self.coefficient * delta
        terms = np.zeros_like(stage)
        np.add.at(terms, self.left, rate)
        np.add.at(terms, self.right, -rate)
        return terms, delta, rate

    def audit(self, w, z, eta, q):
        # Recompute physical divergences by pair, without multiplying by the
        # matrix used in the solve. Check the delayed volume and its work too.
        lateral, delta, through = self.crossflow(eta)
        passive = eta / (1.0 + 1j * w * self.tau)
        flux = 1j * w * self.extra * passive
        active = 1j * w * self.active * eta
        storage = active + flux
        divergence = self.B @ q
        net = q[self.west].sum() - q[self.east].sum()
        pressure = G * (self.B.T @ eta + self.west)
        inertia = (1j * w + self.rate) * self.mass * q
        rot = (
            self.rotation
            * np.sqrt(self.mass)
            * (self.omega_op @ (np.sqrt(self.mass) * q))
        )
        east = G * z * q
        scale = 0.5 * RHO
        source = scale * G * q[self.west].sum().real
        friction = scale * np.sum(self.rate * self.mass * abs(q) ** 2)
        export = scale * G * np.sum(z.real * abs(q) ** 2)
        rotation = scale * np.vdot(q, rot).real
        spill = scale * G * np.sum(self.coefficient * abs(delta) ** 2)
        delay = scale * G * np.sum(self.extra * self.tau * w**2 * abs(passive) ** 2)
        pay = friction + export + spill + delay

        def rel(v, s):
            return float(np.max(abs(v)) / max(float(np.max(abs(s))), 1.0e-20))

        errors = {
            "mass": rel(
                storage + lateral + divergence,
                abs(active) + abs(flux) + abs(lateral) + abs(divergence),
            ),
            "domain": rel(storage.sum() - net, abs(storage).sum()),
            "cross_antisymmetry": rel(lateral.sum(), abs(through).sum()),
            "lag_relation": rel(passive + 1j * w * self.tau * passive - eta, abs(eta)),
            "momentum": rel(
                pressure - inertia - rot - east,
                abs(pressure) + abs(inertia) + abs(rot) + abs(east),
            ),
            "coriolis": rel(rotation, pay),
            "power": rel(source - pay, pay),
            "lag_power": rel(delay - scale * G * np.vdot(eta, flux).real, pay),
            "cross_power": rel(spill - scale * G * np.vdot(eta, lateral).real, pay),
        }
        assert (
            all(np.isfinite(list(errors.values()))) and max(errors.values()) < 1.0e-7
        ), errors
        assert min(friction, export, spill, delay) >= 0.0 and source > 0.0
        return {
            "errors": errors,
            "power_W": {
                "mouth": source,
                "dissipated": friction,
                "east": export,
                "lag": delay,
                "crossings": spill,
                "rotation": rotation,
            },
            "west_m3_s": abs(q[self.west].sum()),
            "east_m3_s": abs(q[self.east].sum()),
            "storage_m3": abs(storage.sum()) / w,
            "net_transfer_m3_s": abs(lateral.sum()),
            "maximum_shallow_m3_s": float(abs(through).max(initial=0.0)),
            "maximum_passive_m3_s": float(abs(flux).max(initial=0.0)),
            "peak_speed_ms": float(np.max(abs(q) / self.area)),
            "peak_surface_m": float(np.max(abs(eta))),
        }


def exact():
    w = M2
    grid = uniform(1, L=1000.0, W=50.0, H=4.0)
    area = grid["cells"]
    extra = area * 0.75
    tau = np.array([3800.0])
    empty = np.array([], int)
    pond = Wetland(
        grid, area, extra, tau, empty, empty, np.array([]), rotation=0.0, coast="closed"
    )
    result = pond.solve(w)
    target = G / (
        G + pond.mass[0] * (1j * w + pond.rate[0]) * 1j * w * pond.capacity(w)[0]
    )
    assert abs(target - result.level[0]) < 1.0e-10
    stored = target / (1.0 + 1j * w * tau[0])
    transfer = (target - stored) * extra[0] / tau[0]
    assert abs(transfer - 1j * w * extra[0] * stored) < 1.0e-10
    loss = 0.5 * RHO * G * abs(target - stored) ** 2 * extra[0] / tau[0]
    assert abs(result.budget["power_W"]["lag"] / loss - 1.0) < 1.0e-11
    assert speedlaw(-0.1, 0.0) == 0.0 and speedlaw(0.1, 0.1) == 0.0
    grid = uniform(2, L=1400.0, W=100.0, H=4.0)
    cap = grid["cells"]
    active = 0.8 * cap
    widths = np.array([23.0, 0.5 * 60 * speedlaw(-0.2, 0.6)])
    links = np.array([0, 0])
    cells = Wetland(
        grid, active, 0.5 * cap, np.array([300.0, 1500.0]), links, links + 1, widths
    )
    inert = cells.crossflow(np.ones(2))[0]
    assert np.all(inert == 0.0)
    forward = cells.crossflow(np.array([1.0, -1.0]))[0]
    back = cells.crossflow(np.array([-1.0, 1.0]))[0]
    assert np.array_equal(forward, -back) and np.array_equal(forward, [46.0, -46.0])
    pair = cells.solve(w)
    ref = Basin(grid).solve(w)
    trial = Wetland(grid, cap, cap * 0.0, cap * 0.0, empty, empty, np.array([])).solve(
        w
    )
    err = max(max(abs(ref.level - trial.level)), max(abs(ref.flow - trial.flow)))
    assert err < 1.0e-9
    return {
        "complex_error_m": float(abs(target - result.level[0])),
        "direct_work_W": float(loss),
        "direct_exchange": float(abs(transfer)),
        "paired": pair.budget,
        "pool": result.budget,
        "unchanged": float(err),
    }
