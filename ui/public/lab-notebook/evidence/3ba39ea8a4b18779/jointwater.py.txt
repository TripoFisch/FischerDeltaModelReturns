"""One channel and two openings with imposed neighbouring discharges, in a copied State."""

import json
import pickle
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from circulation import DT
from fdmr_plugins.dsm2.operated_quality import clock_of
from replay import DATES, REFERENCE, digest
from response219 import assemble, compare, interpolate, levels, quasi
from stage_ports import inverse

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / "delta_franks_219_20261230"
MODES = (
    "terrain100",
    "terrain200",
    "wave100",
    "wave200",
    "storage",
    "fixed100",
    "fixed200",
)
KEYS = ("216", "219")


def solve(dh, c, m, initial, old, delta, weight, inv_z):
    """Impedance at both openings changes the driving head of a scalar momentum mode."""
    q = np.empty_like(dh)
    memory = m / DT
    drag = c**-2
    prior = initial
    goal = old.sum(axis=1) + (1.0 - 2.0 * weight) * delta
    for i, h in enumerate(dh):
        q[i] = inverse(
            h + inv_z[i] * goal[i] + memory[i] * prior,
            memory[i] + 2.0 * inv_z[i],
            drag[i],
        )
        prior = q[i]
    correction = inv_z * (goal - 2 * q)
    residual = (
        dh + correction - memory * np.diff(q, prepend=initial) - drag * abs(q) * q
    )
    assert max(abs(residual)) < 1.0e-9
    return q, float(max(abs(residual)))


def correction(archive, old_q, old_volume, mode):
    cap = "200" if mode.endswith("200") else "100"
    rows = json.loads((PRIOR / "grid.json").read_bytes())[cap]["mapped"]
    sub = json.loads((PRIOR / "joint.json").read_bytes())[cap]["sections"]
    stage = archive["stage"]
    dh, u, mid = levels(stage)
    share = interpolate(sub, mid, "channel_share")
    core = interpolate(sub, u, "channel")
    margin = interpolate(sub, u, "margin")
    full = interpolate(rows, u, "volume_m3")
    np.testing.assert_allclose(core + margin, full, atol=1.0e-7, rtol=0.0)
    # Keep the stored water continuous at issue. Never apply an initial volume jump.
    v = old_volume if mode.startswith("fixed") else old_volume[0] + (core - core[0])
    c = interpolate(rows, mid, "conductance")
    m = interpolate(rows, mid, "inertia")
    init = quasi(stage[0, 0] - stage[0, 1], interpolate(rows, u[:1], "conductance")[0])
    depth = (old_volume[1:] + old_volume[:-1]) / (2.0 * 79.4 * 2513.3808)
    invz = 1.0 / (79.4 * np.sqrt(9.81 * depth))
    if mode == "storage":
        share = np.full_like(mid, 0.5)
        q = old_q.mean(axis=1)
        err = None
        invz = np.zeros_like(invz)
    else:
        if mode.startswith("terrain"):
            invz = np.zeros_like(invz)
        q, err = solve(dh, c, m, init, old_q, np.diff(v) / DT, share, invz)
    face = assemble(q, v, share)
    opening_change = (old_q - face) * [1.0, -1.0]
    added = invz[:, None] * opening_change
    assert np.max(abs(added)) < np.min(depth)
    return (
        face,
        v,
        margin,
        {
            "head_residual_m": err,
            "max_abs_pressure_adjustment_m": float(abs(added).max()),
            "p95_abs_pressure_adjustment_m": float(np.percentile(abs(added), 95)),
            "core_initial_offset_m3": float(old_volume[0] - core[0]),
            "cap_m": int(cap),
        },
    )


def compare_faces(new, old):
    return {n: compare(old[:, i], new[:, i]) for i, n in enumerate(KEYS)}


def balance(q, v, opening, storage, q0, v0, o0, p0):
    """Return errors *added* by repartition, including a conservative rounding bound."""
    dq = q - q0
    do = opening - o0
    dv = v - v0
    dp = storage - p0
    eps = 2.0**-23

    def test(diff, magnitude):
        bound = eps * magnitude
        if np.any(abs(diff) > bound + 1e-7):
            raise ValueError(
                f"Unexplained water discrepancy {np.max(abs(diff) - bound)}"
            )
        return float(np.max(abs(diff)))

    return {
        "peak_node_m3_s": test(dq * [1.0, -1.0] + do, abs(q) + abs(opening)),
        "peak_channel_m3": test(
            np.diff(dv) - DT * (dq[:, 0] - dq[:, 1]),
            v[1:] + v[:-1] + DT * abs(q).sum(axis=1),
        ),
        "peak_pool_m3": test(
            np.diff(dp) - DT * do.sum(axis=1),
            storage[1:] + storage[:-1] + DT * abs(opening).sum(axis=1),
        ),
        "peak_total_m3": test(dv + dp, storage + v),
    }


