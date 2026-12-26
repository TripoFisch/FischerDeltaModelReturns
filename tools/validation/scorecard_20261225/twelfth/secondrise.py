"""Check ebb recovery and post-peak salinity."""

import sys
from unittest.mock import patch

import ebb
import flushing
import numpy as np
import recovery
from support import save

from period12 import OLD, source


def closure(block, dt, region, incident, method, diag, sections, controls, memory):
    a = np.array(block.areas())
    s = np.array(block.salinities())[region]
    z = np.array(block.levels())[region]
    owner, faces, count = incident
    u = np.array(block.velocities())[faces]
    weights = a[owner] / np.maximum(a[owner].sum(1, keepdims=True), 1e-12)
    mean = (weights * u).sum(1)
    energy = (weights * u**2).sum(1)

    def rms(square):
        return np.sqrt(np.bincount(owner, square, minlength=len(count)) / count)[region]

    variance = (weights * (u - mean[:, None]) ** 2).sum(1)
    ebb = (np.bincount(owner, mean, minlength=len(count)) / count)[region] < 0
    bulk = rms(mean**2)
    kinetic = rms(energy)
    shear = rms(energy + variance)
    assert "counterflow" in method and "width" in method
    a = a[region]
    h = np.maximum(0.1, z[:, :-1] - z[:, 1:])
    total = (a * s).sum(1)
    g = 0.00076 * 9.81
    height = h.sum(1)
    diag["max_hidden_speed"] = max(
        diag.get("max_hidden_speed", 0), float(np.max(kinetic - bulk))
    )

    def signed(layer):
        return (np.bincount(owner, u[:, layer], minlength=len(count)) / count)[region]

    top, mid, bed = [signed(i) for i in range(3)]
    opposed = (top < 0) & (bed > 0)
    share = np.where(opposed, 0.0, 1.0)
    if "middle" in controls:
        share = np.where(opposed & (mid > 0), 0.0, 1.0)
    if "slope" in controls:
        share = np.where(
            opposed, np.clip(-mid / np.maximum(-top, 1.0e-6), 0.0, 1.0), 1.0
        )
    if "residual" in controls:
        share = np.where(opposed & ebb, bulk / np.maximum(shear, 1.0e-6), share)
    if "gradient" in controls:
        # Full-depth bulk Richardson number for breakdown of the two-way flow.
        rich = (
            g
            * np.maximum(0, s[:, 2] - s[:, 0])
            * height
            / np.maximum((bed - top) ** 2, 1.0e-10)
        )
        share = np.where(opposed, np.clip(1 - rich / 0.25, 0.0, 1.0), 1.0)
    if "mobile" in controls:
        reversible = np.bincount(
            owner, (u[:, 0] < 0) & (u[:, 2] > 0), minlength=len(count)
        )
        share = 1 - (reversible / count)[region]
    if "transport" in controls:
        share = np.where(
            opposed,
            np.clip(-mid * a[:, 1] / np.maximum(bed * a[:, 2], 1.0e-6), 0.0, 1.0),
            1.0,
        )
    if "soft" in controls:
        share = np.where(opposed, 0.5 * share, share)
    speed2 = np.column_stack(((share * shear) ** 2, shear**2))
    if controls & {"memory", "decay", "inertia"}:
        # Decay the turbulent energy proxy over a local eddy turnover time.
        tau = height / (0.05 * np.maximum(0.05, shear))
        if "inertia" in controls:
            tau *= 2
        old = memory.get("v", speed2)
        residual = (old - speed2) * np.exp(-dt / tau[:, None])
        if "decay" in controls:
            residual = np.maximum(0, residual)
        speed2 = speed2 + residual
        memory["v"] = speed2
    for i, j in ((1, 2), (0, 1)):
        speed = np.sqrt(speed2[:, i])
        jump = g * np.maximum(0, s[:, j] - s[:, i])
        d = 0.5 * (h[:, i] + h[:, j])
        ri = jump * d / (speed**2 + 0.01)
        if i == 0:
            ri = np.maximum(
                ri, g * np.maximum(0, s[:, 2] - s[:, 0]) * height / (speed**2 + 0.01)
            )
        kz = 0.067 * 0.05 * speed * height / (1 + 5 * ri) ** 2
        factor = 1 / h[:, i] + 1 / h[:, j]
        if "width" in method:
            contact = np.array(
                [np.interp(z[k, j], sec[0], sec[1]) for k, sec in enumerate(sections)]
            )
            factor = contact * (
                1 / np.maximum(a[:, i], 1e-9) + 1 / np.maximum(a[:, j], 1e-9)
            )
        rate = dt * kz / d * factor
        frac = -np.expm1(-rate)
        dm = (s[:, j] - s[:, i]) * frac / np.maximum(a[:, i] + a[:, j], 1e-12)
        s[:, i] += dm * a[:, j]
        s[:, j] -= dm * a[:, i]
    err = np.abs((a * s).sum(1) - total) / np.maximum(total, 1.0)
    diag["mixing_error"] = max(diag["mixing_error"], float(err.max()))
    assert diag["mixing_error"] < 1.0e-10
    for k in range(len(a)):
        block.set_cell(region.start + k, a[k].tolist(), s[k].tolist())
    flushing.ORIGINAL(block, None, dt, convect=True, region=region)


