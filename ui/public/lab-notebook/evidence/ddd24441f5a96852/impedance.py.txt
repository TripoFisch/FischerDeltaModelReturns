"""Only solve for changes to circulation. Never change storage or net nodal flow."""

from pathlib import Path
from unittest.mock import patch
import sys

import numpy as np

import loop_pressure as base
import loop_trial

UNSTEADY = ("memoryhead", "memorycarry", "memorypath")
RETURN = ("returnfull", "returnstatic", "returndynamic")
FIXED = ("fixedlinear", "fixedquadratic", "fixedinertia")
ALL = (*UNSTEADY, *RETURN, *FIXED)


def oscillation(x, dt):
    """Current less the previous low-pass level, continuously initialized."""
    alpha = -np.expm1(-dt * 2 * np.pi / (12.4206 * 3600.0))
    trend = x[0].copy()
    delta = np.empty_like(x)
    for j, row in enumerate(x):
        delta[j] = row - trend
        trend += alpha * delta[j]
    return delta


def correct(C, q, L, extra, n, A, R, dt, arm):
    assert arm in ALL
    now = q[300:]
    weight = n**2 * L / (A * A * R ** (4.0 / 3.0))
    mass = L / (9.81 * A * dt)
    rough = weight * extra / L
    more = mass * extra / L
    surge = now - base.trailing(q)
    accel = now - q[299:-1]
    local = weight * 2 * abs(now)
    d = rough * 2 * abs(now)
    if arm in UNSTEADY:
        force = rough * oscillation(q * abs(q), dt)[300:]
        if arm == "memorypath":
            force += more * accel
            mass += more
    elif arm in RETURN:
        if arm == "returnfull":
            force = rough * now * abs(now)
        else:
            force = rough * surge * abs(surge)
            d = rough * 2 * abs(surge)
    else:
        # The calibration uses only water up to the issue time.
        speed = abs(q[:300]).mean(0)
        local = weight * 2 * speed
        d = rough * 2 * speed
        if arm == "fixedlinear":
            force = d * surge
        elif arm == "fixedquadratic":
            force = rough * (now * abs(now) - base.trailing(q * abs(q)))
        else:
            force = more * accel
            mass += more
            d *= 0.0
    carry = arm in ("memorycarry", "memorypath", "returndynamic")
    z = mass + local + d
    assert np.isfinite(z).all() and z.min() > 0.0
    out = np.zeros_like(now)
    if arm in FIXED:
        # A single SPD factorization for the entire sequence of right sides.
        z0 = z[0]
        mat = (C.T * z0) @ C
        coef = np.linalg.solve(mat, -(C.T @ force.T))
        out = (C @ coef).T
    else:
        for j in range(len(out)):
            out[j] = base.project(
                C, z[j], force[j], out[j - 1], mass[j] if carry else 0.0
            )
    old = out.sum(axis=0)
    if arm in RETURN:
        out = oscillation(np.vstack([np.zeros(len(L)), out]), dt)[1:]
    work = (force * out).sum()
    assert np.isfinite(out).all() and np.min(local + d) >= 0.0
    return out, dict(
        max_abs=abs(out).max(),
        head_work=work,
        mean_load_change=(rough * now * abs(now) * out).sum(),
        projected_m3_before=dt * np.linalg.norm(old),
        projected_m3_after=dt * np.linalg.norm(out.sum(axis=0)),
        dissipation=((local + d) * out**2).sum(),
    )


def trial(pkg, c, arms):
    state, *_ = loop_trial.start(c)
    w, _, g, i = state[:4]
    water = w.volume[i - 299 : i + 1].astype(float)
    original = base.factors
    del state, w

    def fixed(net, idx, vol):
        assert g.channel_ids[: len(net.channels)] == net.channel_ids
        return original(net, idx, water[:, idx].mean(axis=0, keepdims=True))

    with patch.object(base, "correction", correct):
        normal = [a for a in arms if a not in FIXED]
        frozen = [a for a in arms if a in FIXED]
        if normal:
            loop_trial.trial(pkg, c, normal)
        if frozen:
            with patch.object(base, "factors", fixed):
                loop_trial.trial(pkg, c, frozen)


def synthetic():
    q = np.full((361, 3), 4.0)
    C = np.ones((3, 1))
    for a in ALL:
        area = np.full((1 if a in FIXED else 61, 3), 300.0)
        out, _ = correct(
            C,
            q,
            np.full(3, 2000.0),
            np.array([100.0, 0.0, 0.0]),
            np.full(3, 0.025),
            area,
            area / 30.0,
            300.0,
            a,
        )
        if a != "returnfull":
            np.testing.assert_array_equal(out, 0.0)
        else:
            assert np.all(abs(out[-1]) < abs(out[0]))
    print("constant-flow tests passed")


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) > 1:
        trial(Path(sys.argv[1]), sys.argv[2], sys.argv[3:] or ALL)
