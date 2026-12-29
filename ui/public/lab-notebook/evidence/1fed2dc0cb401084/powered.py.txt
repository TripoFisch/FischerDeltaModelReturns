"""Advance pressure and stress, accounting for the potential energy of mixing."""

import numpy as np
from circulation import Circulation


class Powered(Circulation):
    def __init__(self, left, right, weight, dx, dt, law, h=5., chezy=50.):
        super().__init__(left, right, weight, dx, dt,
                         "opposing" if law == "reverse" else "all", h, chezy)
        self.treatment = law
        self.energy = np.zeros_like(dx)
        self.stats["mix_min"] = 1.e20
        self.stats["work"] = 0.

    def accelerate(self, c, u):
        # Mixing speed belongs to a cell. Average its rate to the face,
        # where the shear speed and pressure gradient are defined.
        l, r, dt, h = self.l, self.r, self.dt, self.h
        pressure = .25 * 9.81 * h * (.00075 / 1500.) * (c[l]-c[r]) / self.length
        k = 8 * (.5*(self.mix[l]+self.mix[r])) / (15*h)
        a = 1./dt + k
        b = 0. if self.treatment == "buoyancy" else self.cd/h
        d = pressure + self.shear/dt + a*u
        self.shear = 2*d/(a+np.sqrt(a*a+4*b*abs(d))) - u

    def step(self, c, v, velocity):
        eq = np.sqrt(self.cd)*abs(velocity)
        if self.stats["visits"] == 0:
            self.energy = eq**2
        dt, h = self.dt, self.h
        self.energy = (self.energy+dt*eq**3/h)/(1.+dt*np.sqrt(self.energy)/h)
        self.mix = np.sqrt(self.energy)
        return super().step(c, v, velocity)

    def relax(self, b1, t1, velocity):
        # Each EC unit of stable contrast removed raises the center of
        # mass by the fractional density change times H/8. Never spend
        # more turbulent energy than is available in the local cell.
        jump = np.maximum(0., b1-t1)
        cost = 9.81*self.h*(.00075/1500.)/8.
        requested = jump * (-np.expm1(-self.dt*8*self.mix/(15*self.h)))
        if self.treatment != "ordinary":
            amount = np.minimum(requested, self.energy/cost)
            work = cost*amount
            self.energy = np.maximum(0., self.energy-work)
            self.stats["work"] += float(work.sum())
        else:
            amount = requested
        self.anomaly = .5*(jump-amount)
        self.stats["mix_min"] = min(self.stats["mix_min"], float(self.energy.min()))
        assert np.isfinite(self.energy).all() and self.energy.min() >= 0.
        assert (self.anomaly >= 0.).all()
