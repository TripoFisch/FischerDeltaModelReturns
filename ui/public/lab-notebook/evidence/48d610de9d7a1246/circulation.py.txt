"""Solve the rigid water loop, then transport labeled water through its finite passages."""

import itertools
import json
import sys
from pathlib import Path

import numpy as np
from perimeter import NAMES, ROOT
from replay import DATES, digest

SITES = ("264", "265", "268", "pool", "other", "balance", "initial")
PORT = np.array([1, 2, 3, 0, 0, 0])
FROM = np.array([0, 1, 2, 3])
TO = np.array([1, 2, 0, 0])
DT = 300.0
MODES = ("inertia", "steady", "closed", "narrow", "fine", "instant")


def archive(src, day):
    if day not in DATES:
        raise ValueError("Unknown run")
    ref = json.loads(
        (ROOT.parent / "delta_franks_arms_20261230/node216.json").read_bytes()
    )[day]["control"]
    for ext in ("-7.json", "-7.npz"):
        if digest(src / (day + ext)) != ref[ext]:
            raise ValueError("Archive changed")
    with np.load(src / (day + "-216.npz")) as data:
        assert np.all(np.diff(data["t"]) == DT)
        mouth = data["mouth"]
        totals = mouth[:, :, :4].sum(axis=0)
        for i, n in enumerate(SITES[:5]):
            for j, k in enumerate(("in_m3", "out_m3", "in_kg", "out_kg")):
                np.testing.assert_allclose(
                    totals[i, j], ref["port"][n][k], rtol=1.0e-10, atol=1.0e-8
                )
        src = mouth[:, :, 0] / DT
        dst = mouth[:, :, 1] / DT
        gap = dst.sum(axis=1) - src.sum(axis=1)
        assert np.max(abs(gap)) < 2.5e-5
        return (
            np.column_stack((src, gap.clip(0))),
            np.column_stack((dst, (-gap).clip(0))),
            data["t"],
        )


def currents(net, geom, mode):
    """Signed flows around A->B->C->A and the serial D->A entrance."""
    if mode not in MODES:
        raise ValueError("Unknown configuration")
    momentum = np.array([geom[n]["inertia"] for n in NAMES])
    drag = np.array([geom[n]["friction"] for n in NAMES])
    f = net[:, 0]
    g = net[:, 1]
    offset = np.column_stack((np.zeros_like(f), f, f + g))
    q = np.zeros_like(offset)
    for t, z in enumerate(offset):
        if mode == "closed":
            q[t] = z - z[1]
            continue
        m = momentum[:3] / DT if t and mode != "steady" else np.zeros(3)
        prior = q[t - 1] if t else np.zeros(3)
        x = -np.mean(z)
        for _ in range(40):
            flow = x + z
            e = np.sum(m * (flow - prior) + drag[:3] * abs(flow) * flow)
            if abs(e) < 1.0e-13:
                break
            x -= e / np.sum(m + 2 * drag[:3] * abs(flow))
        else:
            raise ValueError("Inertia failed to converge")
        q[t] = x + z
    q = np.column_stack((q, net[:, 2]))
    force = drag * abs(q) * q
    if mode != "steady":
        force[1:] += np.diff(q, axis=0) * momentum / DT
    peak = float(np.max(abs(force[:, :3].sum(axis=1))))
    if mode != "closed" and peak > 1.0e-9:
        raise ValueError("Residual head")
    residual = np.zeros((len(net), 4))
    for i, p in enumerate(PORT):
        residual[:, p] += net[:, i]
    for k, (u, v) in enumerate(zip(FROM, TO, strict=True)):
        residual[:, u] -= q[:, k]
        residual[:, v] += q[:, k]
    assert np.max(abs(residual)) < 1.0e-8
    return q, force, float(np.max(abs(residual)))


