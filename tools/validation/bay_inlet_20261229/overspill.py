"""Carry volume between banks through surveyed wet saddles, alongside deep paths."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

import peaks
import saddles
from decisions import evaluate, guard
from original import GRIDS, PERIODS, H, frozen, physical, press

DT = 300


class Solver(press.Step):
    """New-step shallow exchange and the unchanged deep pressure equation."""

    def __init__(self, dx):
        f = physical(dx)
        super().__init__(f, DT)
        self.side = saddles.load(dx)
        # Solve only for deep cells. The linearized shallow contribution is
        # reused as a preconditioner. Re-evaluate its true curve every iteration.
        g = f.grid
        c = self.theta * DT * self.slope * self.scale
        mat = (
            sparse.diags(self.reference)
            + self.d @ sparse.diags(c) @ self.d.T
            + DT * self.side.tangent
        ).tocsc()
        self.solve = splu(mat, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0).solve
        n = len(self.p)
        excitation = np.zeros((len(g.storage), n))
        excitation[self.p, np.arange(n)] = self.theta * DT
        self.green = self.solve(excitation)
        self.response = self.green[self.p]
        assert np.allclose(self.response, self.response.T, rtol=1.0e-10, atol=1.0e-13)
        self.audit = dict(
            guard(f),
            steps=0,
            maximum_sum_m3s=0.0,
            minimum_power_W=0.0,
            total_loss_j=0.0,
            maximum_added_volume_rate_m3s=0.0,
            maximum_added_contact_pair_m3s=0.0,
            maximum_transfer_by_cell_m3s=0.0,
            max_budget_error_m3=0.0,
            max_deep_only_unbalanced_m3s=0.0,
            maximum_replay_abs_eta_m=0.0,
            max_iterations=0,
            near_closure_s=0,
        )
        self.last = None

    def remnant(self, level, dz, volume):
        g = self.side
        water = self.fields.volume(level)
        paths = g.currents(level)
        delta = g.scatter(paths)
        nonlinear = (water - volume - self.reference * dz) + DT * (
            delta - g.tangent @ dz
        )
        return nonlinear, water, paths, delta

    def advance(self, z, flux, inflow, increment, volume, sea, law, open_gate):
        g = self.fields.grid
        theta = self.theta
        weighted = self.scale * (flux + self.slope * (z[g.a] - z[g.b]))
        rhs = -DT * (self.d @ weighted)
        rhs[self.p] += DT * (1 - theta) * inflow
        release = inflow
        correction = self.remnant(z + increment, increment, volume)[0]
        residuals = []
        proposals = []
        last = None
        # Use the same depth-five acceleration and tolerance as the control.
        for it in range(1, 61):
            dz = self.solve(rhs - correction)
            if open_gate:
                release, err = self.gates(z[self.p] + dz[self.p], law, sea, release)
                dz += self.green @ release
            else:
                release = np.zeros_like(release)
                err = 0.0
            y = z + dz
            new, water, q, div = self.remnant(y, dz, volume)
            diff = new - correction
            if abs(diff).sum() < 0.15:
                break
            proposal = new
            if last is not None:
                prev, prior = last
                residuals = (residuals + [diff - prev])[-5:]
                proposals = (proposals + [new - prior])[-5:]
                r = np.stack(residuals)
                p = np.stack(proposals)
                w = np.linalg.lstsq(r @ r.T, r @ diff, rcond=1.0e-11)[0]
                move = w @ p
                if np.isfinite(move).all() and np.linalg.norm(
                    move
                ) < 20 * np.linalg.norm(diff):
                    proposal = new - move
            last = (diff, new)
            correction = proposal
        else:
            raise RuntimeError(
                f"pressure did not converge at step {self.audit['steps'] + 1}, residual {abs(diff).sum():.6g} m3"
            )
        middle = weighted + theta * self.slope * self.scale * (dz[g.a] - dz[g.b])
        out = flux + (middle - flux) / theta
        # Scatter both ends again, independently of the implicit building blocks.
        deep = water - volume + DT * (self.d @ ((1 - theta) * flux + theta * out))
        deep[self.p] -= DT * ((1 - theta) * inflow + theta * release)
        b = self.side
        budget = deep.copy()
        np.add.at(budget, b.left, DT * q)
        np.add.at(budget, b.right, -DT * q)
        defect = abs(budget).sum()
        assert defect < 1.0, str(defect)
        assert abs(y).max() <= 3.0 and water.min() > 0.0
        assert abs(div.sum()) < 1.0e-6
        power = 9810 * q * (y[b.left] - y[b.right])
        assert power.min() >= -1.0
        assert np.isfinite(power).all()
        r = self.audit
        r["steps"] += 1
        r["minimum_power_W"] = min(r["minimum_power_W"], power.min())
        r["total_loss_j"] += power.sum() * DT
        r["near_closure_s"] += 0 if open_gate else DT
        self.last = div
        for tag, value in (
            ("maximum_sum_m3s", abs(div.sum())),
            ("maximum_added_volume_rate_m3s", abs(q).sum()),
            ("maximum_added_contact_pair_m3s", abs(q).max()),
            ("maximum_transfer_by_cell_m3s", abs(div).max()),
            ("max_budget_error_m3", defect),
            ("max_deep_only_unbalanced_m3s", abs(deep).max() / DT),
            ("maximum_replay_abs_eta_m", abs(y).max()),
            ("max_iterations", it),
        ):
            r[tag] = max(r[tag], value)
        return y, out, release, dz, water, budget.sum(), defect, err, it


class Watch(peaks.Observer):
    def advance(self, *a):
        result = super().advance(*a)
        p = self.panels["scored" if self.t >= self.start else "warm"]
        item = p.data
        if item is not None and "out_to_shallows_m3s" not in item:
            raw = item.pop("water_error_m3s")
            balance = self.inner.last[item["pair"]]
            item["out_to_shallows_m3s"] = balance.tolist()
            item["water_error_excluding_shallows_m3s"] = raw
            item["water_error_m3s"] = (raw + balance).tolist()
            assert np.max(abs(raw + balance)) < 1.0 / DT
        return result


def run():
    lock = frozen("spill")
    for dx in GRIDS:
        for period in PERIODS:
            key = f"overspill-{period}-{dx}"
            assert not Path(key + ".json").exists()
            method = Solver(dx)
            try:
                with patch.object(peaks, "Observer", Watch):
                    _, report = peaks.solve(method, key, period, DT)
                assert method.audit["steps"] > 0
            except (AssertionError, FloatingPointError, RuntimeError, ValueError) as e:
                report = {"failure": type(e).__name__, "reason": str(e)[:300]}
            H.save(key, {"identity": lock, "crossings": method.audit, **report})
            print(
                key,
                method.audit["steps"],
                report.get("mean_rmse", report.get("reason")),
                report.get("probes", {}).get("scored", {}).get("peak_ms"),
                flush=True,
            )
    evaluate("overspill")


if __name__ == "__main__":
    assert len(sys.argv) == 1
    run()
