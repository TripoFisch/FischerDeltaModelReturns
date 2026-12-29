"""Reconstruct the native hourly endpoint transports without storing whole maps."""

from types import SimpleNamespace

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

from subframe_data import SCENARIOS, WINDOW, N, case, old, save, waves


def coefficients(z, rows):
    delta = z.t[rows] - z.t[0]
    return np.stack(
        [
            g(omega * delta)
            for omega in (waves.M2, waves.K1, waves.PRESSURE)
            for g in (np.cos, np.sin)
        ],
        axis=1,
    )


def surface(z, c, rows):
    return SimpleNamespace(a=coefficients(z, rows), m=c.m, base=c.base)


def port_flow(z, normal, h, u):
    joint = z.join
    area = np.maximum(h[:, joint].mean(axis=2), 0.0)
    projection = -np.einsum(
        "tjd,jd->tj", u[:, joint].astype(float).mean(axis=2), normal
    )
    return (area * projection) @ np.eye(N)[z.owner]


def replay(name):
    z, _source, c = case(name)
    ids = WINDOW[::4]
    known = {int(orig): i for i, orig in enumerate(c.rows)}
    needed = [int(i) for i in ids if i not in known]
    # Five repeat positions on the original grid, including a low-depth
    # challenge. They replay an earlier stored non-hourly solution.
    repeat = (
        np.array([98, 159, 288, 423, 592])
        if name == "original"
        else np.empty(0, dtype=int)
    )
    todo = [*needed, *repeat.tolist()]
    q = {}
    stats = []
    identity = []
    normal = edge_normals(z, z.join.tolist())[:, 2:]

    def flow(rows, a, velocity):
        h = z.depth[None, :] + a @ c.m
        contact = port_flow(z, normal, h, velocity)
        for i, v in zip(rows, contact, strict=True):
            q[int(i)] = v

    for offset in range(0, len(ids), 8):
        rows = np.array([i for i in ids[offset : offset + 8] if i in known])
        if not len(rows):
            continue
        j = [known[i] for i in rows]
        assert np.allclose(coefficients(z, rows), c.a[j], atol=1.0e-14, rtol=0)
        flow(rows, c.a[j], c.ref[j])
    for k in range(0, len(todo), 8):
        rows = np.array(todo[k : k + 8])
        style = surface(z, c, rows)
        ref, diagnostic = waves.direct(z, rows, style)
        assert diagnostic["matched"] == len(rows) and not diagnostic["failures"]
        stats.append({"rows": rows.tolist(), **diagnostic})
        for n, i in enumerate(rows):
            if i in known:
                change = float(abs(ref[n] - c.ref[known[i]]).max())
                identity.append({"row": int(i), "max_ms": change})
                assert change < 1.0e-5
        flow(rows, style.a, ref)
        print(name, k, len(rows), round(diagnostic["native_seconds"], 2), flush=True)
    rates = np.stack([q[int(i)] for i in ids])
    print(
        name,
        len(ids),
        "hourly sections",
        float(abs(rates - z.q[ids]).max()),
        flush=True,
    )
    return {
        "positions": ids.tolist(),
        "native": rates.tolist(),
        "direct": stats,
        "repeat": identity,
        "missing_stored": len(needed),
        "existing": len(ids) - len(needed),
        "discrepancy": old.residual(rates, z.q[ids]),
    }


if __name__ == "__main__":
    save("hourly", {"cases": {s: replay(s) for s in SCENARIOS}})
