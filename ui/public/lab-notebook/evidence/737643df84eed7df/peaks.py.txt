"""Instrument, but leave unchanged, the implicit moving-volume tide calculation."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.sparse import coo_matrix, csgraph

from original import (
    GRIDS,
    MAIN,
    PERIODS,
    THRESHOLD,
    WORK,
    H,
    accelerated,
    coords,
    expected,
    frozen,
    old_profile,
    physical,
    press,
    terrain,
    timed,
    trials,
)

CUTS = (4.0, 8.0)


def alternative(g, i):
    """One face removed, detect the edge's shortest alternate hydraulic path."""
    n = len(g.storage)
    adj = coo_matrix((np.arange(len(g.a)) != i, (g.a, g.b)), shape=(n, n)).tocsr()
    adj.eliminate_zeros()
    length = csgraph.dijkstra(adj, directed=False, indices=g.a[i], unweighted=True)[
        g.b[i]
    ]
    return int(length) if np.isfinite(length) else None


class Peaks:
    def __init__(self, operator):
        self.g = operator.fields.grid
        self.n = len(self.g.area)
        self.count = 0
        self.fast = np.zeros((3, self.n), np.int32)
        self.peak = np.zeros(self.n)
        self.at = np.zeros(self.n, np.int64)
        self.absolute = 0.0
        self.sumfast = np.zeros(3)
        self.maximum = 0.0
        self.data = None
        self.critical = np.sqrt(press.G * self.g.depth)

    def add(self, t, q):
        speed = abs(q) / self.g.area
        faster = speed > self.peak
        self.peak[faster] = speed[faster]
        self.at[faster] = t
        self.count += 1
        self.absolute += abs(q).sum()
        for r, limit in enumerate((*CUTS, self.critical)):
            over = speed > limit
            self.fast[r] += over
            self.sumfast[r] += abs(q[over]).sum()
        i = np.argmax(speed)
        if speed[i] <= self.maximum:
            return None
        self.maximum = speed[i]
        return int(i)

    def describe(self, operator, dt):
        if not self.count:
            return {"n": 0}
        g = self.g
        width = g.area / g.depth
        ranks = np.argsort(-self.peak, kind="stable")[:12]
        result = {
            "n": self.count,
            "extreme": self.data,
            "peak_ms": self.maximum,
            "max_reference_froude": float(max(self.peak / self.critical)),
            "leaders": [
                {
                    "face": int(i),
                    "time": H.zeedata.utc(int(self.at[i])),
                    "speed_ms": self.peak[i],
                    "width_m": width[i],
                    "nominal_froude": self.peak[i] / self.critical[i],
                    "distance_to_gate_centres_m": min(
                        np.linalg.norm(
                            operator.xy[g.portals]
                            - 0.5 * (operator.xy[g.a[i]] + operator.xy[g.b[i]]),
                            axis=1,
                        )
                    ),
                    "alternate_path_faces": alternative(g, i),
                }
                for i in ranks
            ],
            "peak_quantiles_ms": np.quantile(
                self.peak, [0.5, 0.9, 0.99, 0.999, 1]
            ).tolist(),
        }
        for r, key in enumerate(("over4", "over8", "nominal_supercritical")):
            support = self.fast[r]
            result[key] = {
                "faces": int(np.count_nonzero(support)),
                "seconds_at_longest": int(support.max()) * dt,
                "fraction_absolute_transport_samples": self.sumfast[r]
                / max(self.absolute, 1.0e-9),
                "fraction_width_time": (width @ support) / (width.sum() * self.count),
                "face_steps": int(np.sum(support)),
            }
        return result


