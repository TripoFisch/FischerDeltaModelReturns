"""Velocity withheld at intervening quarter hours, on the original mesh only."""

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

from budgets import MODES
from hourly import port_flow
from subframe_data import WINDOW, N, case, mix, old, read, save, weights, write_private
from triangle_flux import Domain


def statistics(errors, domain, indices):
    v = errors[:, indices]
    area = domain.double[indices]
    weighted = float(
        np.sqrt((np.mean(v.astype(float) ** 2, axis=0) @ area) / area.sum())
    )
    return {
        "n": int(v.size),
        "max_ms": float(v.max()),
        "rms_ms": float(np.sqrt(np.mean(v.astype(float) ** 2))),
        "p99_ms": float(np.quantile(v, 0.99)),
        "area_rms_ms": weighted,
    }


def scores(errors, d):
    return {
        label: statistics(errors, d, ids)
        for label, ids in (
            ("domain", np.arange(d.size)),
            ("touching", d.opening),
            ("ring", d.incident),
            ("restored", d.new),
        )
    }


def assess(table):
    metric = {}
    for label, subject in table.items():
        if label in ("velocity", "transport"):
            continue
        checks = {}
        for region, values in subject.items():
            left, right = (table[k][region] for k in ("velocity", "transport"))
            checks[region] = {
                "rms": values["rms_ms"] < min(left["rms_ms"], right["rms_ms"]),
                "rms_weighted": values["area_rms_ms"]
                < min(left["area_rms_ms"], right["area_rms_ms"]),
                "tail": values["p99_ms"]
                <= min(left["p99_ms"], right["p99_ms"]) + 0.001,
                "peak": values["max_ms"]
                <= min(left["max_ms"], right["max_ms"]) + 0.001,
            }
        metric[label] = {
            "checks": checks,
            "all_velocity": all(all(q.values()) for q in checks.values()),
        }
    return metric


def compare(d, c, step, fields):
    z = d.z
    base, target, _fractions = weights(step)
    origin = np.searchsorted(c.rows, WINDOW)
    assert np.array_equal(c.rows[origin], WINDOW)
    normal = edge_normals(z, z.join.tolist())[:, 2:]
    level_basis = c.m[:, d.tri].mean(axis=2)
    ambient_basis = c.base[:, d.tri].mean(axis=2)

    def source(j):
        a = c.a[origin[j]]
        depth = d.hcell[None, :] + a @ level_basis
        ambient = np.einsum("ij,jnd->ind", a, ambient_basis)
        assert depth.min() >= 0.1
        return depth, ambient

    def forecast(j):
        return c.ref[origin[j]][:, d.tri].astype(float).mean(axis=2)

    def port(j):
        a = c.a[origin[j]]
        stage = z.depth[None, :] + a @ c.m
        air = np.einsum("ij,jnd->ind", a, c.base)
        return port_flow(z, normal, stage, air)

    # Only the kept endpoint solutions enter the forecasts. The analytical
    # weather and tide modes are available at all times by construction.
    depth, ambient = source(base)
    carrier = forecast(base)
    u = mix(carrier, step)
    h = mix(depth, step)
    f = mix(carrier * depth[:, :, None], step)
    pressure = mix((carrier - ambient) * depth[:, :, None], step)
    contacts = z.q[WINDOW]
    ambient_flow = port(np.arange(len(WINDOW)))
    q = contacts[target] - mix(contacts[base], step)
    delta = contacts - ambient_flow
    tide_q = delta[target] - mix(delta[base], step)
    budget = {}
    for mode, (basis, port_correction) in fields.items():
        calc = (
            ambient_flow[target] + mix(delta[base], step) + tide_q @ port_correction.T
        )
        budget[mode] = old.residual(calc, contacts[target])
    print("comparison", step, "hidden", len(target), "cells", d.size, flush=True)
    # Keep float32 norms for quantiles. Compute velocities and discrepancy
    # vectors in float64. Retain the time series of RMS and extremes.
    errors = {}
    for first in range(0, len(target), 12):
        batch = slice(first, first + 12)
        ids = target[batch]
        exact_h, exact_a = source(ids)
        guess = {
            "velocity": u[batch],
            "transport": f[batch] / h[batch, :, None],
            "tide": exact_a + pressure[batch] / exact_h[:, :, None],
        }
        for key, (basis, port_correction) in fields.items():
            flux = basis.reshape(-1, N).T
            shape = (len(ids), d.size, 2)
            guess[key] = (
                guess["transport"]
                + (q[batch] @ flux).reshape(shape) / h[batch, :, None]
            )
            guess["tide_" + key] = (
                guess["tide"]
                + (tide_q[batch] @ flux).reshape(shape) / exact_h[:, :, None]
            )
        truth = forecast(ids)
        for label, v in guess.items():
            if label not in errors:
                errors[label] = np.empty((len(target), d.size), np.float32)
            errors[label][batch] = np.linalg.norm(v - truth, axis=-1)
    summary = {k: scores(e, d) for k, e in errors.items()}
    for method in ("velocity", "transport", "geometry", "tide_geometry"):
        print(
            method,
            [(r, round(v["rms_ms"], 7)) for r, v in summary[method].items()],
            flush=True,
        )
    stored = {"indices": WINDOW[target], "q_input": q, "q_tide": tide_q}
    for key, e in errors.items():
        for region, indices in (
            ("domain", np.arange(d.size)),
            ("ring", d.incident),
            ("restored", d.new),
        ):
            a = e[:, indices].astype(float)
            stored[key + "_" + region] = np.column_stack(
                [np.sqrt(np.mean(a * a, axis=1)), a.max(axis=1)]
            )
    return {
        "n": len(target),
        "stats": summary,
        "assessment": assess(summary),
        "tide_contact": budget,
        "archive": write_private("velocity-" + str(step), stored),
    }


def main():
    z, _m, c = case("original")
    d = Domain(z, c)
    assert d.stats == read("budgets")["cases"]["original"]["domain"]
    if len(d.missing):
        save("withheld", {"available": False, "reason": "missing contact"})
        return
    fields = {m: d.unit(m)[:2] for m in MODES}
    records = {str(s): compare(d, c, s, fields) for s in (4, 16)}
    save("withheld", {"available": True, "records": records})


if __name__ == "__main__":
    main()
