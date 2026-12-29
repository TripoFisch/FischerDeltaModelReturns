"""Project fixed meter responses to open-channel cycles using kinetic energy.

This calculation conserves continuity to roundoff. It deliberately exposes
the separate momentum demand. Only use the first forecast after warm-up.
"""

import os, sys, json
from dataclasses import replace
from pathlib import Path
from contextlib import chdir
import numpy as np
from fdmr_plugins.dsm2.network import read as readnet
import loop_pressure as loop
from local_trials import start, rt
from coupled import HIST, package
from meter_ec import digest
from meter_tides import CHANNEL
from sherman import SCR, HERE, save

RULES = {
    "samecycle": ("equal", 0, 0.0),
    "paircycle": ("equal", 1, 0.0),
    "halfcycle": ("equal", 0.5, 0.0),
    "costcycle": ("equal", 1, 1.0),
    "phasecycle": ("phase", 1, 0.0),
    "dailycycle": ("dayphase", 1, 0.0),
    "starcycle": ("astrohalf", 1, 0.0),
}


def matrix(C, sel, inertia, price=0.0):
    # Solutions in physical units. R maps a source head on each active
    # section to its minimum-cost closed circulation.
    R = C @ np.linalg.solve((C.T * inertia) @ C, C[sel].T)
    M = R[sel]
    rank = int(np.linalg.matrix_rank(M))
    if price:
        # One extra diagonal self-impedance of each constraint.
        M = M + price * np.diag(np.diag(M))
    X = R @ np.linalg.pinv(M, hermitian=True)
    if rank == len(sel) and not price:
        np.testing.assert_allclose(X[sel], np.eye(rank), rtol=0, atol=1e-9)
    return X, rank


def setup(c):
    folder = package(c) / ("20261119T1200Z-asof" if c == "nov19" else "run")
    net, _ = readnet(folder / "output/hist_fc_mss.h5", 100, 4)
    st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock, *_ = st
    m = len(net.channels)
    assert net.channel_ids == g.channel_ids[:m]
    N, B = loop.basis(g.net.up[:m], g.net.down[:m])
    target = np.array([g.channel_ids.index(k) for k in CHANNEL])
    # Disjoint blocks are admissible. Bridges have zero response.
    idx = np.flatnonzero(N.any(1))
    C = N[idx]
    sel = np.array([np.flatnonzero(idx == j)[0] for j in target])
    L, n, A, R = loop.factors(net, idx, w.volume[i - 299 : last + 1, idx].astype(float))
    inertia = L / A[:300].mean(0)
    ids = np.array(net.channel_ids)[idx]
    choices = {}
    rawhash = json.loads((HERE / f"{c}-current-check.json").read_text())
    for ch in CHANNEL:
        with np.load(SCR / f"{c}-current{ch}.npz") as f:
            np.testing.assert_array_equal(f["t"], clock[i + 1 :] - 150)
            for key in ("solver", *sorted(set(k for k, s, p in RULES.values()))):
                assert digest(f[key]) == rawhash[str(ch)]["sha256"][key]
                choices.setdefault(key, []).append(f[key])
    q = w.flow[i + 1 :, idx].astype(float).mean(2)
    choices = {k: np.array(v).T for k, v in choices.items()}
    volume = w.volume[i + 1 :, idx].astype(float)
    return (
        st,
        proof,
        obs,
        (
            C,
            B[:, idx],
            idx,
            ids,
            sel,
            inertia,
            L,
            n,
            A[300:],
            R[300:],
            q,
            volume,
            choices,
        ),
    )


def prescribe(c, arm, arrays):
    C, B, idx, ids, sel, inertia, L, n, A, R, q, vol, choices = arrays
    method, strength, cost = RULES[arm]
    X, rank = matrix(C, sel, inertia, cost)
    D = choices[method] - choices["solver"]
    dq = (D * strength) @ X.T
    assert np.isfinite(dq).all() and np.max(abs(B @ dq.T)) < 1.0e-8
    drift = abs(dq.sum(0) * 300).max()
    assert drift < 1.0e-3
    Q = q + dq
    V = Q / A
    delta = dq / A
    # Linear acceleration plus the full nonlinear Manning friction
    # difference. Equivalent local head demand in metres.
    step = np.diff(dq, axis=0, prepend=np.zeros((1, len(L))))
    accel = L * step / (9.80665 * A * 300)
    head = L * n**2 * (abs(V) * V - abs(q / A) * q / A) / R ** (4 / 3)
    drag = head + accel
    work = 1000 * 9.80665 * 300 * np.sum(abs(drag * Q))
    energy = 0.5 * 1000 * np.sum(vol * delta**2, axis=1)
    k = np.unravel_index(np.argmax(abs(delta)), delta.shape)
    d = dict(
        rank=rank,
        n_cycles=C.shape[1],
        n_changed=int((abs(dq).max(0) > 1.0e-8).sum()),
        drift_m3=drift,
        maximum_node=float(abs(B @ dq.T).max()),
        section_ids=ids[sel].tolist(),
        peak_added_m_s=float(abs(delta[k])),
        at=int(ids[k[1]]),
        prior_m_s=float(abs(q / A).max()),
        after_m_s=float(abs(V).max()),
        absolute_work_J=work,
        mean_work_per_25h_J=work * 300 / len(dq),
        kinetic_J=energy.max(),
        max_demand_m=float(abs(drag).max()),
        peak_cost_at=int(ids[np.unravel_index(abs(drag).argmax(), drag.shape)[1]]),
        residual=float(abs(dq[:, sel] - D * strength).max()),
        change=digest(dq),
    )
    d["transport_ok"] = bool(
        abs(delta).max() <= max(1.0, abs(q / A).max())
        and abs(V).max() <= 1.5 * abs(q / A).max()
    )
    np.savez_compressed(
        SCR / f"{c}-{arm}-constraint.npz",
        before=choices["solver"],
        after=choices["solver"] + dq[:, sel],
        ids=ids,
        delta=dq[:, sel],
        map=X,
    )
    return idx, dq, d


