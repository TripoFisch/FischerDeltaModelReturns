"""Benicia seasons with a common score clock and archived freshwater forcing."""

import sys
from unittest.mock import patch

import bay_data
import benicia
import ebb
import flushing
import numpy as np
import rebound
from support import save, utc
from traces import pack

from windows import OLD, source


def run(p, method, *, buoyancy=None, stirring_share=None):
    b = benicia.inputs()
    orig = b.run_coupled_hydraulics
    score = bay_data.score
    native = b.fdmr_py.Layered
    flags = method.split("-")
    info = {}

    def capture(k, m):
        y = bay_data.observations(k)
        info["daily"] = [
            (
                np.nanmean(y[i : i + 96], axis=0).tolist()
                if np.all(np.isfinite(y[i : i + 96]).any(0))
                else [None, None]
            )
            + np.mean(m[i : i + 96], axis=0).tolist()
            for i in range(0, len(m), 96)
        ]
        if method == "current" or "trace" in sys.argv:
            info["series"] = {
                s: pack(y[384:, i], m[384:, i])
                for i, s in enumerate(("upper", "lower"))
            }
            info["series"].update(first=utc(bay_data.clock(k)[384]), interval=900)
        return score(k, m)

    def build(cells, faces, *args, **kw):
        if "narrow" in flags:
            kw["dispersion"] = 160.0
        if "bed" in flags:
            kw["manning"] = 0.025
        if "stress" in flags:
            kw["interfacial"] *= 2
        if "shear" in flags:
            kw["interfacial"] *= 0.5
        if "steep" in flags:
            kw["dispersion"] = 80.0
        return native(cells, faces, *args, **kw)

    def hydraulics(*args, **kw):
        result = orig(*args, **kw)
        info["flow"] = {
            k: np.asarray(result[k]).reshape(-1, 96).mean(1).tolist()
            for k in ("q_sac", "q_sjr", "qr_sv3", "qj_sv3")
        }
        return result

    old = rebound.closure
    previous = ebb.closure
    limited = flushing.stirring
    model = b.c28.build_full_18branch_delta_sv
    from collections import deque

    tide = deque(maxlen=100)
    fractions = []
    fresh = []

    def forcing(dt, z, q1, q2, exports, *args, **kw):
        fresh.extend(np.maximum(q1 + q2 - exports, 0.0))
        return model(dt, z, q1, q2, exports, *args, **kw)

    budget = {"budget", "ratio", "gate", "average", "pulse", "shelf"}

    def extra(block, dt, incident, diag):
        reach = slice(9 if "free" in flags else 0, 18)
        if set(flags) & budget:
            a = np.array(block.areas())
            z = np.array(block.levels())
            owner, face, count = incident
            u = np.array(block.velocities())[face]
            un = (a[owner] * u).sum(1) / np.maximum(a[owner].sum(1), 1e-12)
            cube = (np.bincount(owner, np.abs(un) ** 3, minlength=len(count)) / count)[
                reach
            ]
            width = a[reach].sum(1) / (z[reach, 0] - z[reach, -1])
            k = len(fractions)
            tide.append(width * cube)
            watts = np.mean(tide, axis=0)
            cost = (
                np.mean(fresh[max(0, k - 99) : k + 1]) * 9.81 * 0.00076 * (31.6 - 0.14)
            )
            if buoyancy is not None:
                cost = buoyancy(k, fresh, cost, width, cube, block, reach, incident)
            ri = cost / np.maximum(watts, 1e-10)
            if "average" in flags or "shelf" in flags:
                ri = np.full(len(cube), cost / max(watts.mean(), 1e-10))
            if "ratio" in flags:
                enable = 1 / (1 + ri)
            elif "gate" in flags or "shelf" in flags:
                enable = ri < 1
            elif "pulse" in flags:
                enable = np.maximum(0.0, 1.0 - cost / np.maximum(width * cube, 1e-10))
            else:
                enable = np.maximum(0.0, 1.0 - ri)
            if stirring_share is not None:
                enable = stirring_share(enable, cost, width, cube, watts)
            fractions.append(float(np.mean(enable)))
            old(block, dt * enable, reach, incident, "energy", diag, None)
        elif set(flags) & {
            "shoal",
            "bank",
            "stable",
            "front",
            "calm",
            "pinole",
            "pinch",
        }:
            slots = np.arange(reach.start, reach.stop)
            if "shoal" in flags:
                enable = np.isin(slots, [11, 15])
            elif "bank" in flags:
                enable = (abs(slots - 11) <= 1) | (abs(slots - 15) <= 1)
            elif "pinole" in flags:
                enable = slots <= 11
            elif "pinch" in flags:
                enable = slots >= 15
            else:
                a = np.array(block.areas())
                z = np.array(block.levels())
                s = np.array(block.salinities())
                owner, face, count = incident
                u = np.array(block.velocities())[face]
                e = (a[owner] * u**2).sum(1) / np.maximum(a[owner].sum(1), 1e-12)
                kinetic = np.bincount(owner, e, minlength=len(count)) / count
                gh = (
                    9.81
                    * 0.00076
                    * np.maximum(s[:, 2] - s[:, 0], 0.0)
                    * (z[:, 0] - z[:, -1])
                )
                if "stable" in flags:
                    enable = (kinetic > 4 * gh)[reach]
                elif "front" in flags:
                    enable = (kinetic > gh)[reach]
                else:
                    enable = (kinetic / (kinetic + 4 * gh + 1.0e-12))[reach]
            old(block, dt * enable, reach, incident, "energy", diag, None)
        elif "power" in flags:
            limited(block, dt, reach, incident, "power", diag)
        elif "floor" in flags or "critical" in flags:
            flushing.ORIGINAL(
                block,
                None,
                dt,
                region=reach,
                incident=incident,
                convect=True,
                diffusion=True,
                bed_only="floor" in flags,
                critical="critical" in flags,
            )
        elif "tide" in flags or "out" in flags:
            # Test phase-dependent extra mixing in the approach only.
            owner, face, count = incident
            flow = np.array(block.flows())[face].sum(1)
            seaward = (np.bincount(owner, flow, minlength=len(count)) < 0)[reach]
            enable = seaward if "out" in flags else ~seaward
            old(block, dt * enable, reach, incident, "energy", diag, None)
        else:
            old(block, dt, reach, incident, "energy", diag, None)
        if "full" in flags:
            old(
                block, dt, slice(29, len(block.areas())), incident, "energy", diag, None
            )

    def alternative(block, dt, region, incident, mode, diag, sections):
        extra(block, dt, incident, diag)
        previous(block, dt, region, incident, mode, diag, sections)

    def closure(block, dt, region, incident, kind, diag, sections):
        if set(flags) & budget or set(flags) & {
            "shoal",
            "bank",
            "stable",
            "front",
            "calm",
            "pinole",
            "pinch",
            "power",
            "floor",
            "critical",
            "out",
            "tide",
        }:
            extra(block, dt, incident, diag)
            return old(block, dt, region, incident, kind, diag, sections)
        if "ocean" in flags or "full" in flags:
            region = slice(0, region.stop)
        if "river" in flags or "full" in flags:
            region = slice(region.start, len(block.areas()))
        if "free" in flags:
            region = slice(9, region.stop)
        old(block, dt, region, incident, kind, diag, sections)

    if "strait" in flags:
        selected = method
    else:
        selected = "base" if method == "base" else "energy"
    with (
        patch.object(b.c28, "build_full_18branch_delta_sv", forcing),
        patch.object(ebb, "closure", alternative),
        patch.object(rebound, "closure", closure),
        patch.object(ebb, "source", source),
        patch.object(b, "run_coupled_hydraulics", hydraulics),
        patch.object(bay_data, "score", capture),
        patch.object(b.fdmr_py, "Layered", build),
    ):
        r = ebb.run(p, selected)
    if fractions:
        info["mixing_share"] = np.array(fractions).reshape(18, 96).mean(1).tolist()
    return dict(r, **info, trial=method)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["bay"]:
        r = run(p, method)
        print(method, p, [round(x["rmse"]) for x in r["all"].values()], flush=True)
        save(f"bay_{method}_{p}", r)
