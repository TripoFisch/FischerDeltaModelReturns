"""Two alternatives to instantaneous shallow storage on a fixed deep grid."""

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from original import accelerated, physical


class Sharing:
    """Passive head smoothing and its exact adjoint for storage allocation."""

    def __init__(self, scale, pairs, k):
        self.indices, labels = np.unique(pairs, return_inverse=True)
        a, b = labels.reshape(pairs.shape).T
        n = len(self.indices)
        self.c = scale[self.indices]
        assert np.min(k) > 0 and np.min(self.c) > 0
        lap = sparse.coo_matrix(
            (np.r_[k, k, -k, -k], (np.r_[a, b, b, a], np.r_[a, b, a, b])), shape=(n, n)
        )
        operator = lap.tocsc() + sparse.diags(self.c, format="csc")
        self.solve = splu(
            operator, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0
        ).solve
        t = np.linspace(0.1, 1.2, len(scale))
        np.testing.assert_allclose(self.apply(0 * t + 1.0), 1.0, rtol=0.0, atol=1.0e-11)
        h = self.apply(t)
        assert min(h) >= min(t) - 1.0e-12 and max(h) <= max(t) + 1.0e-12
        signal = np.cos(t * 10) ** 2
        d1 = h @ signal
        d2 = t @ self.transpose(signal)
        self.dual_error = abs(d1 - d2) / max(abs(d1), 1.0e-12)
        assert self.dual_error < 1.0e-10

    def apply(self, z):
        out = z.copy()
        ix = self.indices
        out[ix] = self.solve(self.c * z[ix])
        return out

    def transpose(self, v):
        out = v.copy()
        ix = self.indices
        out[ix] = self.c * self.solve(v[ix], trans="T")
        return out


class Flat:
    """Every 20 m parcel remains in exactly one storage curve."""

    def __init__(self, dx, bank):
        self.original = physical(dx)
        self.grid = self.original.grid
        self.curve = self.original.curve
        self.cut = self.original.cut
        self.drag = self.original.drag
        self.nominal = self.original.nominal
        self.core = bank["core"]
        self.reference = bank["space"]
        self.outside = np.maximum(0.0, self.original.maximum - self.core)
        self.past = None
        self.stats = {
            "minimum_passive_volume_m3": 1.0e20,
            "minimum_increment_product_m6": 1.0e20,
            "max_mass_error_m3": 0.0,
            "largest_passive_change_m3": 0.0,
            "steps": 0,
        }
        assert np.min(self.original.minimum - self.core) > -1.0e-4
        assert np.min(self.original.nominal - self.reference) > -1.0e-5

    def mobile(self, z):
        return self.reference + self.core * z

    def equilibrium(self, z):
        return self.original.volume(z) - self.mobile(z)

    def change(self, z, water):
        assert np.min(self.mobile(z)) > 0 and np.min(water) > 0
        self.stats["steps"] += 1


class Delayed(Flat):
    def __init__(self, dx, bank, dt):
        super().__init__(dx, bank)
        self.tau = bank["tau"]
        self.weight = dt / (dt + self.tau)
        assert np.all(self.weight > 0) and np.all(self.weight <= 1.0)
        self.maximum = self.core + self.weight * self.outside

    def volume(self, z):
        mobile = self.mobile(z)
        target = self.original.volume(z) - mobile
        if self.past is None:
            return mobile + target
        return mobile + self.past + self.weight * (target - self.past)

    def change(self, z, water):
        super().change(z, water)
        v = water - self.mobile(z)
        diff = self.equilibrium(z) - self.past
        # Re-evaluate using the backward-Euler exchange, independently
        # of the Newton iterations used inside the parent step.
        error = np.max(abs((v - self.past) - self.weight * diff))
        assert error < 1.0e-5 and v.min() > -1.0e-5
        check = (v - self.past) * diff
        assert min(check) > -1.0e-5
        r = self.stats
        r["minimum_passive_volume_m3"] = min(r["minimum_passive_volume_m3"], v.min())
        r["minimum_increment_product_m6"] = min(
            r["minimum_increment_product_m6"], min(check)
        )
        r["max_mass_error_m3"] = max(r["max_mass_error_m3"], error)
        r["largest_passive_change_m3"] = max(
            r["largest_passive_change_m3"], max(abs(v - self.past))
        )
        self.past = v


class Distributed(Flat):
    def __init__(self, dx, bank):
        super().__init__(dx, bank)
        self.operator = Sharing(bank["C"], bank["edges"], bank["K"])
        self.maximum = self.core + self.operator.transpose(self.outside)
        del self.stats["minimum_increment_product_m6"]
        del self.stats["largest_passive_change_m3"]
        self.stats["max_stage_bound_violation_m"] = 0.0

    def volume(self, z):
        head = self.operator.apply(z)
        passive = self.equilibrium(head)
        return self.mobile(z) + self.operator.transpose(passive)

    def change(self, z, water):
        super().change(z, water)
        head = self.operator.apply(z)
        over = max(0.0, max(head) - max(z), min(z) - min(head))
        v = self.equilibrium(head)
        error = abs(water.sum() - self.mobile(z).sum() - v.sum())
        assert over < 1.0e-8 and min(v) > -1.0e-5 and error < 0.01
        r = self.stats
        r["max_mass_error_m3"] = max(r["max_mass_error_m3"], error)
        r["minimum_passive_volume_m3"] = min(r["minimum_passive_volume_m3"], v.min())
        r["max_stage_bound_violation_m"] = max(r["max_stage_bound_violation_m"], over)


class History(accelerated.Iteration):
    def advance(self, z, flux, inflow, increment, volume, sea, law, open_gate):
        f = self.fields
        if isinstance(f, Delayed) and f.past is None:
            f.past = volume - f.mobile(z)
            assert min(f.past) > -1.0e-5
        proposal = super().advance(
            z, flux, inflow, increment, volume, sea, law, open_gate
        )
        f.change(proposal[0], proposal[4])
        return proposal