def reference(c):
    from scipy.sparse.csgraph import dijkstra

    st, _, _, arrays = setup(c)
    g = st[2]
    C, B, idx, ids, sel, inertia, L, n, A, R, q, volume, choices = arrays
    keep = {}
    for arm in RULES:
        _, _, keep[arm] = prescribe(c, arm, arrays)
        print(
            c,
            arm,
            keep[arm]["rank"],
            keep[arm]["at"],
            round(keep[arm]["peak_added_m_s"], 3),
            keep[arm]["transport_ok"],
            flush=True,
        )
    # Network length along ordinary channels, no shortcuts across gates.
    net = np.full((B.shape[0], B.shape[0]), np.inf)
    for j, distance in enumerate(g.net.length[: int(idx.max() + 1)]):
        u, v = g.net.up[j], g.net.down[j]
        net[u, v] = net[v, u] = min(net[u, v], distance)
    dist = dijkstra(net, directed=False)
    centers = np.where(abs(B[:, sel]).T)[1].reshape(len(sel), 2)
    separation = []
    for a, u in enumerate(centers):
        separation.append(
            [
                0.0
                if b == a
                else float(dist[np.ix_(u, v)].min() + 0.5 * (L[sel[a]] + L[sel[b]]))
                for b, v in enumerate(centers)
            ]
        )
    pred = {}
    for method in ["equal", "phase"]:
        candidate = choices["solver"].copy()
        for k in range(len(sel)):
            left = np.arange(len(sel)) != k
            X, rank = matrix(C, sel[left], inertia)
            d = (choices[method] - choices["solver"])[:, left] @ X.T
            assert abs(B @ d.T).max() < 1.0e-8 and abs(d.sum(0) * 300).max() < 1.0e-3
            candidate[:, k] += d[:, sel[k]]
        pred[method] = candidate
    np.savez_compressed(SCR / f"{c}-heldcycle.npz", **pred)
    save(
        c + "-cycle-proof.json",
        dict(
            cases=keep, target_m=separation, loo={k: digest(x) for k, x in pred.items()}
        ),
    )


def simulate(c, arm):
    st, proof, obs, arr = setup(c)
    w, src, g, i, last, tr, clock, *_ = st
    idx, dq, record = prescribe(c, arm, arr)
    ref = json.loads((HERE / (c + "-cycle-proof.json")).read_text())["cases"][arm]
    assert record["transport_ok"] and record["change"] == ref["change"]
    flow = w.flow.astype(float)
    flow[i + 1 :, idx] += dq[:, :, None]
    np.testing.assert_allclose(
        np.diff(flow, axis=2), np.diff(w.flow.astype(float), axis=2), atol=1e-10, rtol=0
    )
    if arm == "samecycle":
        np.testing.assert_array_equal(flow, w.flow)
    low = float("inf")

    def audit(j, qa, *_):
        nonlocal low
        for v in (qa.c, qa.cp, qa.cn):
            assert np.isfinite(v).all()
            low = min(low, float(v.min()))

    rr, y, _, b = rt.qd.run(
        replace(w, flow=flow), src, g, i, last, obs, every=3, start=tr, tally=audit
    )
    notes = rt.validate(c, st, proof, rr, y, b, low)
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(clock[rr], z["t"])
        record["largest"] = float(abs(y - z["y"]).max())
        if arm == "samecycle":
            assert record["largest"] < 1.0e-5
    record.update(notes)
    save(f"{c}-{arm}-trial.json", record)
    np.savez_compressed(SCR / f"{c}-{arm}.npz", t=clock[rr], y=y)
    print(c, arm, record["largest"], record["residual"], flush=True)


if __name__ == "__main__":
    c = sys.argv[1]
    with chdir(HIST / c):
        if sys.argv[2] == "diagnose":
            reference(c)
        else:
            for a in sys.argv[2:]:
                simulate(c, a)
