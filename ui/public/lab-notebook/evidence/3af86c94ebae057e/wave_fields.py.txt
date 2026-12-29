"""Moving-depth reference states on the three original survey-based grids."""

from __future__ import annotations

import json
import os
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

import numpy as np
from fdmr_plugins.fvcom.correct import match_crossings
from native_wave import RHO, G, NativeWave, local_gradient
from scipy.sparse.linalg import splu

BASE = Path(os.environ["PASSAGE"])
ARCHIVE = Path(os.environ["PASSWORK"]) / "lab"
LAB = Path(os.environ["ST"]) / "lab"
assert BASE.name == "bay_passage_20261229" and ARCHIVE.parent.name == "passage"
assert Path.cwd().name == "bay_impedance_20261229" and LAB.parent.name == "impedance"
WET = 0.1
M2 = 2 * np.pi / (12.420601 * 3600.0)
K1 = 2 * np.pi / (23.93447 * 3600.0)
PRESSURE = 2 * np.pi / (5.0 * 86400.0)


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def lock(name):
    p = Path(name + ".sha256")
    for row in p.read_text().splitlines():
        key, file = row.split("  ", 1)
        assert Path(file).name == file and digest(file) == key, file
    return digest(p)


def save(name, obj):
    with Path(name + ".json").open("x") as f:
        f.write(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def read(name):
    q = json.loads(Path(name + ".json").read_bytes())
    assert q["identity"] == lock(name)
    return q


def domain(name):
    assert name in ("original", "full", "sleeve")
    p = BASE / "interfaces.json"
    assert (
        digest(p) == "b13cf5a8ca518a58d2dfd841d855b35de4d4de64df1dfab063e306f6e02872b2"
    )
    meta = json.loads(p.read_bytes())["meshes"][name]
    path = ARCHIVE / ("interface_" + name + ".npz")
    assert digest(path) == meta["private"]
    with np.load(path, allow_pickle=False) as d:
        z = SimpleNamespace(**dict(d))
    assert z.q.shape == (603, 31) and np.unique(np.diff(z.t)).tolist() == [900]
    assert np.isfinite(z.q).all() and len(z.x) == meta["n"] and z.owner.max() == 30
    return z, meta


def storm(wave):
    # Solve for the effective head L=eta+p/(rho*g), with zero effective
    # ocean head. Actual storage and eastern radiation are functions of eta.
    amplitude = -1500.0 * (1.0 - 0.5 * (wave.c.x - wave.c.x.min()) / np.ptp(wave.c.x))
    load = amplitude / (RHO * G)
    w = PRESSURE
    system = wave.assembly(w)
    rhs = (1j * w * wave.cap + wave.leak) * load
    f = wave.free
    head = np.zeros(wave.size, complex)
    head[f] = splu(system[f, :][:, f].tocsc()).solve(rhs[f])
    eta = head - load
    reaction = np.zeros_like(head)
    reaction[wave.fixed] = (system @ head - rhs)[wave.fixed]
    gx, gy = local_gradient(head, wave.tri, wave.grad).T
    d = wave.rate + 1j * w
    r = -G / (d * d + wave.f**2)
    uv = np.column_stack((r * (d * gx + wave.f * gy), r * (d * gy - wave.f * gx)))
    budget = wave.audit(w, head, uv, reaction, rhs)
    discrepancy = (1j * w * wave.cap @ eta + wave.leak @ eta) - reaction.sum()
    assert abs(discrepancy) < 1.0e-4 and np.allclose(eta[wave.fixed], -load[wave.fixed])
    budget["pressure_Pa"] = [float(amplitude.min()), float(amplitude.max())]
    budget["eta_domain_error_m3s"] = float(abs(discrepancy))
    return eta, wave.nodal_velocity(uv), budget


def carriers(z, rows, reserve=False):
    wave = NativeWave(z, {"open": z.sea, "delta": z.join})
    alpha = []
    vel = []
    elev = []
    checks = {}
    for name, w, scale in (
        ("semi", M2, 0.70 if reserve else 0.25),
        ("daily", K1, 0.20 * np.exp(1j * np.pi / 3)),
        ("pressure", PRESSURE, None),
    ):
        if not reserve and name != "semi":
            continue
        if name == "pressure":
            h, v, note = storm(wave)
        else:
            x = wave.solve(w, level=scale)
            h, v, note = x.eta, x.nodal, x.budget
        checks[name] = note
        # Re{field exp(i omega t)}. No fit to the archived channel series.
        d = w * (z.t[rows] - z.t[0])
        alpha.extend([np.cos(d), np.sin(d)])
        elev.extend([h.real, -h.imag])
        vel.extend([v.real, -v.imag])
    return SimpleNamespace(
        a=np.stack(alpha, axis=1), m=np.stack(elev), base=np.stack(vel), checks=checks
    )


def tide(c, j):
    return c.a[j] @ c.m, np.einsum("i,ink->nk", c.a[j], c.base)


def frames(z, rows, c):
    for j, row in enumerate(rows):
        h, u = tide(c, j)
        yield int(row), {"u": u[:, 0], "v": u[:, 1], "level": h}


def direct(z, rows, c):
    data = dict(frames(z, rows, c))
    assert len(data) == len(rows)

    def solve(ids):
        called = perf_counter()
        sub = {i: data[i] for i in ids}
        out = match_crossings(
            z, z.join.tolist(), z.sea.tolist(), z.cc, sub, ids, ids, z.q[ids]
        )
        elapsed = perf_counter() - called
        assert np.array_equal(out["seg"], z.owner) and np.array_equal(
            out["target"], z.q[ids]
        )
        return out, elapsed

    result = {}
    failed = {}
    start = perf_counter()
    complete = True
    try:
        out, elapsed = solve(rows)
        result = out["data"]
    except ValueError:
        complete = False
        elapsed = 0.0
        for i in rows:
            try:
                out, duration = solve(np.array([i]))
                result.update(out["data"])
                elapsed += duration
            except ValueError as err:
                failed[str(i)] = str(err)
    reference = np.full((len(rows), len(z.x), 2), np.nan, np.float32)
    for j, i in enumerate(rows):
        if i in result:
            reference[j] = np.column_stack([result[i]["u"], result[i]["v"]])
    assert all(
        np.isfinite(reference[j]).all()
        for j, i in enumerate(rows)
        if str(i) not in failed
    )
    return reference, {
        "matched": len(result),
        "failures": failed,
        "batch": complete,
        "native_seconds": elapsed,
        "total_seconds": perf_counter() - start,
    }


def state(z, c, rows):
    summary = []
    for _, d in frames(z, rows, c):
        wet = z.depth + d["level"]
        summary.append(
            (
                wet.min(),
                (wet <= 0.0).sum(),
                (wet < WET).sum(),
                d["level"].min(),
                d["level"].max(),
                np.hypot(d["u"], d["v"]).max(),
            )
        )
    a = np.array(summary)
    return {
        "min_bed_depth_m": float(np.min(z.depth)),
        "min_h_m": float(a[:, 0].min()),
        "dry_steps": int((a[:, 1] > 0).sum()),
        "dry_nodes_max": int(a[:, 1].max()),
        "shallow_steps": int((a[:, 2] > 0).sum()),
        "shallow_nodes_max": int(a[:, 2].max()),
        "stage_range_m": [float(a[:, 3].min()), float(a[:, 4].max())],
        "ambient_peak_ms": float(a[:, 5].max()),
    }


def reference(name, rows, reserve):
    z, meta = domain(name)
    c = carriers(z, rows, reserve)
    record = {
        "source": meta["private"],
        "n": len(z.x),
        "start": int(rows[0]),
        "stop": int(rows[-1]),
        "rows": len(rows),
        "interval": int(rows[1] - rows[0]),
        "modes": c.checks,
        "state": state(z, c, rows),
    }
    print(name, record["state"], flush=True)
    ref, record["direct"] = direct(z, rows, c)
    print(
        name,
        record["direct"]["matched"],
        record["direct"]["native_seconds"],
        flush=True,
    )
    file = ("hold-" if reserve else "trial-") + name + ".npz"
    with (LAB / file).open("xb") as target:
        np.savez_compressed(target, ref=ref, m=c.m, base=c.base, a=c.a, rows=rows)
    record["private"] = {"file": file, "sha256": digest(LAB / file)}
    return record


def load(meta, name):
    z, source = domain(name)
    p = LAB / meta["private"]["file"]
    assert (
        meta["source"] == source["private"] and digest(p) == meta["private"]["sha256"]
    )
    with np.load(p, allow_pickle=False) as table:
        c = SimpleNamespace(**dict(table))
    return z, source, c


if __name__ == "__main__":
    key = lock("wave")
    row = reference("original", np.arange(97), False)
    save("wave", {"identity": key, "trial": row})
