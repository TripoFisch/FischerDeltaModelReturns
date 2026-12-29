"""A bounded accelerator for the implicit shoreline volume iteration."""

import sys
import time
from functools import lru_cache
from unittest.mock import patch

import numpy as np

import timed
from coastmesh import load
from harness import TARGETS, development, save
from pressure import Step
from trials import suite


class Iteration(Step):
    def advance(self, z, flux, inflow, increment, volume, sea, law, open_gate):
        g = self.fields.grid
        theta = self.theta
        weighted = self.scale * (flux + self.slope * (z[g.a] - z[g.b]))
        rhs = -self.dt * (self.d @ weighted)
        rhs[self.p] += self.dt * (1.0 - theta) * inflow
        release = inflow
        free = rhs
        if self.fields.cut:
            correction = (
                self.fields.volume(z + increment) - volume - self.reference * increment
            )
            free = rhs - correction
        # Depth-five Anderson acceleration of storage corrections only.
        last = None
        residuals = []
        proposals = []
        for it in range(1, 61):
            dz = self.solve(free)
            if open_gate:
                release, err = self.gates(z[self.p] + dz[self.p], law, sea, release)
                dz += self.green @ release
            else:
                release = np.zeros_like(release)
                err = 0.0
            level = z + dz
            water = self.fields.volume(level)
            if not self.fields.cut:
                break
            next_corr = water - volume - self.reference * dz
            if abs(next_corr - correction).sum() < 0.15:
                break
            errv = next_corr - correction
            proposal = next_corr
            if last is not None:
                prev, prior = last
                residuals = (residuals + [errv - prev])[-5:]
                proposals = (proposals + [next_corr - prior])[-5:]
                r = np.stack(residuals)
                p = np.stack(proposals)
                weights = np.linalg.lstsq(r @ r.T, r @ errv, rcond=1.0e-11)[0]
                adjust = weights @ p
                if np.isfinite(adjust).all() and np.linalg.norm(
                    adjust
                ) < 20 * np.linalg.norm(errv):
                    proposal = next_corr - adjust
            last = (errv, next_corr)
            correction = proposal
            free = rhs - correction
        else:
            raise RuntimeError(
                f"stage-volume iteration failed at min {level.min()} max {level.max()}"
            )
        middle = weighted + theta * self.scale * self.slope * (dz[g.a] - dz[g.b])
        out = flux + (middle - flux) / theta
        # Reconstruct all face discharges independently for the storage check.
        budget = (
            water - volume + self.dt * (self.d @ (flux * (1.0 - theta) + out * theta))
        )
        budget[self.p] -= self.dt * (inflow * (1.0 - theta) + release * theta)
        defect = np.abs(budget).sum()
        if not defect < 1.0:
            raise RuntimeError(f"volume residual {defect} m3")
        if self.fields.cut and (level.min() <= -self.fields.cut or water.min() <= 0.0):
            raise RuntimeError(f"dried active cell at {level.min()} m")
        return level, out, release, dz, water, budget.sum(), defect, err, it


@lru_cache(maxsize=2)
def operator(dx, cut, dt):
    return Iteration(load(dx, cut), dt)


def run(period, series, step, gate, spec):
    with patch.object(timed, "operator", operator):
        return timed.run(period, series, step, gate, spec)


def compare():
    series = development("pia")
    cases = {}
    tests = {"reference": timed.run, "accelerated": run}
    results = {}
    for k, method in tests.items():
        start = time.perf_counter()
        sim = method("pia", series, 300, "geometry", (200, 3))
        elapsed = time.perf_counter() - start
        cases[k] = sim
        h = sim["info"]
        results[k] = {
            "largest_iteration_count": h["largest_volume_iteration_count"],
            "mean_iterations": h["mean_iterations"],
            "max_local_l1_m3": h["max_absolute_local_sum_m3"],
            "relative_net_water_error": h["net_storage_fraction_prism"],
            "elapsed_s": elapsed,
        }
        print(k, results[k], flush=True)
    a, b = cases.values()
    assert np.array_equal(a["times"], b["times"])
    assert np.array_equal(a["closed"], b["closed"])
    mismatch = {s: np.max(abs(a["stages"][s] - b["stages"][s])) for s in TARGETS}
    assert max(mismatch.values()) < 1.0e-5, mismatch
    diff = abs(a["q"] - b["q"]).max() / abs(a["q"]).max()
    assert diff < 1.0e-4, diff
    results["paired"] = {
        "maximum_stage_change_m": mismatch,
        "largest_change_over_peak_exchange": diff,
    }
    save("iteration-check", results)
    print(results["paired"], flush=True)


if __name__ == "__main__":
    name = sys.argv[1]
    if name == "check":
        compare()
    else:
        assert name in ("coast", "depth", "tight")
        choices = {"coast": (200, 3), "depth": (200, 4), "tight": (100, 3)}
        names = (
            ("current", "geometry", "effective")
            if len(sys.argv) < 3
            else tuple(sys.argv[2:])
        )
        assert names and set(names) <= {"current", "geometry", "effective"}
        suite(name, {name: choices[name]}, runner=run, gates=names)
