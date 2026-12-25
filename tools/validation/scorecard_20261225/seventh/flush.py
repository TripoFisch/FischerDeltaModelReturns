"""Transport and energy diagnostics on the unchanged 18-branch Bay network."""

import sys
from contextlib import nullcontext
from unittest.mock import patch

import bay_data
import benicia
import fresh
import numpy as np
import rebound
import vertical
from support import save, utc
from traces import pack


def speed2(block, incident, mode, dt, state):
    # Average squared speeds over the faces touching each cross-section.
    a = np.asarray(block.areas())
    z = np.asarray(block.levels())
    owner, face, count = incident
    u = np.asarray(block.velocities())[face]
    w = a[owner] / np.maximum(a[owner].sum(1, keepdims=True), 1e-12)

    def mean(x):
        return np.bincount(owner, x, minlength=len(a)) / count

    e = mean((w * u**2).sum(1))
    depth = np.maximum(0.1, z[:, 0] - z[:, -1])
    if mode in ("memory", "drag_memory", "moving_memory"):
        # One water-column turnover at the local friction speed. Keep the
        # production history across slack. No change under steady current.
        previous = state.get("e", e)
        dtau = dt * 0.05 * np.sqrt(np.maximum(previous, e)) / depth
        state["e"] = e + (previous - e) * np.exp(-dtau)
        return state["e"]
    if mode.endswith("counter"):
        return e + mean((w * (u - (w * u).sum(1, keepdims=True)) ** 2).sum(1))
    return e


def mixing_faces(block, e):
    # Adapter for the mixing-only update from the sixth review. It takes
    # the RMS of the incident faces, so one effective speed per cell
    # supplies the requested variance exactly. No momentum is overwritten.
    class Faces:
        def __getattr__(self, k):
            return getattr(block, k)

        def velocities(self):
            return np.repeat(np.sqrt(e)[:, None], 3, axis=1)

    ids = np.arange(len(e))
    return Faces(), (ids, ids, np.ones(len(e)))


def run(p, mode, other=None):
    allowed = (
        "energy",
        "memory",
        "moving",
        "moving_memory",
        "drag_memory",
        "counter",
        "drag_counter",
        "drag",
        "geometry",
        "straight",
        "smooth",
        "smooth_counter",
        "straight_counter",
        "geometry_counter",
    )
    assert mode in allowed
    import strait

    b = benicia.inputs()
    corridor = b.build_corridor_with_carquinez_trench

    def surveyed(trench):
        cells, faces, beds, widths, shoals = corridor(trench)
        shape = mode.removesuffix("_counter")
        if trench and shape in ("geometry", "straight", "smooth"):
            v = np.diff(strait.LINE, axis=0) * strait.SCALE
            if shape == "smooth":
                v = np.pad(v, ((1, 1), (0, 0)), mode="edge")
                v = (v[:-2] + 2 * v[1:-1] + v[2:]) / 4
            for i, (x, y) in enumerate(v, 18):
                angle = 75.0 if shape == "straight" else np.degrees(np.arctan2(x, y))
                face = faces[i]
                faces[i] = (*face[:3], float(angle), *face[4:])
        return cells, faces, beds, widths, shoals

    old = bay_data.score
    configure = benicia.Trial.configure
    closure = rebound.closure
    remap = vertical.overlap
    state = {}
    history = []
    results = {}

    def stirring(block, dt, region, incident, method, diag, sections):
        s = np.array(block.salinities())
        u = np.array(block.velocities())
        lv = np.array(block.levels())
        e = speed2(block, incident, mode, dt, state)
        history.append(
            [
                lv[23, 0],
                lv[28, 0],
                u[23, 2],
                u[24, 2],
                s[22, 2],
                s[23, 2],
                s[24, 2],
                np.sqrt(e[23]),
            ]
        )
        if mode in ("drag", "energy", "moving", "geometry", "straight", "smooth"):
            return closure(block, dt, region, incident, method, diag, sections)
        # Use per-cell energy in the same conservative interface exchange.
        view, index = mixing_faces(block, e)
        closure(view, dt, region, index, method, diag, sections)

    def target(a, s, base):
        if "moving" in mode:
            total = a.sum(1)
            ref = state.setdefault("reference", total)
            base = base * (total / ref)[:, None]
        return remap(a, s, base)

    def measure(p, data):
        if p == "flood":
            obs = bay_data.observations(p)
            results["trace"] = {
                k: pack(obs[-480:, i], data[-480:, i])
                for i, k in enumerate(("upper", "lower"))
            }
            results["trace"].update(first=utc(bay_data.clock(p)[-480]), interval=900)
        return old(p, data)

    def configure_block(self, b):
        configure(self, b)
        if mode.startswith("drag") or mode.removesuffix("_counter") in (
            "geometry",
            "straight",
            "smooth",
        ):
            b.set_geometry_form_drag(True)

    source = (
        other
        if other is not None
        else (fresh.using("bay") if p in fresh.BAY else nullcontext())
    )
    with (
        source,
        patch.object(b, "build_corridor_with_carquinez_trench", surveyed),
        patch.object(rebound, "closure", stirring),
        patch.object(vertical, "overlap", target),
        patch.object(bay_data, "score", measure),
        patch.object(benicia.Trial, "configure", configure_block),
    ):
        result = rebound.run(p, "energy")
    assert len(history) == 1728
    if p == "flood":
        h = np.array(history)[-480:]
        results["tidal"] = {
            k: h[:, i]
            for i, k in enumerate(
                (
                    "bridge_m",
                    "port_m",
                    "west_ms",
                    "east_ms",
                    "west_psu",
                    "bridge_psu",
                    "east_psu",
                    "mixing_ms",
                )
            )
        }
    return {**result, **results}


def report(p, mode, r):
    print(
        mode,
        p,
        [round(x["rmse"]) for x in r["all"].values()],
        [round(x["rmse"]) for x in r["last5"].values()],
        round(r.get("last_day", {}).get("lower", {}).get("modeled", 0)),
        flush=True,
    )
    save("bay_" + mode + "_" + p, r)


if __name__ == "__main__":
    for p in sys.argv[2:]:
        report(p, sys.argv[1], run(p, sys.argv[1]))