def transfer(g, h, archive, mode):
    if mode not in MODES:
        raise ValueError("Unsupported mechanism")
    t = clock_of(g, h)
    start = int(np.searchsorted(t, archive["time"][0]))
    np.testing.assert_array_equal(t[start:], archive["time"])
    assert np.all(np.diff(t) == DT) and start > 0
    c = g.channel_ids.index(268)
    assert (g.node_ids[g.net.up[c]], g.node_ids[g.net.down[c]]) == (216, 219)
    ix = [
        np.flatnonzero(g.net.open_node == g.node_ids.index(n)).item()
        for n in (216, 219)
    ]
    p = g.net.open_pool[ix[0]]
    assert p == g.net.open_pool[ix[1]] and not np.any(
        np.where(g.qext_pool, g.qext_at, -1) == p
    )
    data = slice(start + 1, None)
    states = slice(start, None)
    old = h.flow[data, c].astype(float)
    volume = h.volume[states, c].astype(float)
    oldo = h.opening_flow[data][:, ix].astype(float)
    oldp = h.pool_volume[states, p].astype(float)
    np.testing.assert_array_equal(old, archive["q"])
    np.testing.assert_array_equal(volume, archive["volume"])
    face, v, margin, info = correction(archive, old, volume, mode)
    # Retain the tiny residual already present in the float32 parent water.
    # Split the correction equally so mean throughflow stays unchanged.
    residual = (old[:, 0] - old[:, 1] - np.diff(volume) / DT) / 2
    assert abs(residual).max() < 0.00012
    face += residual[:, None] * np.array([1.0, -1.0])
    info["largest_inherited_correction_m3_s"] = float(abs(residual).max())
    opening = oldo + (old - face) * np.array([1.0, -1.0])
    pool = oldp - (v - volume)
    assert v.min() > 0 and np.all(pool > margin)
    exact = balance(face, v, opening, pool, old, volume, oldo, oldp)
    assert max(exact.values()) < 1.0e-7
    # Preserve all off-patch columns and the full original spin-up bit for bit.
    new = replace(
        h,
        flow=h.flow.copy(),
        opening_flow=h.opening_flow.copy(),
        pool_volume=h.pool_volume.copy(),
        volume=h.volume.copy(),
    )
    new.flow[data, c] = face
    new.volume[states, c] = v
    new.opening_flow[data, ix] = opening
    new.pool_volume[states, p] = pool
    for field, cols in (
        ("flow", [c]),
        ("volume", [c]),
        ("pool_volume", [p]),
        ("opening_flow", ix),
    ):
        before = getattr(h, field)
        after = getattr(new, field)
        assert np.array_equal(before[: start + 1], after[: start + 1])
        assert set(
            np.flatnonzero(
                (before != after).any(
                    axis=tuple(i for i in range(after.ndim) if i != 1)
                )
            )
        ) <= set(cols)
    changed = new.flow[data, c].astype(float)
    v = new.volume[states, c].astype(float)
    opening = new.opening_flow[data][:, ix].astype(float)
    pool = new.pool_volume[states, p].astype(float)
    rounded = balance(changed, v, opening, pool, old, volume, oldo, oldp)
    flows = compare_faces(changed, old)
    openings = compare_faces(opening, oldo)
    ratio = float(v.mean() / volume.mean())
    change = float(sum(abs(np.diff(v))) / sum(abs(np.diff(volume))))
    record = {
        "case": mode,
        "unrounded": exact,
        "applied": rounded,
        "faces": flows,
        "openings": openings,
        "channel_volume_ratio": ratio,
        "storage_change_ratio": change,
        "min_pool_remainder_m3": float((pool - margin).min()),
        "water_pass": bool(
            0.8 <= ratio <= 1.2
            and 0.8 <= change <= 1.2
            and all(a["passed"] for r in (flows, openings) for a in r.values())
        ),
        **info,
    }
    return new, record


def inputs(work, d):
    if d not in DATES:
        raise ValueError("Sealed origin")
    with np.load(work / (d + ".npz")) as arch:
        return dict(arch)


def audit(w, previous, work):
    for d in DATES:
        p = (w if d == "11-19" else w / d) / "network.pickle"
        if digest(p) != json.loads(REFERENCE.read_bytes())["inputs"][d]["water_sha256"]:
            raise ValueError("Water changed")
        with p.open("rb") as stream:
            g, h, _, z = pickle.load(stream)
        a = inputs(previous, d)
        np.testing.assert_array_equal(
            z[g.channel_ids.index(268)][-len(a["time"]) :], a["stage"]
        )
        row = {}
        for mode in MODES:
            _, r = transfer(g, h, a, mode)
            row[mode] = r
            print(
                d,
                mode,
                r["water_pass"],
                "F,O",
                np.round(
                    [
                        (x["gross_ratio"], x["agreement"])
                        for o in ("faces", "openings")
                        for x in r[o].values()
                    ],
                    3,
                ).ravel(),
                round(r["max_abs_pressure_adjustment_m"], 4),
            )
        (work / (d + "-geometry.json")).write_text(
            json.dumps(row, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:4]))
