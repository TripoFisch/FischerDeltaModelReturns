"""Alternative unresolved longitudinal velocities. Use the same salt budget at each junction."""

import numpy as np
from dispersion import Spread


class Intrusion(Spread):
    def apply(self, block, dt, info):
        a = np.array(block.areas())
        s = np.array(block.salinities())
        l, r = self.l, self.r
        area = np.minimum(a[l], a[r])
        vol = a * self.length
        salt = vol * s
        levels = np.array(block.levels())
        height = levels[:, 0] - levels[:, -1]
        gprime = 0.00076 * 9.81 * np.maximum(0.0, s[:, 2] - s[:, 0])
        c2 = gprime * height / 4
        if self.method == "unequal":
            # The moving interface can sit far above the mid-depth.
            # Split the middle layer between the two effective layers.
            top = levels[:, 0] - 0.5 * (levels[:, 1] + levels[:, 2])
            c2 = gprime * top * (height - top) / np.maximum(height, 0.1)
        speed2 = 0.5 * (c2[l] + c2[r])[:, None]
        q = np.abs(np.array(block.flows())[self.f])
        if self.method in ("variance", "bottom", "slip"):
            u = np.array(block.velocities())[self.f]
            w = area / np.maximum(area.sum(1, keepdims=True), 1e-9)
            shear = u - (w * u).sum(1, keepdims=True)
            if self.method == "slip":
                speed2 = speed2 + shear**2
            else:
                excess = (w * shear**2).sum(1, keepdims=True)
                speed2 = speed2 + excess * (
                    np.array([0.0, 0.0, 1.0]) if self.method == "bottom" else 1.0
                )
        if self.method == "energy":
            # Independent unresolved wave motion in quadrature with
            # advection. Subtract transport already in the native solver.
            speed2 = speed2 + (q / np.maximum(area, 1.0e-10)) ** 2
        coef = 220.0 * np.maximum(area * np.sqrt(np.maximum(0.0, speed2)) - q, 0.0)
        request = dt * coef / self.width
        budget = np.zeros_like(vol)
        np.add.at(budget, l, request)
        np.add.at(budget, r, request)
        # Stay below half the available volume each substep, including
        # confluences and side reaches. Update the two ends simultaneously.
        count = max(1, int(np.ceil(2 * np.max(budget / np.maximum(vol, 1e-10)))))
        assert count < 200
        for _ in range(count):
            dm = request * (s[r] - s[l]) / count
            change = np.zeros_like(s)
            np.add.at(change, l, dm)
            np.add.at(change, r, -dm)
            s += change / np.maximum(vol, 1e-10)
        residual = abs((vol * s).sum() - salt.sum()) / max(salt.sum(), 1.0)
        assert residual < 1.0e-10 and np.min(s) >= 0
        info["mixing_error"] = max(info["mixing_error"], float(residual))
        for i in range(len(s)):
            block.set_cell(i, a[i].tolist(), s[i].tolist())
