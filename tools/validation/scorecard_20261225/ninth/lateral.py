"""Conservative extra exchange across internal river faces."""

import numpy as np


def exchange(vol, s, l, r, request):
    budget = np.zeros_like(vol)
    np.add.at(budget, l, request)
    np.add.at(budget, r, request)
    count = max(1, int(np.ceil(2 * np.max(budget / np.maximum(vol, 1e-10)))))
    assert count < 200
    for _ in range(count):
        dm = request * (s[r] - s[l]) / count
        change = np.zeros_like(s)
        np.add.at(change, l, dm)
        np.add.at(change, r, -dm)
        s += change / np.maximum(vol, 1e-10)
    return s


def residual(a, z, s, l, r, q, flags):
    area = np.minimum(a[l], a[r])
    depth = z[:, 0] - z[:, -1]
    top = z[:, 0] - (z[:, 1] + z[:, 2]) * 0.5
    c2 = (
        0.00076
        * 9.81
        * np.maximum(0.0, s[:, 2] - s[:, 0])
        * top
        * (depth - top)
        / np.maximum(depth, 0.1)
    )
    wave = area * np.sqrt(np.maximum(0.0, 0.5 * (c2[l] + c2[r])))[:, None]
    width = a.sum(1) / np.maximum(depth, 0.1)
    length = np.minimum(width[l], width[r])[:, None]
    if "breadth" in flags:
        return np.maximum(np.maximum(q, wave) * length - 220.0 * q, 0.0)
    if "density" in flags:
        return np.maximum(length * wave - 220.0 * q, 0.0)
    if "cross" in flags:
        return 220.0 * np.maximum(wave - q, 0.0) + wave * length * 0.5
    if "quadrature" in flags:
        return np.hypot(q * 220.0, wave * length) - 220.0 * q
    # Additional pulse dispersion vanishes with stratification.
    fraction = wave**2 / np.maximum(1.0e-12, wave**2 + q**2)
    return 220.0 * np.maximum(wave - q, 0.0) + np.maximum(q, wave) * length * fraction


def make_apply(flags):
    def apply(self, block, dt, info):
        a = np.array(block.areas())
        s = np.array(block.salinities())
        z = np.array(block.levels())
        vol = a * self.length
        total = (vol * s).sum()
        q = np.abs(np.array(block.flows())[self.f])
        coef = residual(a, z, s, self.l, self.r, q, flags)
        if "breadth" in flags:
            # A face carrying significant momentum after a layer nearly
            # vanishes must still respect its two donors' available volume.
            coef = np.minimum(
                coef, self.width * np.minimum(vol[self.l], vol[self.r]) / dt
            )
        s = exchange(vol, s, self.l, self.r, dt * coef / self.width)
        err = abs((vol * s).sum() - total) / max(total, 1.0)
        assert err < 1e-10 and s.min() >= 0
        info["mixing_error"] = max(info["mixing_error"], float(err))
        for i in range(len(s)):
            block.set_cell(i, a[i].tolist(), s[i].tolist())

    return apply
