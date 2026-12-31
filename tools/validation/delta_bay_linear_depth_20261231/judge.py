"""Read each candidate as float32 velocity and compare two water budgets."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "delta_bay_coupling_20261231"))
from fdmr_runner.version_exchange import _round_outlet
from recover import Solver, require

from audit import (
    Edition,
    aggregate,
    day,
    save,
    seam,
    shared_inputs,
    stat,
    subset,
    utc,
    windows,
)


def integrate(s, depth, velocities, exact):
    """Independent calculation using the exact wet product or existing midpoint."""
    i, j = s.edges.T
    a, b = depth[:, i], depth[:, j]
    va, vb = [
        velocities[:, 0, k] * s.normals[:, 0] + velocities[:, 1, k] * s.normals[:, 1]
        for k in (i, j)
    ]
    result = (va + vb) * np.maximum(a + b, 0) * 0.25
    if exact:
        full = (a > 0) & (b > 0)
        result[full] += ((va - vb) * (a - b) / 12.0)[full]
        # Two-point Gaussian quadrature on the wet fraction, independent of recover.weights.
        partial = (a > 0) ^ (b > 0)
        if partial.any():
            c, d = a[partial], b[partial]
            fraction = c / (c - d)
            lo = np.where(c > 0, 0, fraction)
            hi = np.where(c > 0, fraction, 1)
            total = np.zeros_like(lo)
            for z in (-1 / np.sqrt(3.0), 1 / np.sqrt(3.0)):
                r = 0.5 * ((1 - z) * lo + (1 + z) * hi)
                total += ((1 - r) * c + r * d) * ((1 - r) * va[partial] + r * vb[partial])
            result[partial] = 0.5 * (hi - lo) * total
    return result * s.trace.length


def writer(ed, k, ts, values):
    """Pass all changed forecast days through the actual FDF1 layout and read them again."""
    output = np.empty_like(values)
    seen = np.zeros(len(ts), bool)
    for date in ed.reaches[k]["time"]["days"]:
        raw = (ed.root / k / (date + ".fdf")).read_bytes()
        f = day(raw)
        _, ix, take = np.intersect1d(f.times, ts, return_indices=True)
        if len(ix):
            pair = []
            for j, key in enumerate(("u", "v")):
                col = f.column(key)
                v = col.decode(f.raw(raw, col)).copy()
                v[ix, 0] = values[take, j]
                pair.append(v)
            data = f.replace_velocities(raw, *pair)
            after = day(data)
            for j, key in enumerate(("u", "v")):
                output[take, j] = after.raw(data, after.column(key))[ix, 0]
            require(
                f.raw(raw, f.column("level")).tobytes()
                == after.raw(data, after.column("level")).tobytes(),
                "level changed",
            )
            seen[take] = True
    require(seen.all() and values.tobytes() == output.tobytes(), "wrong FDF readback")
    return output


def encode(ed, part, ts, u, change):
    mesh = part.mesh
    du = u.copy()
    base = part.old
    ideal = base + du
    edits = 0
    if part.name == "coast":
        edits = _round_outlet(mesh, part.depth, base, du, change)
    output = writer(ed, part.name, ts, (base + du).astype("<f4"))
    close = ideal.astype("<f4")
    far = np.nextafter(close, np.where(ideal > close, np.float32(np.inf), np.float32(-np.inf)))
    require(
        ((output == close) | ((ideal != close) & (output == far))).all(),
        "outside bracketing interval",
    )
    return output.astype(float) - base, edits


def energy(part, u):
    # Integrate density-normalized kinetic perturbation using lumped nodal water volumes.
    volumes = np.maximum(part.depth, 0) * part.potential.node_area / 3.0
    return float(np.sum(volumes * (u[:, 0] ** 2 + u[:, 1] ** 2)) * 0.5)


def response(s, uv, control):
    baseline = np.hypot(s.old[:, 0], s.old[:, 1])
    wave = np.sqrt(9.81 * np.maximum(s.depth, 0))
    v = np.hypot(s.old[:, 0] + uv[:, 0], s.old[:, 1] + uv[:, 1])
    delta = np.hypot(uv[:, 0], uv[:, 1])
    peak = float(delta.max())
    reference = float(np.hypot(control[:, 0], control[:, 1]).max())
    ratio = energy(s, uv) / energy(s, control)
    critical = (baseline < wave) & (v >= wave)
    dry = (delta > 0) & (s.depth <= 0)
    affected = (critical | dry | (delta > 1.01 * reference)).any(axis=1)
    report = {
        "maximum_change_m_s": peak,
        "peak_ratio": peak / reference,
        "energy_ratio": ratio,
        "new_critical": int(critical.sum()),
        "dry_changes": int(dry.sum()),
        "peak_or_state_failure_hours": int(affected.sum()),
    }
    return report, affected


def compare(bay, coast, order, desired, alternative, u, v, body, wrong):
    failures = wrong.copy()
    for convention in ("midpoint", "integral"):
        accurate = convention == "integral"
        qa = integrate(bay, bay.depth, u, accurate)
        qb = integrate(coast, coast.depth, v, accurate)
        cut = aggregate(-qa[:, bay.inlet], bay.seg, desired.shape[1])
        sent = qa[:, bay.outlet][:, order]
        received = -qb[:, coast.inlet]
        release = qb[:, coast.outlet].sum(axis=1)
        absolute = bay.old_flow[convention] + cut - alternative
        record = {"absolute": stat(absolute), "absolute_net": stat(absolute.sum(axis=1))}
        for key, error, target in [
            ("inlet", cut - desired, desired),
            ("bay_net", sent.sum(1) - desired.sum(1), desired.sum(1)),
            ("seam", sent - received, sent),
            ("outlet", release - desired.sum(1), desired.sum(1)),
            ("bay_wall", qa[:, bay.wall], 0.0),
            ("coast_wall", qb[:, coast.wall], 0.0),
        ]:
            excess = abs(error) > 0.01 + 2e-6 * abs(target)
            days = excess.reshape(len(desired), -1).any(axis=1)
            record[key] = {**stat(error), "failed_hours": int(days.sum())}
            failures |= days
        body[convention] = record
    body["failed_hours"] = int(failures.sum())
    body["energy_pass"] = all(body[x]["energy_ratio"] <= 1.01 for x in ("bay", "coast"))
    body["passed"] = bool(not failures.any() and body["energy_pass"])


def trial(source, published, steps):
    ed, _, clocks, _tn, a, b, full, h, x, y = shared_inputs(source)
    delivered = Edition(published / "versions/ours")
    ok = np.flatnonzero(windows(full, max(clocks.values()))["forecast"])[:steps]
    ts = full[ok]
    require(len(ts) == steps, "missing anchors")
    target = (b - a)[h[ok]]
    bay = Solver(ed.grid, "delta", "coast", ed.seg)
    other = ed.mesh["coast"]
    order, _ = seam(ed.grid, other, ed.reaches["coast"]["join_correction"]["segment_m"])
    coast = Solver(other, "bay", "open", np.arange(len(order)))
    for key, s, base in (("bay", bay, x), ("coast", coast, y)):
        s.name = key
        s.old = base[ok, :2]
        s.depth = base[ok, 2] + s.mesh.depth
        te, measured = delivered.water(key)
        common, _, ix = subset(ts, te)
        require(np.array_equal(common, ts), "missing delivered field")
        s.delivered = measured[ix, :2].astype(float) - s.old
        print(key, len(s.wall), "wall edges", int((s.depth <= 0).sum()), "dry samples", flush=True)
    bay.old_flow = {
        k: aggregate(
            -integrate(bay, bay.depth, bay.old.astype(float), k == "integral")[:, bay.inlet],
            bay.seg,
            target.shape[1],
        )
        for k in ("midpoint", "integral")
    }
    out, ba = bay.compute(bay.depth, target)
    print("Bay complete", flush=True)
    port = out[:, bay.outlet][:, order]
    _, co = coast.compute(coast.depth, port)
    print("Coast complete", flush=True)
    report = {"samples": len(ts), "first": utc(ts[0]), "last": utc(ts[-1]), "methods": {}}
    for name in [*ba, "delivered"]:
        row = report["methods"][name] = {}
        u, v = (ba[name], co[name]) if name in ba else (bay.delivered, coast.delivered)
        for mode in ["solve", "readback"] if name in ba else ["readback"]:
            adjusted = 0
            if mode == "readback" and name in ba:
                u, _ = encode(ed, bay, ts, u, target)
                v, adjusted = encode(ed, coast, ts, v, target)
            body = row[mode] = {"open_rounding_adjustments": adjusted}
            body["bay"], a_bad = response(bay, u, ba["pressure"])
            body["coast"], b_bad = response(coast, v, co["pressure"])
            compare(bay, coast, order, target, b[h[ok]], u, v, body, a_bad | b_bad)
        r = row["readback"]
        print(
            name,
            r["failed_hours"],
            round(r["bay"]["peak_ratio"], 4),
            round(r["integral"]["inlet"]["rms"], 6),
            round(r["midpoint"]["inlet"]["rms"], 6),
            flush=True,
        )
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("source", "published", "report"):
        ap.add_argument(k, type=Path)
    ap.add_argument("--steps", type=int, default=336)
    args = ap.parse_args()
    save(args.report, trial(args.source, args.published, args.steps))
