"""Deep Hoek boundary experiments. Only incoming profile measurements are used."""

import sys
from collections import deque
from unittest.mock import patch

import front
import numpy as np
import peaks
from support import save

from period10 import OLD, source

PRIOR = front.profile


class Supply:
    def __init__(self, method):
        self.flags = method.split("-")
        self.history = deque(maxlen=75)
        self.added = []
        self.calls = 0

    def __call__(self, section, eta, salt, limit, taper):
        # The integrator supplies both ends of each step. The previous
        # right endpoint recurs as the left endpoint of the following step.
        if self.calls == 0 or self.calls % 2:
            self.history.append(salt[2])
        self.calls += 1
        flat = PRIOR(section, eta, salt, limit, False)
        if "current" in self.flags or "flat" in self.flags:
            return flat
        z, w = map(np.asarray, section[:2])
        top, mid, bottom = salt
        maximum = max(self.history)
        stable = max(0, bottom - mid)
        # Continue only below the deepest instrument. Test different
        # hypotheses about where the observed halocline terminates.
        span = 4.5
        deficit = max(0, limit - bottom)
        if "memory" in self.flags:
            stable = min(stable, maximum - bottom)
        if "pool" in self.flags:
            stable = min(stable, max(0, np.mean(self.history) - bottom))
        if "marine" in self.flags:
            stable *= deficit / max(limit, 1e-12)
        if "front" in self.flags:
            stable *= deficit / max(1e-12, deficit + stable)
        if "bed" in self.flags:
            stable = max(0, stable - max(0, mid - top) * 4.5 / 2)
        if "bounded" in self.flags:
            stable *= deficit / max(1e-12, deficit + stable)
        if "wedge" in self.flags:
            stable *= max(0, 1 - np.mean(self.history) / max(limit, 1.0e-10))
        if "tail" in self.flags:
            stable = min(stable, max(0, mid - top) * 4.5 / 2)
        if "capped" in self.flags:
            stable = min(stable, deficit)
        if "mixed" in self.flags:
            stable *= max(0, 1 - (bottom - top) / max(bottom, 1e-12))
        if "dilute" in self.flags:
            stable *= max(0, 1 - 2 * bottom / max(limit, 1e-9))
        if "lens" in self.flags:
            stable *= max(0, 1 - 2 * mid / max(limit, 1e-9))
        if "haline" in self.flags:
            # Peak gradient lies below the deepest sensor only if that
            # sample is on the fresher side of a two-endmember front.
            stable *= bottom < 0.5 * limit
        if "thin" in self.flags:
            span = 2.25
        if "full" in self.flags:
            span = 9
        if stable > 0 and deficit > 0:
            # Cap the extrapolation at the largest deep measurement so far.
            # Split the area integral at the cap for exact Gaussian quadrature.
            end = span * (1 - np.sqrt(max(0, 1 - 9 * deficit / (span * stable))))
            knots = np.unique(np.r_[z, -6.75, -9, -9 - end])
            knots = knots[(knots >= z[0]) & (knots <= -6.75)]
            half = np.diff(knots) / 2
            q = knots[1:] - half + np.array([[-1], [1]]) * half / np.sqrt(3)
            vol = half * np.interp(q, z, w)
            depth = np.clip(-9 - q, 0, end)
            extra = stable / 4.5 * depth * (1 - depth / (2 * span))
            assert extra.max() <= deficit + 1e-9
            delta = float((vol * extra).sum() / vol.sum())
            flat[2] += delta
            self.added.append(delta)
        else:
            self.added.append(0.0)
        return flat


