"""Linearized tidal response with independent storage in every ordinary channel.

All lengths and elevations in m. Node signs are positive outflow, positive
series head drives downstream discharge in the native direction. A fixed outer
stage can exchange water. No variable flux through a gate or a pump.
"""

from admittance import (
    CHANNEL,
    G,
    HERE,
    SCR,
    area_at as area_at,
    connected_components,
    csr_matrix,
    diags,
    digest,
    history as history,
    json,
    np,
    package as package,
    readnet as readnet,
    save,
    splu,
)
from current import auxiliary, data, CASES, csv_rows
from meter_pair import compare
from stress_flow import coeff
from scipy.optimize import lsq_linear

HOURS = np.array([12.4206012, 23.93447])


def system(s, period, storage=True):
    w = 2 * np.pi / (period * 3600)
    up, dn = s["up"], s["down"]
    m = len(up)
    n = 1 + max(max(up), max(dn))
    mid = n + np.arange(m)
    B = csr_matrix(
        (
            np.tile([1.0, -1.0], 2 * m),
            (
                np.stack([np.r_[up, mid], np.r_[mid, dn]], axis=1).ravel(),
                np.repeat(np.arange(2 * m), 2),
            ),
        ),
        shape=(n + m, 2 * m),
    )
    storage_area = np.r_[np.zeros(n), s["L"] * s["W"]] * storage
    drag = 2 * s["L"] * s["n"] ** 2 * s["amp"] / (s["A"] ** 2 * s["R"] ** (4 / 3))
    inertia = s["L"] / (s["A"] * G)
    Z = drag + 1j * w * inertia
    Y = diags(np.tile(2 / Z, 2))
    # A total of one metre of extra driving head spread over the two halves.
    E = np.zeros((m, 4))
    E[s["pt"]] = np.eye(4) / 2
    F = np.vstack([E, E])
    lhs = (B @ Y @ B.T + diags(1j * w * storage_area)).tocsc()
    keep = np.ones(n + m, bool)
    keep[s["refs"]] = False
    k, labels = connected_components(B @ B.T, directed=False)
    for j in range(k):
        nodes = np.where(labels == j)[0]
        if keep[nodes].all() and not storage_area[nodes].any():
            keep[nodes[0]] = False
    rhs = -B @ (Y @ F)
    v = np.zeros_like(rhs)
    lu = splu(lhs[keep, :][:, keep])
    v[keep] = lu.solve(rhs[keep])
    assert abs(lu.solve(0 * rhs[keep])).max() == 0
    q = Y @ (B.T @ v + F)
    residual = B @ q + (1j * w * storage_area)[:, None] * v
    relative = abs(residual[keep]).max() / abs(q).max()
    assert relative < 1e-8
    np.testing.assert_allclose(
        (1j * w * storage_area) @ v, residual[~keep].sum(0), atol=1e-6
    )
    # Completely sealed ends in an isolated reach. Its center stores water
    # but no internal steady or periodic discharge is possible at either end.
    bb = np.array([[1, 0], [0, -1], [-1, 1.0]])
    mass = np.array([0.0, 0.0, storage_area[n]])
    if mass[-1]:
        y = 2 / Z[0]
        vv = np.linalg.solve(
            y * bb @ bb.T + np.diag(1j * w * mass), -y * bb @ np.ones(2)
        )
        assert abs(bb.T @ vv + 1).max() < 1e-8
    else:
        np.testing.assert_allclose(q[:m], q[m:], atol=1e-5)
    p = s["pt"]
    f = s["frac"][:, None]
    return dict(
        M=(1 - f) * q[p] + f * q[p + m],
        q=q,
        v=v[n:],
        drag=drag[p],
        inertia=1j * w * inertia[p],
        residual=relative,
        condition=np.linalg.cond((1 - f) * q[p] + f * q[p + m]),
        trunk=residual[~keep].sum(0),
        n_islands=int(k),
    )


def times(h):
    return np.exp(2j * np.pi * h[:, None] / HOURS[None, :])


def modes(t, q):
    ok = np.isfinite(q)
    T = times(t)
    X = np.column_stack([np.ones(len(t)), (t - t.mean()) / 24, T.real, -T.imag])
    assert np.sum(ok) > 120
    coef = np.linalg.lstsq(X[ok], q[ok], rcond=None)[0]
    return coef[2:4] + 1j * coef[4:]


