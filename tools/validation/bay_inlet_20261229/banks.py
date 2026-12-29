"""Extract permanent opening capacity and shared bank paths from the measured 20 m surface."""

from pathlib import Path

import numpy as np

from original import (
    GRIDS,
    THRESHOLD,
    WORK,
    H,
    digest,
    frozen,
    mesh,
    old_profile,
    physical,
    terrain,
)
from paths import STEP, label_owners, surveyed_bed

G = 9.81


def contact(ids, wet, deep, z):
    pairs = []
    capacity = []
    for swap in (False, True):
        wet0, core, labels, h = (v.T if swap else v for v in (wet, deep, ids, z))
        cut = (
            wet0[:, 1:]
            & wet0[:, :-1]
            & (labels[:, 1:] != labels[:, :-1])
            & ~(core[:, 1:] & core[:, :-1])
        )
        a = labels[:, 1:][cut]
        b = labels[:, :-1][cut]
        depth = -np.maximum(h[:, 1:][cut], h[:, :-1][cut])
        assert min(a.min(), b.min()) >= 0 and depth.min() > 0
        pairs.extend(np.stack([np.minimum(a, b), np.maximum(a, b)], axis=1))
        capacity.extend(STEP * np.sqrt(G * depth))
    edges, ix = np.unique(np.asarray(pairs), axis=0, return_inverse=True)
    cap = np.bincount(ix.ravel(), weights=np.asarray(capacity))
    assert np.isclose(cap.sum(), sum(capacity))
    return edges, cap, len(capacity)


def prepare(dx, z, assigned):
    f = physical(dx)
    g = f.grid
    ids = label_owners(dx, assigned)
    _, deep, _ = assigned
    wet = terrain.component_wet(z, 0.0)
    core = old_profile(dx)
    n = len(core)
    assert np.array_equal(np.bincount(ids[deep], minlength=n) * STEP**2, core)
    space = np.bincount(ids[deep], weights=-z[deep] * STEP**2, minlength=n)
    assert np.all(space > THRESHOLD * core)
    signal = g.area / g.depth * np.sqrt(G * g.depth)
    C = np.bincount(g.a, weights=signal, minlength=n) + np.bincount(
        g.b, weights=signal, minlength=n
    )
    assert np.min(C) > 0
    edges, K, nmatch = contact(ids, wet, deep, z)
    tau = np.maximum(0.0, f.maximum - core) / C
    least = int(np.argmax((g.storage - core) / core))
    dest = WORK / f"banks-{dx}.npz"
    assert not dest.exists()
    np.savez_compressed(dest, core=core, space=space, C=C, tau=tau, K=K, edges=edges)
    report = {
        "file": dest.name,
        "sha256": digest(dest),
        "contacts": nmatch,
        "pairs": len(edges),
        "passive_m3": (f.nominal - space).sum(),
        "mobile_m3": space.sum(),
        "core_m2": core.sum(),
        "passive_m2": (g.storage - core).sum(),
        "weakest_core": least,
        "tau_nonzero_s": np.quantile(tau[tau > 1.0e-6], [0, 0.5, 0.99, 1.0]).tolist(),
        "max_tau_s": tau.max(),
        "cell_at_max": int(np.argmax(tau)),
        "aperture_m2s": C[tau.argmax()],
    }
    print(dx, report, flush=True)
    return report


def load(dx):
    from original import read

    descriptor = read("banks.json")
    assert descriptor["identity"] == frozen("banks")
    rec = descriptor["grids"][str(dx)]
    path = WORK / rec["file"]
    assert path.name == f"banks-{dx}.npz" and digest(path) == rec["sha256"]
    with np.load(path, allow_pickle=False) as data:
        return dict(data)


if __name__ == "__main__":
    lock = frozen("banks")
    assert not Path("banks.json").exists()
    bed = surveyed_bed()
    owners = mesh.owners(bed, THRESHOLD)
    H.save(
        "banks",
        {"identity": lock, "grids": {dx: prepare(dx, bed, owners) for dx in GRIDS}},
    )
