"""Three stage boundaries and a pool. Preserve the original water for sediment replays."""

import json
import math
import pickle
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import project216
from circulation import DT, FROM, NAMES, PORT, TO, archive, dye
from fdmr_plugins.dsm2.operated_quality import clock_of
from replay import DATES, REFERENCE, digest
from scipy.optimize import brentq
from strip_sections import ROOT

# Keep the label "inertia" so the previous identity control reads the 40 m archive.
MODES = ("inertia", "wide", "outer", "strips", "pool", "unguarded")
TESTS = ("identity", *MODES)
FLOW_KEYS = ("264", "265", "268", "pool")
BRANCH = (0, 2, 3)
WIDTH = {"inertia": 40, "outer": 200}


def stages(w, day, times, geom):
    ref = json.loads(REFERENCE.read_bytes())["inputs"][day]
    path = (w if day == "11-19" else w / day) / "network.pickle"
    if digest(path) != ref["water_sha256"]:
        raise ValueError("Unverified water")
    with path.open("rb") as src:
        g, water, _, z = pickle.load(src)
    clock = clock_of(g, water)
    take = np.flatnonzero(clock > ref["issue"])
    np.testing.assert_array_equal(times, clock[take])
    assert take.min() > 0
    rows = []
    for i, n in enumerate((264, 265, 268)):
        c = g.channel_ids.index(n)
        j = g.node_ids.index(216)
        local = 1 if n == 264 else 0
        assert (g.net.down[c] if local else g.net.up[c]) == j
        dz = z[c][:, 1 - local].astype(float) - z[c][:, local].astype(float)
        scale = geom[NAMES[BRANCH[i]]]["length_m"] / g.net.length[c]
        assert 0 < scale <= 1.0
        rows.append(0.5 * (dz[take] + dz[take - 1]) * scale)
    return np.column_stack(rows)


def inverse(h, m, k):
    """Solve m*x + k*x*abs(x) = h, using the root stable near zero."""
    return 2 * h / (m + math.sqrt(m * m + 4 * k * abs(h)))


def hydraulic(stage, original, geom, mode):
    """Eliminate pressures at B,C,D. At A close either flow or stage."""
    m = [geom[n]["inertia"] / DT for n in NAMES]
    k = [
        geom[n]["parallel_friction" if mode == "strips" else "friction"] for n in NAMES
    ]
    q = np.zeros((len(stage), 4))
    a = np.zeros(len(stage))
    supply = original[:, 3:].sum(axis=1)
    ab = bc = ca = da = 0.0
    for t, (b, c, d) in enumerate(stage.tolist()):
        u = m[0] * ab - b
        v = m[2] * ca + c
        w = m[3] * da + d
        target = float(supply[t])

        def residual(h, u=u, v=v, w=w, target=target):
            return (
                inverse(h + u, m[0], k[0])
                - inverse(v - h, m[2], k[2])
                - inverse(w - h, m[3], k[3])
                - target
            )

        if mode != "pool":
            a[t] = brentq(residual, -100.0, 100.0, xtol=2.0e-15)
        h = float(a[t])
        ab = inverse(h + u, m[0], k[0])
        bc = inverse(b - c + m[1] * bc, m[1], k[1])
        ca = inverse(v - h, m[2], k[2])
        da = inverse(w - h, m[3], k[3])
        q[t] = (ab, bc, ca, da)
    net = original.copy()
    ab, bc, ca, da = q.T
    net[:, 0] = bc - ab
    net[:, 1] = ca - bc
    net[:, 2] = da
    if mode == "pool":
        net[:, 3] = ab - ca - da - net[:, 4:].sum(axis=1)
    levels = np.column_stack((a, stage))
    dh = levels[:, FROM] - levels[:, TO]
    drag = k * abs(q) * q
    head_error = float(
        abs(dh - drag - m * np.diff(q, axis=0, prepend=np.zeros((1, 4)))).max()
    )
    err = np.zeros_like(q)
    for i, p in enumerate(PORT):
        err[:, p] += net[:, i]
    for i, (u, v) in enumerate(zip(FROM, TO, strict=True)):
        err[:, u] -= q[:, i]
        err[:, v] += q[:, i]
    volume_error = float(abs(err).max())
    assert head_error < 1.0e-9 and volume_error < 1.0e-7
    return (
        q,
        a,
        net,
        {
            "head_residual_m": head_error,
            "water_residual_m3_s": volume_error,
            "A_offset_p95_m": float(np.percentile(abs(a), 95)),
            "A_offset_peak_m": float(abs(a).max()),
            "dissipated_J": float(np.sum(q * drag) * DT * 9810.0),
        },
    )