def penalties(sys, prior, observed, kind, omit):
    use = np.arange(4) != omit
    answer = []
    xs = []
    for k, a in enumerate(sys):
        M = a["M"][np.ix_(use, use)]
        desired = observed[k, use] - prior[k, use]
        Q = prior[k, use]
        drag = a["drag"][use] * Q
        acc = a["inertia"][use] * Q
        drive = np.linalg.solve(M, desired)
        scale = np.maximum(np.hypot(abs(drag), abs(acc)), 1.0e-8)
        if kind in ("loose", "tight"):
            sigma = (0.03 if kind == "tight" else 0.10) * np.maximum(abs(Q), 1e-6)
            R = M * scale[None, :] / sigma[:, None]
            drive = scale * np.linalg.solve(
                R.conj().T @ R + np.eye(len(Q)), R.conj().T @ (desired / sigma)
            )
        xs.append((M, desired, drag, acc))
        v = np.zeros(4, complex)
        v[use] = drive
        answer.append(v)
    if kind in ("both", "free", "friction", "inertial"):
        # One parameter pair per channel shared by both frequencies.
        X = []
        Y = []
        for M, d, drag, acc in xs:
            # Multiplicative change in a positive impedance opposes flow.
            A = -M @ np.c_[np.diag(drag), np.diag(acc)]
            X.extend([A.real, A.imag])
            Y.extend([d.real, d.imag])
        X = np.vstack(X)
        y = np.hstack(Y)
        n = use.sum()
        active = np.tile(
            np.array([kind != "inertial", kind != "friction"])[:, None], (1, n)
        ).ravel()
        beta = np.zeros(2 * n)
        beta[active] = lsq_linear(
            X[:, active], y, bounds=(-0.999 if kind != "free" else -np.inf, np.inf)
        ).x
        for k, (_, d, drag, acc) in enumerate(xs):
            answer[k][use] = -np.c_[np.diag(drag), np.diag(acc)] @ beta
        bounds = [float(np.min(1 + beta)), float(np.max(1 + beta))]
    else:
        bounds = [None, None]
    return answer, bounds


def run(c, db, reports, screen):
    with np.load(SCR / f"{c}-admittance.npz") as p:
        s = dict(p)
    i = int(s["i"])
    t = s["t"]
    issue = t[i]
    phase = np.arange(-287, 1) / 4
    history = issue + phase * 3600
    q = s["raw"]
    prior = []
    observed = []
    masks = []
    rec = json.loads((HERE / f"{c}-current-check.json").read_text())
    for j, ch in enumerate(CHANNEL):
        x = np.interp(history, t[1 : i + 1] - 150, q[1 : i + 1, j])
        z = np.array([db[ch].get(v, [np.nan])[0] for v in history])
        co = coeff(x, z)
        assert co is not None
        p = modes(phase, x)
        prior.append(p)
        observed.append(p * (co[0] + 1j * co[1] * HOURS[0] / HOURS))
        masks.append(int(np.isfinite(z).sum()))
    prior = np.array(prior).T
    observed = np.array(observed).T
    target = t[i + 3 :: 3]
    h = (target - issue) / 3600
    # Pre-issue modal pressure only. Leave the original boundary and transfer intact.
    T = times(h)
    x = np.array([np.interp(target, t[i + 1 :] - 150, v) for v in q[i + 1 :].T]).T
    forecasts = dict(solver=x)
    metadata = dict(meter_support=masks)
    for storage in [True, False]:
        waves = [system(s, k, storage) for k in HOURS]
        metadata["mobile" if storage else "rigid"] = [
            dict(
                residual=v["residual"],
                condition=v["condition"],
                n_components=v["n_islands"],
            )
            for v in waves
        ]
        for kind in (
            [
                "exact",
                "tidalone",
                "loose",
                "tight",
                "both",
                "free",
                "inertial",
                "friction",
            ]
            if storage
            else ["locked"]
        ):
            hold = x.copy()
            for omit in range(-1, 4):
                a, b = penalties(waves, prior, observed, kind, omit)
                if kind == "tidalone":
                    a[1] *= 0

                def modes_here(key):
                    return np.array([u[key] @ head for u, head in zip(waves, a)])

                delta = (T @ modes_here("M")).real
                if omit < 0:
                    forecasts[kind] = x + delta
                else:
                    hold[:, omit] += delta[:, omit]
                velocity = abs(modes_here("q")).sum(0) / np.tile(s["A"], 2)
                stage = abs(modes_here("v")).sum(0)
                j = int(np.argmax(velocity)) % len(stage)
                flow = abs(modes_here("trunk")).sum()
                screen.append(
                    dict(
                        case=c,
                        arm=kind,
                        excluded=int(list(CHANNEL)[omit]) if omit >= 0 else None,
                        min_factor=b[0],
                        max_factor=b[1],
                        velocity_bound=velocity.max(),
                        max_at=int(s["rows"][j]),
                        cut_bound=max(velocity[np.tile(s["rows"], 2) == 333]),
                        stage_bound=stage.max(),
                        stage_at=int(s["rows"][stage.argmax()]),
                        pressure_bound=abs(np.array(a)).sum(0).max(),
                        external_flow_bound=flow,
                        fit_error=np.linalg.norm((observed - prior) - modes_here("M")),
                        correction_rms=np.mean(delta**2) ** 0.5,
                    )
                )
            forecasts[kind + "omit"] = hold
    metadata["outputs"] = {k: digest(v) for k, v in forecasts.items()}
    save(c + "-pressure-solve.json", metadata)
    for j, (ch, site) in enumerate(CHANNEL.items()):
        auxiliary(
            c,
            site,
            target,
            rec[str(ch)],
            db[ch],
            {k: v[:, j] for k, v in forecasts.items()},
            reports,
        )
    print(c, flush=True)


if __name__ == "__main__":
    reports = []
    screen = []
    db = data()
    for c in CASES:
        run(c, db, reports, screen)
    csv_rows("pressure-screen", screen)
    csv_rows("meter-score-pressure", reports)
    compare("pressure")
