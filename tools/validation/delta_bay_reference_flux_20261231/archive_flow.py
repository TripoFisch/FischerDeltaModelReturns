"""Research archive with explicit ordering, provenance and lossless disabled path."""

import hashlib
import io
import json

import numpy as np
from native import require, sha
from reach_storage import transient_plan


def identity(g):
    digest = hashlib.sha256()

    def add(x):
        b = np.ascontiguousarray(x)
        digest.update(repr((b.shape, b.dtype.str)).encode())
        digest.update(b.tobytes())

    for domain in (g.bay, g.coast):
        add(domain.xy)
        add(domain.mesh.depth)
        add(domain.mesh.tri)
        add(domain.quality)
        add(domain.state)
    for k in (g.inlet, g.receive, *g.parts):
        for field in (k.owner, k.neighbor, k.nodes, k.nx, k.ny, k.L, k.ds):
            add(field)
    digest.update(json.dumps(g.case.manifest(), sort_keys=True).encode())
    return digest.hexdigest()


def base(g):
    stage, events, _limits, proof = transient_plan(g)
    require(proof["capacity_pass"], "missing connected storage")
    labels = np.array(g.case.labels, dtype="<i8")
    clock = g.case.clock.astype("<i8")
    phase = np.array([(i, k) for i, e in enumerate(events) for k in sorted(e)], dtype="<i4")
    i, j = np.nonzero(stage)
    return {
        "version": np.array([1], dtype="<u2"),
        "source": np.array(identity(g)),
        "clock": clock,
        "channels": labels,
        "gains": np.stack((g.inflow.up, g.inflow.down), axis=2).astype("<f8"),
        "phase": phase,
        "storage_at": np.stack([i, j], axis=1).astype("<i4"),
        "storage": stage[i, j].astype("<f8"),
    }


def package(g, folder):
    data = base(g)
    n = len(g.case.clock)
    require(n == 336, "short issue")
    inputs = []
    for i in range(n):
        p = folder / f"{i:03d}.npy"
        require(p.is_file() and not p.is_symlink(), "unavailable day")
        x = np.load(p, allow_pickle=False)
        require(
            x.shape == (g.n_edge, 2) and x.dtype == np.dtype("<f4") and np.isfinite(x).all(),
            "bad flux",
        )
        inputs.append(x)
    data["change"] = np.stack(inputs)
    s = io.BytesIO()
    np.savez_compressed(s, **data)
    return s.getvalue()


def read(raw, expected_hash, expected, n):
    """Never expose a guessed clock or an unidentified ordering."""
    require(sha(raw) == expected_hash, "wrong digest")
    with np.load(io.BytesIO(raw), allow_pickle=False) as archive:
        require(
            set(archive.files) == set(expected) | {"change"}
            and len(archive.files) == 1 + len(expected),
            "unexpected archive members",
        )
        for k, v in expected.items():
            saved = archive[k]
            require(
                saved.shape == v.shape
                and saved.dtype == v.dtype
                and saved.tobytes() == v.tobytes(),
                "mismatched " + k,
            )
        changes = archive["change"]
        require(
            changes.shape == (len(expected["clock"]), n, 2)
            and changes.dtype == np.dtype("<f4")
            and np.isfinite(changes).all(),
            "invalid step",
        )
        changes.setflags(write=False)
    return changes


def fallback(raw, expected_hash, expected, n, original, enabled=True):
    """The caller owns the unchanged original. A missing or unidentified overlay is unavailable."""
    if not enabled:
        return original
    try:
        return read(raw, expected_hash, expected, n)
    except (ValueError, KeyError, OSError, TypeError, EOFError):
        return original


def fixtures(blob, data, digest, g):
    from dataclasses import replace

    from bounded import solve
    from reversal import switch
    from scipy.sparse import csr_matrix

    original = g.bay.state
    checks = {}
    for name, raw, token, enable in (
        ("disabled", blob, digest, False),
        ("missing", b"", digest, True),
        ("truncated", blob[:200], digest, True),
        ("other_hash", blob, "", True),
    ):
        checks[name] = fallback(raw, token, data, g.n_edge, original, enable) is original
    for key in ("clock", "source", "phase", "gains", "storage", "channels"):
        altered = dict(data)
        v = np.zeros_like(data[key])
        altered[key] = v
        checks[key] = fallback(blob, digest, altered, g.n_edge, original) is original
    check_case = g.case
    for k in ("depth", "clock", "ids", "normal"):
        arr = getattr(check_case, k).copy()
        arr.flat[0] = {"depth": 0.0, "clock": arr.flat[0] + 1, "ids": 999, "normal": float("nan")}[
            k
        ]
        try:
            switch(replace(check_case, **{k: arr}), "reverse")
            checks["reject_" + k] = False
        except ValueError:
            checks["reject_" + k] = True

    # No wet outlet, yet a nonzero forcing. A balanced zero perturbation remains valid.
    class Closed:
        B = csr_matrix([[1.0], [-1.0]])
        count = 2
        owners = np.array([0])
        open = slice(1, 1)

    checks["disconnected"] = solve(Closed, np.array([1.0, 0.0]), np.ones(1)) is None
    require(all(checks.values()), "fallback modified original")
    return checks
