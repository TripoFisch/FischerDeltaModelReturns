"""Can a local lag be respected without imposing a full flow change on a cut?"""

import sys, os
import numpy as np
from contextlib import chdir
from unittest.mock import patch
import closed_current as cr
from coupled import HIST
from sherman import SCR, HERE, save

RULES = {
    "nomotion": ("equal", 0, 0.0),
    "slackcost": ("phase", 1, 1.0),
    "softcost": ("phase", 1, 4.0),
    "selfcost": ("phase", 1, 5.0),
    "frictioncost": ("phase", 1, 6.0),
    "speedcost": ("phase", 1, 7.0),
    "bothcost": ("phase", 1, 8.0),
}
original = cr.matrix


def solve(arr):
    C, B, idx, ids, sel, inertia, L, n, A, R, q, vol, choices = arr

    def matrix(C, sel, mass, price=0.0):
        if price <= 1:
            return original(C, sel, mass, price)
        relevant = mass
        if price in (6.0, 8.0):
            relevant = mass * resistance
        if price == 7.0:
            relevant = mass**2 / L
        response = C @ np.linalg.solve((C.T * relevant) @ C, C[sel].T)
        M = response[sel]
        rank = int(np.linalg.matrix_rank(M))
        if price == 4.0:
            M = M + 4 * np.diag(np.diag(M))
        if price == 5.0:
            M = M + np.diag(1 / mass[sel])
        if price == 8.0:
            M = M + np.diag(np.diag(M))
        return response @ np.linalg.pinv(M, hermitian=True), rank

    return matrix


def pressure(st, arr):
    import loop_pressure as loop
    from fdmr_plugins.dsm2.network import read
    from coupled import package

    C, B, idx, ids, sel, inertia, L, n, A, R, q, vol, choices = arr
    folder = package(case) / ("20261119T1200Z-asof" if case == "nov19" else "run")
    net, _ = read(folder / "output/hist_fc_mss.h5", 100, 4)
    w, _, g, i = st[:4]
    p = slice(i - 299, i + 1)
    _, _, area, radius = loop.factors(net, idx, w.volume[p, idx].astype(float))
    u = np.median(abs(w.flow[p, idx].mean(2)) / area, axis=0)
    friction = 2 * 9.80665 * n**2 * u / radius.mean(0) ** (4 / 3)
    rate = 2 * np.pi / (12.4206012 * 3600)
    return np.hypot(friction, rate)


def isolate(c, arr):
    C, B, idx, ids, sel, inertia, L, n, A, R, q, vol, choices = arr
    p = int(np.flatnonzero(ids == 333)[0])
    entries = {}
    for k, t in enumerate(sel):
        for include in [True, False]:
            keys = (
                np.array([k]) if include else np.flatnonzero(np.arange(len(sel)) != k)
            )
            X, _ = original(C, sel[keys], inertia)
            for a in ("amp", "phase", "derivative"):
                D = choices["phase"] - choices["solver"]
                gain = np.array([s["motion"]["phase"][0]["gain"] for s in details])
                from current import mean, pivot

                y = choices["solver"]
                aligned = np.array(
                    [(v - 1) * pivot(z - mean(z)) for z, v in zip(y.T, gain)]
                ).T
                if a == "amp":
                    D = aligned
                elif a == "derivative":
                    D = D - aligned
                d = D[:, keys] @ X.T
                assert abs(B @ d.T).max() < 1e-8
                dv = abs(d / A)
                entries[str(ids[t]) + ("-only" if include else "-omit") + "-" + a] = (
                    dict(
                        peak=float(dv.max()),
                        cut=float(dv[:, p].max()),
                        where=int(ids[np.unravel_index(dv.argmax(), dv.shape)[1]]),
                    )
                )
    save(c + "-local-motion.json", entries)


if __name__ == "__main__":
    import json

    case = sys.argv[1]
    with chdir(HIST / case):
        st, _, _, arr = cr.setup(case)
        resistance = pressure(st, arr)
        source = json.loads((HERE / (case + "-current-check.json")).read_text())
        details = [source[str(k)] for k in cr.CHANNEL]
        if sys.argv[2] == "diagnose":
            isolate(case, arr)
        save_before = cr.save

        def save2(file, values):
            save_before(file.replace("-cycle-proof", "-soft-proof"), values)

        class Sub:
            # Only the check file is redirected. No change of forecast data.
            def __truediv__(self, name):
                return HERE / name.replace("-cycle-proof", "-soft-proof")

        with (
            patch.object(cr, "RULES", RULES),
            patch.object(cr, "matrix", solve(arr)),
            patch.object(cr, "save", save2),
            patch.object(cr, "HERE", Sub()),
        ):
            if sys.argv[2] == "diagnose":
                cr.reference(case)
            else:
                for a in sys.argv[2:]:
                    cr.simulate(case, a)
