"""Experimental vertical-plane gravity current. No calibration or runtime hooks."""

import ctypes as C
from pathlib import Path
import os
from scipy import fft
import numpy as np
from roma import G, H as H, ROME as ROME, toe

SCR = Path(os.environ["SCR"])
HERE = Path(__file__).resolve().parent
D = C.c_double
I = C.c_int
A = np.ctypeslib.ndpointer(np.float64, ndim=2, flags="C_CONTIGUOUS")
lib = C.CDLL(str(SCR / "nose.so"))
lib.rhs.argtypes = [I, I] + [D] * 6 + [A] * 6
lib.rhs.restype = None
lib.current.argtypes = [I, I, D, D, I] + [A] * 4
lib.current.restype = D


class Plane:
    """A closed section. The streamfunction vanishes at every wall."""

    def __init__(
        self, L, H, nz, gp, nu=1.0e-6, K=1.5e-9, theta=1.5, solid=False, ratio=1.0
    ):
        nx = round(L / H * nz / ratio)
        assert (
            nx > 4
            and nz > 4
            and 1 <= theta <= 2
            and H > 0
            and L > 0
            and gp >= 0
            and min(nu, K) >= 0
        )
        dz = H / nz
        dx = L / nx
        self.shape = nx, nz, dx, dz
        self.parts = gp, nu, K, theta
        self.solid = int(solid)
        self.x = dx * (np.arange(nx) + 0.5)
        self.z = dz * (np.arange(nz) + 0.5)
        self.c = np.zeros((nz, nx))
        self.dc = np.empty_like(self.c)
        self.om = np.zeros((nz + 1, nx + 1))
        self.dom = np.empty_like(self.om)
        self.psi = np.zeros_like(self.om)
        self.u = np.zeros_like(self.om)
        self.w = np.zeros_like(self.om)
        # DST-I diagonalizes the 5-point Dirichlet pressure-curl operator.
        self.inv = 0.25 / (
            (np.sin(np.arange(1, nx) * np.pi / (2 * nx)) / dx) ** 2
            + ((np.sin(np.arange(1, nz) * np.pi / (2 * nz)) / dz) ** 2)[:, None]
        )
        self.visc = 2 * max(nu, K) * (1 / dx**2 + 1 / dz**2)
        self.head = np.sqrt(gp * H) / min(dx, dz)
        self.t = 0.0
        self.n = 0
        self.cfl = 0.0

    def fill(self, gate, h=1.0, low=1.0, high=0.0, mirror=False):
        nx, nz, dx, dz = self.shape
        cut = np.clip((gate - self.x) / dx + 0.5, 0.0, 1.0)
        base = np.clip((h * nz - self.z / dz) + 0.5, 0.0, 1.0)
        self.c[:] = (high + (low - high) * base[:, None]) * (
            cut[::-1] if mirror else cut
        )
        ideal = gate * (h * low + (1 - h) * high) / dx * nz
        assert np.isclose(self.c.sum(), ideal)
        self.m = self.c.sum()
        self.c0 = self.c.max()
        self.init_energy = self.energy()

    def energy(self):
        # per unit width, divided by cell area and reference density
        ke = 0.5 * ((self.u * self.u).sum() + (self.w * self.w).sum())
        return ke + self.parts[0] * (self.z[:, None] * self.c).sum()

    def velocities(self):
        omega = self.om[1:-1, 1:-1]
        v = fft.dstn(omega, type=1)
        v *= self.inv
        self.psi[1:-1, 1:-1] = fft.idstn(v, type=1, overwrite_x=True)
        return lib.current(*self.shape, self.solid, self.psi, self.om, self.u, self.w)

    def advance(self, tmax, cfl=0.35):
        # Strong stability preserving two-stage Runge-Kutta.
        assert tmax >= self.t - 1.0e-9
        while tmax - self.t > 1.0e-12:
            u1 = self.velocities()
            dt = min(tmax - self.t, cfl / max(self.head, u1 + self.visc, 1.0e-7))
            c = self.c.copy()
            om = self.om.copy()
            lib.rhs(*self.shape, *self.parts, c, om, self.u, self.w, self.dc, self.dom)
            self.c += self.dc * dt
            self.om += self.dom * dt
            u2 = self.velocities()
            lib.rhs(
                *self.shape,
                *self.parts,
                self.c,
                self.om,
                self.u,
                self.w,
                self.dc,
                self.dom,
            )
            self.c[:] = (c + self.c + dt * self.dc) * 0.5
            self.om[:] = (om + self.om + dt * self.dom) * 0.5
            self.t += dt
            self.n += 1
            self.cfl = max(self.cfl, (max(u1, u2) + self.visc) * dt)
            if self.cfl > 0.57 or self.n > 1000000:
                raise ArithmeticError("step limit")
        self.velocities()

    def record(self, gate, rev=False):
        nx, nz, dx, dz = self.shape
        c = self.c[:, ::-1] if rev else self.c
        x = self.x
        peak = c.max(axis=0)
        avg = c.mean(axis=0)
        escaped = np.clip(0.5 + (x - gate) / dx, 0.0, 1.0)
        # Split a gate cell by overlap for the exchange estimate.
        # Every published exchange control uses a cell boundary.
        d = np.diff(self.u[:-1], axis=1) / dx + np.diff(self.w[:, :-1], axis=0) / dz
        p = dict(
            t=self.t,
            step=self.n,
            cfl=self.cfl,
            tip=toe(x, peak, 0.01),
            tenth=toe(x, peak, 0.10),
            column=toe(x, avg, 0.01),
            base=toe(x, c[0], 0.01),
            gate=(c * escaped).sum() / self.m,
            peak=c.max(),
            low=c.min(),
            salt=abs(c.sum() / self.m - 1),
            div=abs(d).max(),
            energy=self.energy() / self.init_energy if self.init_energy else 1.0,
            mix=1.0 - (c * c).sum() / (self.m * self.c0),
        )
        if (
            not np.isfinite(list(p.values())).all()
            or p["salt"] > 1e-7
            or p["low"] < -1e-8
            or p["peak"] > self.c0 + 1e-8
        ):
            raise ArithmeticError(str(p))
        return p


def audit():
    import json

    g = 0.02 * G
    tests = {}
    base = Plane(2.4, 0.4, 24, g)
    base.fill(1.2)
    rev = Plane(2.4, 0.4, 24, g)
    rev.fill(1.2, mirror=True)
    still = Plane(2.4, 0.4, 24, g)
    still.fill(2.4)
    ctr = Plane(2.4, 0.4, 24, g * 4, nu=2.0e-6, K=3.0e-9)
    ctr.fill(1.2)
    for p in [base, rev, still, ctr]:
        p.advance(2.0 if p is ctr else 4.0)
    tests.update(
        mirror=float(abs(base.c - rev.c[:, ::-1]).max()),
        still=float(abs(still.c - 1.0).max()),
        still_speed=float(abs(still.u).max()),
        buoyancy=float(abs(base.c - ctr.c).max()),
    )
    print(tests)
    assert max(tests.values()) < 1e-7
    tests.update(base=base.record(1.2), other=rev.record(1.2, True))
    (HERE / "turn-audit.json").write_text(json.dumps(tests, indent=2) + "\n")


if __name__ == "__main__":
    audit()