class Observer:
    def __init__(self, method, period):
        self.inner = method
        self.dt = method.dt
        self.fields = method.fields
        self.xy = coords(self.fields.grid)
        self.core = old_profile(self.fields.grid.dx)
        self.t, self.start, self.stop = H.calendar(period)
        self.panels = {"warm": Peaks(self), "scored": Peaks(self)}
        self.accum = []
        self.incident = abs(method.d).tocsr()

    def advance(self, z, flux, inflow, increment, volume, sea, law, opened):
        ret = self.inner.advance(z, flux, inflow, increment, volume, sea, law, opened)
        self.t += self.dt
        y, q, source, _delta, water = ret[:5]
        g = self.fields.grid
        panel = self.panels["scored" if self.t >= self.start else "warm"]
        i = panel.add(self.t, q)
        if i is None:
            return ret
        a, b = g.a[i], g.b[i]
        pair = np.array([a, b])
        xy = self.xy[pair].mean(axis=0)
        mu = self.inner.theta
        weighted = flux[i] + mu * (q[i] - flux[i])
        jump = (1 - mu) * (z[a] - z[b]) + mu * (y[a] - y[b])
        friction = self.fields.drag[i] * weighted * g.dx / (press.G * g.area[i])
        inertia = (q[i] - flux[i]) * g.dx / (self.dt * press.G * g.area[i])
        at_port = np.zeros_like(z)
        at_port[g.portals] = (1 - mu) * inflow + mu * source
        section = (1 - mu) * flux + mu * q
        outflow = self.inner.d[pair] @ section
        independent = (water[pair] - volume[pair]) / self.dt + outflow - at_port[pair]
        x, y0 = terrain.REV.transform(*xy)
        panel.data = {
            "face": i,
            "clock": H.zeedata.utc(int(self.t)),
            "gate_open": bool(opened),
            "face_RD_m": xy.tolist(),
            "lon": x,
            "lat": y0,
            "pair": pair.tolist(),
            "center_RD_m": self.xy[pair].tolist(),
            "degree": np.diff(self.incident.indptr)[pair].tolist(),
            "face_discharge_m3s": q[i],
            "face_mean_m3s": weighted,
            "width_m": g.area[i] / g.depth[i],
            "depth_m": g.depth[i],
            "area_m2": g.area[i],
            "storage_m2": g.storage[pair].tolist(),
            "core_m2": self.core[pair].tolist(),
            "high_water_m2": self.fields.maximum[pair].tolist(),
            "level_m": y[pair].tolist(),
            "volume_change_m3s": ((water[pair] - volume[pair]) / self.dt).tolist(),
            "net_out_m3s": outflow.tolist(),
            "gate_supply_m3s": at_port[pair].tolist(),
            "mean_head_m": jump,
            "drag_head_m": friction,
            "acceleration_head_m": inertia,
            "velocity_head_m": (q[i] / g.area[i]) ** 2 / (2 * press.G),
            "linear_momentum_error_m": jump - friction - inertia,
            "water_error_m3s": independent.tolist(),
            "external_level_m": sea,
        }
        return ret

    def report(self, title):
        assert self.t == self.stop
        saved = {}
        for key, panel in self.panels.items():
            saved[key + "_speed"] = panel.peak
            saved[key + "_clock"] = panel.at
            saved[key + "_duration"] = panel.fast
        np.savez_compressed(WORK / "research" / (title + ".npz"), **saved)
        return {name: q.describe(self, self.dt) for name, q in self.panels.items()}


def solve(case, key, period, dt):
    series = H.development(period)
    watched = Observer(case, period)
    with patch.object(timed, "operator", return_value=watched):
        sim = timed.run(period, series, dt, MAIN, (case.fields.grid.dx, THRESHOLD))
    result = trials.evaluate(period, series, sim, dt, MAIN)
    result["probes"] = watched.report(key)
    return sim, result


def original(period, dx, dt):
    assert period in PERIODS and dx in GRIDS and dt == 300
    lock = frozen("trace")
    ref = expected(period, dx, dt)
    key = f"ref-{period}-{dx}"
    assert not Path(key + ".json").exists()
    _, r = solve(accelerated.Iteration(physical(dx), dt), key, period, dt)
    diff = {
        site: {
            subset: r["stations"][site][subset]["rmse"]
            - ref["stations"][site][subset]["rmse"]
            for subset in ("paired", "both_00")
        }
        for site in H.TARGETS
    }
    errors = [abs(x) for pair in diff.values() for x in pair.values()]
    peak = max(p["peak_ms"] for p in r["probes"].values())
    errors.extend(
        [
            abs(peak - h["max_face_speed_ms"])
            for h in (r["hydraulics"], ref["hydraulics"])
        ]
    )
    supported = bool(
        max(errors) < 1.0e-5
        and r["decision"]["passes"]
        and all(
            abs(p["extreme"]["linear_momentum_error_m"]) < 1.0e-8
            for p in r["probes"].values()
        )
    )
    r.update(
        identity=lock,
        stage_change_m=diff,
        largest_difference=max(errors),
        supported=supported,
    )
    H.save(key, r)
    assert supported
    for panel, v in r["probes"].items():
        h = v["extreme"]
        print(
            key,
            panel,
            h["clock"],
            h["face_RD_m"],
            round(v["peak_ms"], 4),
            h["width_m"],
            h["gate_supply_m3s"],
            v["over8"]["faces"],
            flush=True,
        )


if __name__ == "__main__":
    original(sys.argv[1], int(sys.argv[2]), 300)
