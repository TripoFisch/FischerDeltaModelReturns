"""Test deep salt recovery against the tenth replay."""

import sys
from unittest.mock import patch

import benicia
import flushing
import numpy as np
import retreat
from support import save

from period11 import OLD, source


def layer_grid(flags):
    original = flushing.ORIGINAL

    def transfer(block, target, dt, **kw):
        if target is not None:
            if flags & {
                "toe",
                "span",
                "over",
                "pinch",
                "skin",
                "sill",
                "slope",
                "full",
                "lip",
            }:
                start = (
                    9
                    if "span" in flags or "full" in flags
                    else 14
                    if "over" in flags
                    else 15
                    if "pinch" in flags
                    else 16
                    if "lip" in flags
                    else 9
                )
                stop = 18
                area = np.asarray(block.areas())[start:stop]

                control = np.copy(target)
                cut = control[start:stop]
                frac = (
                    0.1
                    if "skin" in flags
                    else 0.25
                    if "toe" in flags
                    else 0.5
                    if "sill" in flags
                    else 1
                )
                # Preserve the moving upper boundary over the shoals.
                if "thin" in flags:
                    frac = 0.75
                if "shallow" in flags:
                    frac = 0.9
                if "deep" in flags:
                    frac = 1.25
                if "margin" in flags:
                    frac = 1.5
                if flags & {"inward", "outward", "opposed", "mixed"}:
                    u = np.asarray(block.velocities())[start : stop + 1]
                    u = 0.5 * (u[:-1] + u[1:])
                    if "inward" in flags:
                        frac = frac * (u[:, 2] > 0)
                    if "outward" in flags:
                        frac = frac * (u[:, 2] < 0)
                    if "opposed" in flags:
                        frac = frac * ((u[:, 2] > 0) & (u[:, 0] < 0))
                    if "mixed" in flags:
                        frac = frac * (u[:, 0] * u[:, 2] >= 0)
                lo = np.maximum(area[:, 2], frac * cut[:, 1])
                hi = np.maximum(area[:, 1:].sum(1), lo)
                if "full" not in flags:
                    cut[:, 1] = lo
                    cut[:, 0] = hi
                original(block, control, dt, region=slice(start, stop))
            if flags & {"loose", "flex", "half", "hold", "lower", "upper"}:
                area = np.asarray(block.areas())[18:29]
                mobile = np.column_stack((area[:, 1:].sum(1), area[:, 2]))
                target = target.copy()
                share = 0.5 if "half" in flags else 0.75 if "loose" in flags else 1.0
                ref = target[18:29]
                delta = (mobile - ref) * share
                if "lower" in flags:
                    delta[:, 0] = 0
                if "upper" in flags:
                    delta[:, 1] = 0
                if "hold" in flags:
                    delta = np.maximum(0, delta)
                if "flex" in flags:
                    delta = np.minimum(0, delta)
                ref[:] += delta
        return original(block, target, dt, **kw)

    return transfer


def run(p, method):
    flags = set(method.split("-"))
    b = benicia.inputs()
    native = b.fdmr_py.Layered

    def build(*a, **kw):
        if "shorter" in flags:
            kw["dispersion"] = 240.0
        if "local" in flags:
            kw["dispersion"] = 160.0
        if "wide" in flags:
            kw["dispersion"] = 400.0
        if "drag" in flags:
            kw["manning"] = 0.023
        if "friction" in flags:
            kw["interfacial"] *= 1.5
        if "rough" in flags:
            kw["manning"] = 0.022
        if "fine" in flags:
            kw["manning"] = 0.0215
        if "shelter" in flags:
            kw["dispersion"] = 280.0
        if "exchange" in flags:
            kw["exchange"] *= 1.5
        return native(*a, **kw)

    def initial(self, sac, sjr):
        q = float(np.mean(sac + sjr)) - 145.0
        ref = 450.0 if "blend" in flags else 300.0 if "drain" in flags else 600.0
        if "shift" in flags:
            return 40.5
        if "retreat" in flags:
            return 36.5
        if "spring" in flags:
            return 32.5
        return 46.5 * (ref / max(q, ref)) ** (1 / 5 if "fifth" in flags else 1 / 7)

    from contextlib import nullcontext

    start = (
        patch.object(benicia.Trial, "initial_intrusion", initial, create=True)
        if flags & {"blend", "drain", "fifth", "shift", "retreat", "spring"}
        else nullcontext()
    )
    prev = "-".join(
        ["smoothed" if "smoothed" in flags else "tides"]
        + sorted(
            flags
            & {
                "init",
                "gate",
                "speed",
                "ocean",
                "shallow",
                "extreme",
                "robust",
                "dry",
                "short",
                "bed",
                "interface",
                "cycle",
                "weekly",
                "energy",
                "square",
                "straining",
                "tidal",
                "reduced",
                "counterflow",
                "strain",
                "both",
            }
        )
    )
    old_budget = retreat.budget

    def budget(k, fresh, cost, width, cube, block, reach, incident, mode):
        estimate = old_budget(k, fresh, cost, width, cube, block, reach, incident, mode)
        if "density" in flags:
            sal = np.asarray(block.salinities())[reach]
            estimate = estimate * np.clip((sal[:, 2] - 0.14) / (31.6 - 0.14), 0, 1)
        return estimate

    with (
        start,
        patch.object(retreat, "budget", budget),
        patch.object(b.fdmr_py, "Layered", build),
        patch.object(flushing, "ORIGINAL", layer_grid(flags)),
        patch.object(retreat, "source", source),
    ):
        r = retreat.run(p, "base" if method == "base" else prev)
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["bay"]:
        r = run(p, method)
        print(method, p, [round(v["rmse"]) for v in r["all"].values()], flush=True)
        save(f"bay_{method}_{p}", r)
