"""An isolated two-layer circulation step within a prescribed 1-D flow.

The ordinary solution carries the mean. This split step carries the
remaining motion at a face and returns exactly that volume in the other
layer. Each vertical return follows from the horizontal imbalance. The
two layers each hold half the volume of their cell. Axes can be reversed
by swapping the face endpoints and changing the sign of the velocity.
"""

import numpy as np


class Circulation:
    def __init__(self, left, right, weight, dx, dt, law, h=5., chezy=50.):
        assert law in ("opposing", "all", "remix", "density")
        self.l, self.r = left, right
        self.weight = weight
        self.dx = dx
        self.length = (dx[left] + dx[right]) * .5
        self.dt, self.law, self.h, self.cd = dt, law, h, 9.81 / chezy**2
        self.shear = np.zeros_like(weight, dtype=float)
        self.anomaly = np.zeros_like(dx, dtype=float)
        self.stats = dict(closure=0., volume=0., limited=0, sweep=0.,
                          max_turnover=0., max_speed=0., opposed=0, count=0,
                          visits=0, max_gap=0., clipped=0)

    def distribute(self, x, y):
        n = len(self.dx)
        return np.bincount(self.l, x, n) + np.bincount(self.r, y, n)

    def step(self, c, v, velocity):
        l, r, dt, _h = self.l, self.r, self.dt, self.h
        record = self.stats
        area = v / self.dx
        u = .5 * (velocity[l] + velocity[r])
        self.accelerate(c, u)
        # Sign is positive when the lower water moves toward the right.
        speed = self.shear
        record["opposed"] += int((abs(speed) > abs(u)).sum())
        record["count"] += int(speed.size)
        record["max_speed"] = max(record["max_speed"], float(abs(speed).max()))
        if self.law == "opposing":
            speed = np.sign(speed) * np.maximum(abs(speed) - abs(u), 0.)
        vol = .5 * dt * speed * np.minimum(area[l], area[r]) * self.weight
        # Restrict total horizontal turnover at both ends. The vertical
        # return then keeps the total outflow from either layer within budget.
        load = self.distribute(abs(vol), abs(vol)) / (.5 * v)
        if load.max() > .5:
            cap = .5 / np.maximum(.5, load)
            vol *= np.minimum(cap[l], cap[r])
            record["limited"] += 1
        record["max_turnover"] = max(record["max_turnover"],
            float((self.distribute(abs(vol), abs(vol)) / (.5 * v)).max()))
        net = self.distribute(-vol, vol)
        # Recenter the previous vertical contrast on the newly advected
        # mean without changing its salt. Cap it before a cell goes dry.
        prior = self.anomaly
        record["clipped"] += int((abs(prior) > c).sum())
        gap = np.clip(prior, -c, c)
        bed = c + gap
        top = c - gap
        fb = vol * np.where(vol > 0., bed[l], bed[r])
        ft = -vol * np.where(vol > 0., top[r], top[l])
        vertical = net * np.where(net > 0., bed, top)
        b1 = bed + (self.distribute(-fb, fb) - vertical) / (.5*v)
        t1 = top + (self.distribute(-ft, ft) + vertical) / (.5*v)
        assert min(b1.min(), t1.min()) >= -1e-9
        assert max(b1.max(), t1.max()) <= max(bed.max(), top.max()) + 1e-8
        new = .5 * (b1+t1)
        # A statically unstable contrast overturns. Stable contrasts
        # relax at the local shear-mixing rate without changing the mean.
        self.relax(b1, t1, velocity)
        record["closure"] = max(record["closure"],
            float(abs((new-c) @ v) / max(1., c @ v)))
        record["volume"] = max(record["volume"],
            float(abs(net.sum()) / max(1., abs(vol).sum())))
        record["max_gap"] = max(record["max_gap"], float(self.anomaly.max()*2))
        record["sweep"] += float(abs(vol).sum())
        record["visits"] += 1
        return new

    def accelerate(self, c, u):
        l, r, dt, h = self.l, self.r, self.dt, self.h
        # Half the difference between the layer-centre pressure gradients.
        pressure = .25 * 9.81 * h * (.00075 / 1500.) * (c[l]-c[r]) / self.length
        # K = H u*/15. Opposing half-depth momentum anomalies decay at 8 K/H².
        friction = np.sqrt(self.cd) * abs(u + self.shear)
        mixing = 8. * friction / (15 * h)
        drag = self.cd * abs(u + self.shear) / h
        if self.law == "density":
            drag = np.zeros_like(drag)
        self.shear = (self.shear + dt * (pressure - drag * u)) / (1 + dt * (mixing + drag))

    def relax(self, b1, t1, velocity):
        h, dt = self.h, self.dt
        rate = 8. * np.sqrt(self.cd) * abs(velocity) / (15*h)
        self.anomaly = .5 * np.maximum(0., b1 - t1) * np.exp(-dt*rate)
        if self.law == "remix":
            self.anomaly.fill(0.)