def dye(q, inflow, outflow, volume, count):
    """Backward Euler on finite mixed cells with algebraic junctions."""
    n = 4 + 4 * count
    vol = np.repeat(volume / count, count) if count else np.zeros(0)
    rhs = np.zeros((n, 7))
    state = np.zeros_like(rhs)
    state[:, -1] = 1.0
    initial = vol @ state[4:]
    out = np.empty((len(q), 6, 7))
    worst = 0.0
    lo = 1.0
    unit = 0.0
    for t, rates in enumerate(q):
        a = np.diag(np.r_[np.zeros(4), vol / DT])
        rhs.fill(0.0)
        rhs[4:] = state[4:] * (vol[:, None] / DT)
        for m, p in enumerate(PORT):
            a[p, p] += outflow[t, m]
            rhs[p, m] += inflow[t, m]
        for i, (u, v) in enumerate(zip(FROM, TO, strict=True)):
            row = [u, *range(4 + i * count, 4 + (i + 1) * count), v]
            flow = rates[i]
            if flow < 0:
                row.reverse()
            for start, stop in itertools.pairwise(row):
                a[start, start] += abs(flow)
                a[stop, start] -= abs(flow)
        for j in range(4):
            if a[j, j] < 1e-10:
                assert np.max(abs(a[j])) < 1.0e-8
                a[j, j] = 1.0
                rhs[j] = state[j]
        before = vol @ state[4:]
        state = np.linalg.solve(a, rhs)
        out[t] = state[PORT]
        mass = vol @ state[4:]
        budget = mass - before + DT * (outflow[t] @ out[t] - np.r_[inflow[t], 0.0])
        worst = max(worst, float(np.max(abs(budget))))
        unit = max(unit, float(np.max(abs(state.sum(axis=1) - 1))))
        lo = min(lo, float(state.min()))
    supply = np.r_[inflow.sum(axis=0), 0.0] * DT
    delivered = np.einsum("ti,tij->ij", outflow, out) * DT
    error = float(
        np.max(abs(initial + supply - delivered.sum(axis=0) - mass))
        / max(1.0, supply.sum())
    )
    assert lo >= -1.0e-9 and error < 1.0e-7 and unit < 1.0e-7, (lo, error, unit)
    return out, {
        "start_m3": initial.tolist(),
        "end_m3": mass.tolist(),
        "incoming_m3": supply.tolist(),
        "delivered_m3": delivered.tolist(),
        "peak_residual_m3": worst,
        "relative_error": error,
        "max_unit_error": unit,
        "minimum": lo,
    }


def run(src, folder, day):
    geo = json.loads((ROOT / "geometry.json").read_bytes())
    inflow, outflow, times = archive(src, day)
    net = inflow - outflow
    summary = {}
    for mode in MODES:
        geom = geo["20" if mode == "narrow" else "40"]
        v = np.array([geom[n]["volume_m3"] for n in NAMES])
        q, force, res = currents(net, geom, mode)
        if mode == "steady":
            steady = q
        if mode == "inertia":
            unsteady = q
        count = 4 if mode == "fine" else (0 if mode == "instant" else 1)
        tags, ledger = dye(q, inflow, outflow, v, count)
        stats = {}
        for i, n in enumerate(NAMES):
            speed = abs(q[:, i]) / min(geom[n]["area_m2"])
            stats[n] = {
                "forward_m3": float(q[:, i].clip(0).sum() * DT),
                "reverse_m3": float((-q[:, i]).clip(0).sum() * DT),
                "peak_speed_m_s": float(speed.max()),
                "peak_head_m": float(abs(force[:, i]).max()),
                "p95_abs_head_m": float(np.percentile(abs(force[:, i]), 95)),
            }
        share = ledger["delivered_m3"][0]
        record = summary[mode] = {
            "geometry_half_width_m": 20 if mode == "narrow" else 40,
            "cells_per_path": count,
            "water_residual_m3_s": res,
            "max_head_residual_m": float(abs(force[:, :3].sum(axis=1)).max())
            if mode != "closed"
            else None,
            "flow": stats,
            "tracer": ledger,
            "toward264": (np.array(share) / sum(share)).tolist(),
            "sources": SITES,
        }
        if mode == "steady":
            record["opposite_s"] = (DT * np.sum(steady * unsteady < 0, axis=0)).tolist()
        print(
            day,
            mode,
            "toward264",
            np.round(record["toward264"], 4),
            "mass",
            ledger["relative_error"],
            flush=True,
        )
        np.savez(
            folder / (day + "-" + mode + ".npz"), time=times, tags=tags, net=net, q=q
        )
    (folder / (day + "-water.json")).write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
