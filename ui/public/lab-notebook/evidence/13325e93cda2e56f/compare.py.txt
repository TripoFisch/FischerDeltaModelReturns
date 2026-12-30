"""Check the decoded transfers against the original flow, not the unrounded candidate."""

import json
import sys
from pathlib import Path

import numpy as np
from archive import read
from packet import decode, encode, reconstruct
from system import System
from trial import changed, routing, stats


def fields(g, w, a, b):
    # Keep the order used in System.add. The two dry floodplains have no active transfer.
    assert all(not np.any(v[a:b]) for v in w.basin_flow)
    return np.column_stack(
        [
            w.flow[a:b, :, 0],
            -w.flow[a:b, :, 1],
            w.opening_flow[a:b],
            np.where(np.asarray(g.qext_pool, bool)[None, :], w.qext[a:b], -w.qext[a:b]),
        ]
    )


def days(start, n):
    i = 0
    while i < n:
        t = start + 900 * i
        end = min(n, i + 96 - (t % 86400) // 900)
        yield slice(i, end), t
        i = end


def shares(s, q):
    s.route = s.forward
    forward = changed(s, q).max(axis=1)
    s.route = s.backward
    back = changed(s, -q).max(axis=1)
    s.route = s.forward
    return forward, back


def guard(s, q, new, residual):
    nodes = s.node_event.copy()
    if new:
        f, r = shares(s, q)
        nodes[:, : s.n] |= (f > 0.01) | (r > 0.01)
        wrong = (np.sign(s.reference) != np.sign(q)).any(axis=1)
        nodes |= (s.junction @ wrong.T).T > 0
    else:
        nodes[:, : s.n] |= changed(s, q).max(axis=1) > 0.01
    if residual:
        # Restore the entire joint state before propagating the storage guard.
        err = (s.graph @ (q - s.reference).reshape(-1, q.shape[-1]).T).T
        nodes[:, : s.n] |= (
            abs(err).reshape(s.count, 3, -1).max(axis=1) > 0.0005
        ) & ~s.boundary
    volume = s.vsmall[1:].reshape(s.count, 3, -1)
    restore_steps = 0
    while True:
        flags = nodes[:, s.groups]
        mixed = np.where(flags[:, None, :], s.reference, q)
        diff = s.balance(mixed) - s.basevolume
        bad = (abs(diff) > 0.001 * np.maximum(volume, 1e-9)) | (
            (volume > 0) != (volume + diff > 0)
        )
        bad |= (s.basevolume + volume > 0) & (s.basevolume + volume + diff <= 0)
        if not bad.any():
            break
        faces = (s.links.T @ bad.any(axis=1).T).T > 0
        restore = (s.junction @ faces.T).T > 0
        assert np.any(restore & ~nodes)
        nodes |= restore
        restore_steps += 1
    return flags, restore_steps


def score(s, q, k):
    out = stats(s, q, k)
    s.route = s.backward
    reverse = changed(s, -q)
    s.route = s.forward
    out.update(
        peak_reverse=float(reverse.max()), reverse_over_1pp=int((reverse > 0.01).sum())
    )
    return out


def run(root, out, day):
    g, w, cuts = read(root, day)
    s = System(g, w, cuts)
    ref = s.reference
    assert np.array_equal(ref, ref.astype("f4"))
    start = int(w.t0 + cuts[0] * w.dt)
    a = fields(g, w, int(cuts[0]), int(cuts[-1]) + 1)
    ids = np.flatnonzero(np.any(a != 0, axis=0))
    assert np.array_equal(a[:, ids], s.q)
    np.savez(out / (day + "-index.npz"), ids=ids, cuts=cuts)
    del a
    s.forward = routing(s, ref)
    s.backward = routing(s, -ref)
    s.route = s.forward
    cal = list(days(start, s.count))
    comparisons = {}
    info = s.info()
    info.update(
        days=len(cal),
        gross=float(300 * abs(ref).sum()),
        active_quarters=int(s.event.size),
    )
    t = (np.arange(3)[None, :, None] + 0.5) / 3
    for mode in ("sample", "full", "flat", "slope", "limited", "curve"):
        cost = {k: [] for k in ("direct", "planes")}
        k = iterations = 0
        flags = None
        if mode in ("flat", "slope", "limited", "curve"):
            estimate = np.empty_like(ref)
            for sl, _ in cal:
                estimate[sl] = reconstruct(
                    s.mean[sl, 0].astype("f4"), mode != "flat", mode == "curve"
                )
            if mode != "limited":
                comparisons[mode + "_only"] = score(s, estimate, 0)
            flags, iterations = guard(
                s, estimate, mode != "flat", mode in ("limited", "curve")
            )
            k = int(flags.sum())
            estimate = np.where(flags[:, None, :], ref, estimate)
        elif mode == "sample":
            estimate = ref[:, -1:, :]
        else:
            estimate = ref
            k = s.event.size
        outq = np.empty_like(estimate, dtype="f4")
        for sl, when in cal:
            for plane, label in enumerate(cost):
                buf = encode(
                    ref[sl],
                    flags[sl] if flags is not None else None,
                    ids,
                    when,
                    mode,
                    plane,
                )
                cost[label].append(len(buf))
                tick, index, q = decode(buf)
                assert when == tick and np.array_equal(ids, index)
                assert np.array_equal(q, estimate[sl])
                outq[sl] = q
        if mode == "sample":
            actual = s.q[:-1:3, None, :] * (1 - t) + outq * t
        else:
            if mode in ("flat", "slope", "limited", "curve"):
                np.save(out / (day + "-" + mode + ".npy"), outq)
            actual = outq.astype(float)
        r = score(s, actual, k)
        r.update(
            passes=iterations,
            bytes={label: sum(cost[label]) for label in cost},
            daily=cost,
        )
        comparisons[mode] = r
        print(
            day, mode, k, r["bytes"], r["peak_reverse"], r["sign_conflicts"], flush=True
        )
        del actual, estimate, outq
    return {"start": day, "setup": info, "tests": comparisons}


if __name__ == "__main__":
    out = Path(sys.argv[2])
    day = sys.argv[3]
    r = run(Path(sys.argv[1]), out, day)
    (out / (day + ".json")).write_text(json.dumps(r, indent=2, allow_nan=False) + "\n")
