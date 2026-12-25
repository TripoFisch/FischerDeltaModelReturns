"""Conservative longitudinal exchange on internal faces only. No external salt source."""

import numpy as np


class Spread:
    def __init__(self, cells, faces, method):
        self.length = np.array([c[-1] for c in cells])[:, None]
        edges = [
            (k, a, b, dx) for k, (a, b, dx, *_) in enumerate(faces) if a >= 0 and b >= 0
        ]
        f, l, r, dx = np.asarray(edges).T
        self.l, self.r, self.f = l.astype(int), r.astype(int), f.astype(int)
        self.width = dx[:, None]
        self.method = method
        # 37 ten-minute records cover half the principal lunar tide.
        from collections import deque

        self.history = deque(maxlen=37)
        self.energy = None

    def apply(self, block, dt, info):
        a = np.array(block.areas())
        s = np.array(block.salinities())
        l, r = self.l, self.r
        area = np.minimum(a[l], a[r])
        vol = a * self.length
        salt = vol * s
        # A 220 m mixing length yields 220 m²/s only at 1 m/s.
        # For the floor test retain native transport and add only the deficit.
        coef = 220.0 * area
        if self.method == "wake":
            coef = 220.0 * np.maximum(
                0.0, area - np.abs(np.asarray(block.flows())[self.f])
            )
        if self.method in ("rms", "tide"):
            q = np.abs(np.asarray(block.flows())[self.f])
            u = np.asarray(block.velocities())[self.f]
            section = 0.5 * (a[l] + a[r])
            if self.method == "rms":
                speed2 = (section * u * u).sum(1, keepdims=True) / np.maximum(
                    1.0e-10, section.sum(1, keepdims=True)
                )
            else:
                if self.energy is None:
                    self.energy = np.zeros_like(u)
                if len(self.history) == self.history.maxlen:
                    self.energy -= self.history[0]
                self.history.append(u * u)
                self.energy += self.history[-1]
                speed2 = np.maximum(self.energy, 0.0) / len(self.history)
            coef = 220.0 * np.maximum(0.0, area * np.sqrt(speed2) - q)
        if self.method in ("buoy", "wave"):
            # The unresolved lateral intrusion should not spread uniform
            # fresh water like a dense wedge. Use the local reduced gravity,
            # computed from the two simulated columns, never the sensor.
            levels = np.array(block.levels())
            height = levels[:, 0] - levels[:, -1]
            gdh = 0.00076 * 9.81 * np.maximum(0.0, s[:, 2] - s[:, 0]) * height
            contrast = 0.5 * (gdh[l] + gdh[r])[:, None]
            q = np.abs(np.asarray(block.flows())[self.f])
            if self.method == "buoy":
                u = np.array(block.velocities())[self.f]
                width = 0.5 * (a[l] + a[r])
                speed2 = (width * u * u).sum(1, keepdims=True) / np.maximum(
                    width.sum(1, keepdims=True), 1.0e-10
                )
                coef = (
                    220.0
                    * np.maximum(area - q, 0.0)
                    * contrast
                    / (contrast + speed2 + 0.01)
                )
            else:
                coef = 220.0 * np.maximum(area * np.sqrt(contrast) * 0.5 - q, 0.0)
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
