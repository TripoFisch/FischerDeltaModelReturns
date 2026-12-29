"""Test an additional harmonic expansion loss at measured narrow sections."""

import sys
from copy import copy
from pathlib import Path
from unittest.mock import patch

import numpy as np

from communication import DT, fields
from decisions import PANELS, evaluate
from original import GRIDS, PERIODS, WORK, H, digest, frozen, mesh, physical, read
from peaks import solve
from reduced import History

h = mesh.harmonic
LABEL = "throats"


def constriction(area, left, right):
    return np.maximum(0.0, 1.0 - area / np.minimum(left, right)) ** 2


def hypothesis():
    # Both sides must be wider than the throat.
    a = np.array([3.0, 6.0, 5.0, 2.0])
    b = np.array([4.0, 6.0, 4.0, 4.0])
    c = np.array([6.0, 8.0, 3.0, 6.0])
    assert np.array_equal(constriction(a, b, c), np.array([1.0 / 16.0, 0.0, 0.0, 0.25]))
    assert np.array_equal(constriction(a, b, c), constriction(a, c, b))
    phase = np.arange(65536) * (2 * np.pi / 65536)
    u = 3.2 * np.cos(phase)
    exact = np.mean(abs(u) ** 3)
    linear = h.FACTOR * 3.2 * np.mean(u**2)
    assert abs(linear - exact) < 1.0e-9
    return {"exact": exact, "linear": linear}


def controls(dx):
    parent = fields("lag", dx)
    base = physical(dx)
    g = copy(parent.grid)
    g.hood = mesh.tangent(len(g.storage), g.a, g.b, g.north, g.area)
    with patch.object(h, "COEF", 1.0):
        eta, q, Q, steps, v, w = h.iterate(g, "pressure", "vector")
    assert max(v, w) < 1.0e-5
    budget = h.conservation(g, eta, q, Q)
    assert budget["admissible"]
    u = Q / g.area
    amplitude = np.maximum(h.SPEED_MIN, np.hypot(abs(u), abs(g.hood @ u)))
    old = h.GRAVITY * h.FACTOR * h.N**2 * amplitude / g.depth ** (4.0 / 3)
    difference = np.max(abs(old - base.drag))
    assert difference < 1.0e-10 and np.array_equal(base.drag, parent.drag)
    # Deep volume at NAP, averaged over the length of each block.
    section = parent.reference / dx
    left, right = section[g.a], section[g.b]
    K = constriction(g.area, left, right)
    added = h.FACTOR * abs(u) * K / (2 * dx)
    assert np.min(added) >= 0.0 and np.max(K) < 1.0
    dest = WORK / f"throats-{dx}.npz"
    assert not dest.exists()
    np.savez_compressed(
        dest, added=added, K=K, other_area=np.minimum(left, right), velocity=abs(u)
    )
    return {
        "file": dest.name,
        "sha256": digest(dest),
        "mass_power": budget,
        "iteration_count": steps,
        "max_bed_change": difference,
        "treated_fraction": np.mean(K > 0),
        "K_quantiles": np.quantile(K, [0.5, 0.9, 0.99, 1]).tolist(),
        "rate_added_quantiles_s": np.quantile(added, [0.5, 0.9, 0.99, 1]).tolist(),
    }


def prepare():
    key = frozen("throats")
    assert not Path("throat-setup.json").exists()
    results = {dx: controls(dx) for dx in GRIDS}
    H.save("throat-setup", {"lock": key, "checks": hypothesis(), "grids": results})
    print({k: v["treated_fraction"] for k, v in results.items()})


def add_loss(dx):
    setup = read("throat-setup.json")
    assert setup["lock"] == frozen("throats")
    control = setup["grids"][str(dx)]
    src = WORK / control["file"]
    assert src.name == f"throats-{dx}.npz" and digest(src) == control["sha256"]
    with np.load(src, allow_pickle=False) as d:
        return dict(d)


class Expansion(History):
    def __init__(self, dx):
        f = fields("lag", dx)
        self.bed = f.drag.copy()
        self.extra = add_loss(dx)
        f.drag = self.bed + self.extra["added"]
        assert np.array_equal(physical(dx).drag, self.bed)
        super().__init__(f, DT)
        self.old_loss = 0.0
        self.new_loss = 0.0

    def advance(self, *args):
        result = super().advance(*args)
        q = result[1]
        g = self.fields.grid
        scale = 1000 * DT * g.dx * q * q / g.area
        self.old_loss += scale @ self.bed
        self.new_loss += scale @ self.extra["added"]
        return result

    def face(self, i):
        f = self.fields
        g = f.grid
        return {
            "face": int(i),
            "opening_m2": g.area[i],
            "bed_rate_s": self.bed[i],
            **{k: v[i] for k, v in self.extra.items()},
        }


def run():
    key = frozen("throats")
    parents = {}
    for dx in GRIDS:
        parents[dx] = {}
        for event in PERIODS:
            tag = f"throats-{event}-{dx}"
            assert not Path(tag + ".json").exists()
            old = read(f"lag-{event}-{dx}.json")
            assert old["identity"] == frozen("memory")
            model = Expansion(dx)
            try:
                _, report = solve(model, tag, event, DT)
                total = report["hydraulics"]["bed_dissipation_estimate_j"]
                assert model.new_loss > 0.0 and model.old_loss > 0.0
                assert np.isclose(total, model.old_loss + model.new_loss, rtol=1.0e-10)
                prev, now = (
                    v["probes"]["scored"]["extreme"]["face"] for v in (old, report)
                )
                detail = {
                    "added_j": model.new_loss,
                    "bed_j": model.old_loss,
                    "previous": model.face(prev),
                    "now": model.face(now),
                }
                report.update(expansion=detail, volume_model=model.fields.stats)
                by_site = {
                    panel: {
                        site: report["stations"][site][panel]["rmse"]
                        - old["stations"][site][panel]["rmse"]
                        for site in H.TARGETS
                    }
                    for panel in PANELS
                }
                worst = max(max(by_site[k].values()) for k in PANELS)
                parents[dx][event] = {
                    "passed": bool(worst <= 0.01),
                    "change_m": by_site,
                }
            except (AssertionError, FloatingPointError, RuntimeError, ValueError) as e:
                report = {"failure": type(e).__name__, "reason": str(e)[:340]}
                parents[dx][event] = {"passed": False}
            H.save(tag, {"identity": key, **report})
            print(
                tag,
                report.get("mean_rmse", {}).get("paired", report.get("reason")),
                report.get("probes", {}).get("scored", {}).get("peak_ms"),
                flush=True,
            )
    evaluate(LABEL)
    passed = read("decision-throats.json")["passed"] and all(
        x["passed"] for r in parents.values() for x in r.values()
    )
    H.save("compare-throats", {"passed": passed, "lag": parents})
    print("including parent", passed)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        assert arg in ("prepare", "run")
        (prepare if arg == "prepare" else run)()
