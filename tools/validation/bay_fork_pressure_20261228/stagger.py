"""Test the order of the east arms while conserving all four end discharges."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CASES = ("sep03", "oct03", "nov02", "nov19")
ARMS = {"neutral": 0.0, "exchange": 0.5, "ordered": 1.0}


def cuts():
    from scipy import ndimage
    from terrain import axes, terrain

    x, y = np.meshgrid(np.arange(350, 1130, 2), np.arange(6200, 8600, 2))
    z, ok = terrain(x + 624000, y + 4200000, 20)
    ax = axes()
    results = []
    for stage in (0.0, 1.0, 1.7):
        labels, _ = ndimage.label(ok & (z < stage))
        region = labels[(y == 7500) & (x == 690)].item()
        assert region > 0
        use = labels == region
        for east in [900, 960, 1030]:
            entry = {}
            for ch, lo, hi in [(118, 7700, 8390), (116, 6900, 7590), (114, 6520, 6820)]:
                # East side cuts near the mouths. Include only water connected
                # to the main reach within this window, excluding isolated strips.
                m = (x == east) & (y >= lo) & (y <= hi) & use
                assert m.any()
                w = (stage - z[m]) ** (5 / 3)
                center = np.average(y[m], weights=w)
                node = 99 if ch != 114 else 97
                point = next(
                    np.array(line.coords[0])
                    for line, d in ax.values()
                    if d["up"] == node
                )
                entry[str(ch)] = {
                    "y": float(center),
                    "offset": float(center - (point[1] - 4200000)),
                    "span": [int(min(y[m])), int(max(y[m]))],
                }
            sep = entry["118"]["y"] - entry["116"]["y"]
            assert sep > 0
            results.append(
                {
                    "easting_m": east,
                    "stage_m": stage,
                    "separation_m": sep,
                    "arms": entry,
                }
            )
    return results


def ordered(north, south, out_north, out_south, c_north, c_south):
    """Transfer a load between OUTGOING groups. No change to incoming water.

    For two junctions in series with no storage on the short internal link,
    the head of each group uses its own incoming water first. Only the excess
    can reach the other group. Use proportions to tolerate Q rounding.
    """
    total = north + south
    if total <= 1.0e-9:
        return 0.0
    return min(north * out_south, south * out_north) / total * (c_north - c_south)


class Junction:
    def __init__(self, tr, g, fraction):
        self.tr = tr
        self.index = g.node_ids.index(99)
        self.next = g.node_ids.index(97)
        self.fraction = fraction
        self.original = tr.step
        self.data = []
        self.maximum = 0.0
        self.minimum = np.inf
        self.indices = []
        port = np.flatnonzero(tr.net.end_node == self.index)
        assert len(port) == 4
        for ch in (117, 118, 115, 116):
            i = g.channel_ids.index(ch)
            self.indices.append(next(int(p) for p in port if p % len(tr.net.n) == i))
        self.cells99 = tr.net.end_cell[self.indices]
        assert len(set(self.cells99)) == 4
        tr.step = self.step

    def step(self, w):
        tr = self.tr
        self.old = tr.split
        if self.old is not None:
            self.ports = self.old.ports
            self.cells = self.old.cells
            assert not set(self.indices).intersection(self.ports)
        tr.split = self
        self.flux = np.zeros(5)
        n = self.original(w)
        tr.split = self.old
        if self.old is not None:
            self.old.ports = self.ports
        self.flux[4] = tr.node_concentration_time[self.next] / w.dt
        self.data.append(self.flux)
        return n

    def route(self, rate, flow, total, face, mixed, dt):
        p = self.indices
        q = flow[p]
        incoming = q.clip(min=0.0)
        outgoing = (-q).clip(min=0.0)
        assert abs(total[self.index] - incoming.sum()) < 1.0e-7
        f = face[p]
        if (
            outgoing[:2].sum() > 0
            and outgoing[2:].sum() > 0
            and incoming.sum() > 1.0e-9
        ):
            an, bn = incoming[:2].sum(), incoming[2:].sum()
            a, b = outgoing[:2].sum(), outgoing[2:].sum()
            ca = incoming[:2] @ f[:2] / an if an else 0.0
            cb = incoming[2:] @ f[2:] / bn if bn else 0.0
            extra = self.fraction * ordered(an, bn, a, b, ca, cb)
            correction = outgoing * np.array(
                [extra / a, extra / a, -extra / b, -extra / b]
            )
            rate[self.cells99] += correction
            self.maximum = max(
                self.maximum, abs(correction.sum()) / max(abs(extra), 1.0)
            )
            self.minimum = min(
                self.minimum, mixed[self.index] + min(extra / a, -extra / b)
            )
            self.flux[:4] += dt * np.array(
                [extra, abs(extra), outgoing[2], -extra * outgoing[2] / b]
            )
        if self.old is not None:
            self.old.ports = self.ports
            self.old.route(rate, flow, total, face, mixed, dt)


def run(case):
    from transport_trials import load, qd, receipt, setup, stations, water_check

    assert cuts() == json.loads((HERE / "arms.json").read_bytes())
    results = {}
    for arm, fraction in ARMS.items():
        state = load(case)
        water, src, g, issue, last, tr, clock, given, held, *_ = state
        water_check(water, receipt(case))
        setup(case, "river", state, False)
        obs = stations("river", case, g, given, held)
        watch = Junction(tr, g, fraction)
        minimum = np.inf

        def guard(i, tr, *args):
            nonlocal minimum
            minimum = min(minimum, float(tr.c.min()))
            assert minimum >= 0 and np.isfinite(tr.c).all()

        rr, y, _, check = qd.run(
            water, src, g, issue, last, obs, every=3, start=tr, tally=guard
        )
        water_check(water, receipt(case))
        residual = abs(check["unaccounted"]) / check["mass_start"]
        assert residual < 1.0e-6 and watch.maximum < 1.0e-12 and watch.minimum >= 0
        results[arm] = y
        results[arm + "_diagnostics"] = np.array(
            [minimum, watch.minimum, watch.maximum, residual]
        )
        results[arm + "_flux"] = np.array(watch.data)
        with np.load(HERE / (case + "-river.npz")) as f:
            if not fraction:
                np.testing.assert_array_equal(y, f["control"])
            print(case, arm, residual, abs(y - f["control"]).max(), watch.minimum)
        results["t"] = clock[rr]
    np.savez_compressed(HERE / (case + "-stagger.npz"), **results)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "run":
    run(sys.argv[2])


def report():
    from check_forks import BANDS, BASE, mean_component, scores

    out = {}
    for c in CASES:
        with np.load(BASE / (c + "-river.npz")) as f:
            a = {k: f[k] for k in ("t", "actual", "baselines")}
        with np.load(HERE / (c + "-river.npz")) as f:
            a["control"] = f["control"]
            original = f["log_control"][:, 9]
        with np.load(HERE / (c + "-stagger.npz")) as f:
            np.testing.assert_array_equal(a["t"], f["t"])
            np.testing.assert_array_equal(a["control"], f["neutral"])
            a.update(dict(f))
        trace = {}
        for arm in ARMS:
            m, x, d, r = a[arm + "_diagnostics"]
            assert m >= 0 and x >= 0 and d < 1.0e-12 and r < 1.0e-6
            log = a[arm + "_flux"]
            assert np.isfinite(a[arm]).all() and np.isfinite(log).all()
            delta = log[:, 4] - original
            trace[arm] = {
                "minimum": m,
                "min_exit": x,
                "exchange_residual": d,
                "budget": r,
                "node97_mean_change": delta.mean(),
                "node97_peak_change": abs(delta).max(),
                "redistributed_ec_m3": log[:, 1].sum(),
                "toward_115_change": log[:, 3].sum(),
                "bacon": mean_component(a[arm][:, 2] - a["actual"][:, 2]),
            }
        names = json.loads((BASE / (c + "-river.json")).read_bytes())["runs"][
            "control"
        ]["stations"]
        age = np.arange(1, len(a["t"]) + 1) * 0.25
        rows = {
            name: {
                f"{i}-{j}": scores(["control", *ARMS], a, k, (age > i) & (age <= j))
                for i, j in BANDS
            }
            for k, name in enumerate(names)
        }
        out[c] = {"stations": names, "bands": rows, "change": trace}
    return out


if __name__ == "__main__" and "run" not in sys.argv:
    from check_forks import write

    write(HERE / "stagger.json", report(), "--check" in sys.argv)