def grid(controls, prior, flags):
    step = prior(flags)

    def adapt(block, target, dt, **kw):
        if target is None:
            return step(block, target, dt, **kw)
        target = target.copy()
        start = 9 if "shoal" in controls else 18
        stop = 18 if "shoal" in controls else 29
        if "sill" in controls:
            stop = 20
        if "throat" in controls:
            start, stop = 20, 22
        if "west" in controls:
            stop = 22
        if "bridge" in controls:
            start, stop = 22, 25
        if "east" in controls:
            start = 25
        if "strait" in controls:
            stop = 25
        u = np.asarray(block.flows())[start : stop + 1]
        q = (u[:-1] + u[1:]) * 0.5
        reverse = (q[:, 0] < 0) & (q[:, 2] > 0)
        ebb = q.sum(1) < 0
        if "pulse" in controls:
            permit = (q[:, 1] > 0) & (q[:, 0] < 0)
        elif "coast" in controls:
            permit = (~ebb) & (q[:, 0] < 0)
        elif "both" in controls:
            permit = (q[:, 1] > 0) & (q[:, 2] > 0)
        elif "net" in controls:
            permit = ebb
        elif "return" in controls:
            permit = reverse & ebb
        elif "drain" in controls:
            permit = q[:, 1] < 0
        elif "flood" in controls:
            permit = (q[:, 0] > 0) & (q[:, 2] > 0)
        elif "push" in controls:
            permit = ~ebb
        elif "all" in controls:
            permit = np.ones(stop - start)
        else:
            permit = reverse
        part = 0.5 if "half" in controls else 0.75 if "most" in controls else 1.0
        r = target[start:stop]
        area = np.asarray(block.areas())[start:stop]
        mobile = np.column_stack((area[:, 1:].sum(1), area[:, 2]))
        d = mobile - r
        if "thin" in controls:
            d = np.minimum(d, 0)
        if "grow" in controls:
            d = np.maximum(d, 0)
        if "bottom" in controls:
            d[:, 0] = 0.0
        if "upper" in controls:
            d[:, 1] = 0.0
        r += d * (part * permit[:, None])
        r[:, 0] = np.maximum(r[:, 0], r[:, 1])
        return step(block, target, dt, **kw)

    return adapt


def run(p, method):
    controls = set(method.split("-"))
    memory = {}

    def mix(*args):
        closure(*args, controls, memory)

    prior = recovery.layer_grid
    base = "span-counterflow-shift"
    for name in sorted(
        controls
        & {
            "shorter",
            "shelter",
            "friction",
            "fine",
            "drag",
            "deep",
            "shallow",
            "wide",
            "exchange",
            "rough",
            "margin",
            "local",
            "interface",
            "bed",
        }
    ):
        base += "-" + name
    with (
        patch.object(
            recovery,
            "layer_grid",
            lambda flags: (
                grid(controls, prior, flags) if "grid" in controls else prior(flags)
            ),
        ),
        patch.object(recovery, "source", source),
        patch.object(
            ebb, "closure", ebb.closure if method in ("base", "current") else mix
        ),
    ):
        r = recovery.run(p, "base" if method == "base" else base)
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["bay"]:
        r = run(p, method)
        print(method, p, [round(v["rmse"]) for v in r["all"].values()], flush=True)
        save(f"bay_{method}_{p}", r)