def compare(new, old):
    pairs = (abs(old) > 1.0e-8) & (abs(new) > 1.0e-8)
    ratio = float(abs(new).sum() / abs(old).sum())
    sign = float(np.mean((new * old)[pairs] > 0))
    return {
        "active_pairs": int(pairs.sum()),
        "sign_fraction": sign,
        "gross_ratio": ratio,
        "new_net_m3": float(new.sum() * DT),
        "prior_net_m3": float(old.sum() * DT),
        "prior_gross_m3": float(abs(old).sum() * DT),
        "new_gross_m3": float(abs(new).sum() * DT),
        "rmse_m3_s": float(np.sqrt(np.mean((new - old) ** 2))),
        "passed": bool(0.8 <= ratio <= 1.2 and sign >= 0.9),
    }


def participation(net, fixed):
    # A directional preference has a meaning only if the four donors and outlets agree.
    active = ((fixed[:, :4] > 0).sum(axis=1) == 2) & (
        (fixed[:, :4] < 0).sum(axis=1) == 2
    )
    same = (net[:, :4] * fixed[:, :4] > 0).all(axis=1)
    return same, {
        "eligible_steps": int(active.sum()),
        "same_steps": int((active & same).sum()),
    }


def solve(w, source, out, day):
    if day not in DATES:
        raise ValueError("Unknown date")
    geom = json.loads((ROOT / "sections.json").read_bytes())
    incoming, outgoing, t = archive(source, day)
    fixed = incoming - outgoing
    stage = stages(w, day, t, geom["40"])
    summary = {}
    for mode in MODES:
        links = geom[str(WIDTH.get(mode, 100))]
        q, a, net, record = hydraulic(stage, fixed, links, mode)
        # Preserve simultaneous transactions at the external ports.
        src, dst = incoming.copy(), outgoing.copy()
        count = 4 if mode == "pool" else 3
        src[:, :count] = np.maximum(0.0, net[:, :count])
        dst[:, :count] = np.maximum(0.0, -net[:, :count])
        np.testing.assert_allclose(src - dst, net)
        tags, report = dye(
            q, src, dst, np.array([links[n]["volume_m3"] for n in NAMES]), 1
        )
        same, align = participation(net, fixed)
        if mode != "unguarded":
            tags[~same] = 1.0 / 7.0
        # Equal fractions remove preferences, not the water or tracer ledger.
        np.savez(
            out / (day + "-" + mode + ".npz"),
            time=t,
            tags=tags,
            net=fixed,
            q=q,
            stage=stage,
            A=a,
            solved=net,
        )
        audit = {v: compare(net[:, i], fixed[:, i]) for i, v in enumerate(FLOW_KEYS)}
        delivered = report["delivered_m3"][0]
        summary[mode] = {
            **record,
            **align,
            "ports": audit,
            "all_ports_pass": all(v["passed"] for v in audit.values()),
            "BC_gross_m3": float(sum(abs(q[:, 1])) * DT),
            "BC_net_m3": float(sum(q[:, 1]) * DT),
            "tracer": report,
            "toward264": (np.array(delivered) / sum(delivered)).tolist(),
        }
        print(
            day,
            mode,
            "ratios",
            np.round([p["gross_ratio"] for p in audit.values()], 3),
            "signs",
            np.round([p["sign_fraction"] for p in audit.values()], 3),
            "A",
            round(record["A_offset_p95_m"], 4),
            align,
            flush=True,
        )
    assert summary["wide"] == summary["unguarded"]
    (out / (day + "-water.json")).write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )


def replay(w, out, day):
    with patch.object(project216, "CASES", TESTS):
        project216.simulate(w, out, day, TESTS)


if __name__ == "__main__":
    w, source, out = map(Path, sys.argv[1:4])
    d = sys.argv[4]
    solve(w, source, out, d)
    if sys.argv[5:] == ["--replay"]:
        replay(w, out, d)