def run(p, method):
    profile = Supply(method)
    import wedge

    mix = wedge.turbulent_transfer

    def stir(block, incident, dt, diag):
        flags = profile.flags
        if set(flags) & {"rich", "damp", "weak", "buoy", "local"}:
            s = np.asarray(block.salinities())
            z = np.asarray(block.levels())
            g = 0.00076 * 9.81 * np.maximum(0, s[:, 2] - s[:, 0])
            h = z[:, 0] - z[:, -1]
            owner, face, count = incident
            a = np.asarray(block.areas())[owner]
            v = np.asarray(block.velocities())[face]
            e = (
                np.bincount(
                    owner,
                    (a * v**2).sum(1) / np.maximum(1.0e-9, a.sum(1)),
                    minlength=len(h),
                )
                / count
            )
            ri = g * h / (g * h + 4 * e + 0.04)
            if "rich" in flags:
                dt = dt * (1 + 0.2 * ri)
            if "weak" in flags:
                dt = dt * (1 + 0.1 * ri)
            if "buoy" in flags:
                dt = dt * (1 + 0.5 * ri)
            if "damp" in flags:
                dt = dt * (1 - 0.1 * ri)
            if "local" in flags:
                dt = dt * (
                    1
                    + ri
                    * (0.028 * np.sqrt(9.81) / np.maximum(h, 0.1) ** (1 / 6) / 0.05 - 1)
                )
        if set(flags) & {
            "drag",
            "velocity",
            "shear",
            "work",
            "lag",
            "strain",
            "pulse",
            "skin",
            "wall",
        }:
            from flush import mixing_faces

            owner, face, count = incident
            a = np.asarray(block.areas())
            u = np.asarray(block.velocities())[face]
            weight = a[owner] / np.maximum(a[owner].sum(1, keepdims=True), 1.0e-12)

            def avg(x):
                return np.bincount(owner, x, minlength=len(a)) / count

            power = avg((weight * u**2).sum(1))
            normal = (weight * u).sum(1)
            variance = avg((weight * (u - normal[:, None]) ** 2).sum(1))
            if "work" in flags:
                power = avg((weight * abs(u) ** 3).sum(1)) ** (2 / 3)
            if "velocity" in flags:
                power = avg(u[:, 2] ** 2)
            if "drag" in flags:
                z = np.array(block.levels())
                dt = (
                    dt
                    * (
                        0.028
                        * np.sqrt(9.81)
                        / np.maximum(0.1, z[:, 0] - z[:, -1]) ** (1 / 6)
                    )
                    / 0.05
                )
            if "skin" in flags or "wall" in flags:
                z = np.array(block.levels())
                ratio = (
                    0.028
                    * np.sqrt(9.81)
                    / np.maximum(0.1, z[:, 0] - z[:, -1]) ** (1 / 6)
                    / 0.05
                )
                if "skin" in flags:
                    dt = dt * np.maximum(1, ratio)
                else:
                    # Only the bed-driven part of the energy receives
                    # the bottom friction correction.
                    power = np.maximum(0, power - variance) * ratio**2 + variance
            if "shear" in flags:
                power += variance
            if "strain" in flags:
                power += variance * (avg(normal) > 0)
            if "pulse" in flags:
                power += variance * (avg(normal) < 0)
            if "lag" in flags:
                z = np.array(block.levels())
                tau = (z[:, 0] - z[:, -1]) / (0.05 * np.maximum(0.01, np.sqrt(power)))
                power = power + (getattr(profile, "last", power) - power) * np.exp(
                    -dt / tau
                )
                profile.last = power
            block, incident = mixing_faces(block, power)
        return mix(block, incident, dt, diag)

    with (
        patch.object(wedge, "turbulent_transfer", stir),
        patch.object(peaks, "source", source),
        patch.object(front, "profile", profile),
    ):
        r = peaks.run(
            p,
            "base"
            if method == "base"
            else "wide"
            if "wide" in profile.flags
            else "mid",
        )
    if profile.added:
        r["boundary_delta_mg_l"] = float(np.mean(profile.added)) * 554
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["nl"]:
        r = run(p, method)
        print(method, p, [round(v["rmse"]) for v in r["scores"].values()], flush=True)
        save(f"nl_{method}_{p}", r)
