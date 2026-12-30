"""Conservative normal heat diffusion beneath a finite volume of moving water."""
import math

import numpy as np
from fdmr_plugins.river_routing import heat

K = 1.5  # W / (m K)
CV = 2.96e6  # J / (m3 K)
LAYERS = (.05, .1, .2, .4, .8)  # m, measured downward from the contact


class Column:
    def __init__(self, area, initial, dt, slab=False):
        self.area = np.asarray(area, dtype=float)
        self.initial = float(initial)
        self.state = np.full((1 if slab else 5, len(area)), initial, dtype=float)
        dz = np.array([math.sqrt(K / CV * 86400 / math.pi)] if slab else LAYERS)
        # One matrix per timestep size, shared by all wetted cells. The bed
        # operator is expressed per unit fixed area, with insulated ends.
        self.cap = dz * CV
        interfaces = np.diff(np.eye(len(dz)), axis=0)
        conductance = 2 * K / (dz[1:] + dz[:-1])
        matrix = np.diag(self.cap) + dt * (interfaces.T * conductance) @ interfaces
        self.diffusion = np.linalg.solve(matrix, np.diag(self.cap))
        self.response = self.diffusion[:, :1] / self.cap[0]
        self.contact = dt * 2 * K / dz[0]
        self.debit = 0.
        self.gross = 0.

    def step(self, water, volume, area):
        # Eliminate the unknown surface flux from the implicit bed and
        # water equations. Positive flux leaves the water. No exchange
        # across dry contact, but diffusion within the bed continues.
        bed = self.diffusion @ self.state
        contact = np.minimum(self.area, area)
        fraction = np.divide(contact, self.area, out=np.zeros_like(contact), where=self.area > 0)
        strength = self.contact * fraction
        per_water = np.divide(self.area, volume * heat.RHO_CP,
                              out=np.zeros_like(water), where=volume > 0)
        impulse = strength * (water - bed[0]) / (1 + strength * (self.response[0, 0] + per_water))
        impulse[volume <= 0] = 0.
        water -= impulse * per_water
        self.state = bed + self.response * impulse
        self.debit += float(self.area @ impulse)
        self.gross += float(self.area @ np.abs(impulse))

    def change(self):
        return float(self.cap @ (self.state - self.initial) @ self.area)


class Coupled:
    def __init__(self, air, g, geom, clock, issue, initial, method):
        self.air = air
        self.net = g.net
        self.dt = g.dt
        self.ch = g.net.channel_of
        self.n = g.net.n[self.ch]
        self.horizontal = method == 'B'
        pre = clock <= issue
        if self.horizontal:
            area = geom.surface[pre].min(axis=0)
        else:
            area = geom.perimeter[pre].min(axis=0) * g.net.length
        self.bed = Column(area[self.ch] / self.n, initial, self.dt, slab=method == 'C')

    @property
    def transferred(self):
        return self.air.transferred - self.bed.debit / heat.RHO_CP

    def step(self, i, tr, geometry, flow, dt):
        assert self.dt == dt
        self.air.step(i, tr, geometry, flow, dt)
        area = (geometry.surface[i] if self.horizontal
                else geometry.perimeter[i] * self.net.length)
        self.bed.step(tr.c, tr.v, area[self.ch] / self.n)

    def budget(self):
        change = self.bed.change()
        closure = abs(change - self.bed.debit) / max(self.bed.gross, 1.)
        assert closure <= 1.e-7
        return dict(air_J=self.air.budget()['heat_J'], bed_change_J=change,
                    exchanged_J=self.bed.debit, absolute_exchange_J=self.bed.gross,
                    bed_relative=closure, active_area_m2=float(self.bed.area.sum()))


def check():
    for slab in (False, True):
        area = np.array([100., 33., 5., 0.])
        volume = np.array([200., 0., 50., 500.])
        b = Column(area, 14., 300, slab)
        temp = np.full(4, 14.)
        b.step(temp, volume, area)
        np.testing.assert_allclose(b.state, 14., rtol=1.e-14)
        temp[:] = 22.
        for fraction in (0., 1., .5, 0.):
            original = temp.copy()
            for _ in range(288):
                b.step(temp, volume, fraction * area)
            if not fraction:
                np.testing.assert_array_equal(temp, original)
            assert temp[1] == temp[3] == 22.
            assert np.max(b.state) <= 22. and temp.min() > 14.
            np.testing.assert_allclose(float((22. - temp) @ volume) * heat.RHO_CP,
                                       b.change(), rtol=1.e-10, atol=.01)
        assert temp[0] < 22.
    print('isothermal, dry, wet, partial contact, isolated storage and total heat passed')


if __name__ == '__main__':
    check()
