"""Conservative longitudinal test bench. Distinct from production code."""

from dataclasses import dataclass

import numpy as np

from gd_flow import BIN, closures, hydro
from gd_source import AXES, X, save, values


@dataclass
class Result:
    t: np.ndarray
    sites: list
    measurements: np.ndarray
    outflux: np.ndarray
    passage: np.ndarray
    summary: dict


def run(
    grid,
    dx,
    across,
    velocity,
    source,
    probes,
    k,
    f=0.0,
    slow=1.0,
    tau=1.0,
    first=False,
    fraction=None,
    step=0.67,
):
    # Cell state is amount of dye in each mobile or retarded pathway,
    # NOT concentration. Explicitly account for changing areas when
    # mapping mass to samples and computing dispersive flux.
    cells = across.shape[1] - 1
    faces = np.arange(cells + 1) * dx
    assert np.allclose(np.diff(grid), BIN / 3600) and np.isclose(source.sum(), 1.0)
    assert np.all(across > 0) and np.all(source >= 0)
    names = list(probes)
    pos = np.array([probes[s] for s in names])
    target = np.rint(pos / dx).astype(int)
    assert np.all((target > 0) & (target < cells))
    frac = np.array([1 - f, f]) if f else np.ones(1)
    factors = np.array([(1 - f * slow) / (1 - f), slow]) if f else np.ones(1)
    assert np.isclose(np.dot(frac, factors), 1.0)
    launch = frac * factors
    if fraction is not None:
        assert f
        launch = np.array([1 - fraction, fraction])
    # TVD limiter and bounded explicit time step. Include the ratio of
    # face to cell area when estimating diffusive stability.
    aratio = (
        2 * np.maximum(across[:, :-1], across[:, 1:]) / (across[:, :-1] + across[:, 1:])
    )
    max_courant = (
        1.5 * np.max(abs(velocity)) * factors.max() + 2 * k * aratio.max() / dx
    )
    count = max(1, int(np.ceil(max_courant * BIN / (dx * step))))
    dt = BIN / count
    n = len(grid) - 1
    samples = np.zeros((1 + len(frac), n, len(names)))
    # 2-minute volumes at nearest grid face. Include both advective and
    # diffusive signed transport, never count unresolved random recrossing.
    thru = np.zeros((n, len(names)))
    exits = np.zeros(2)
    retain = np.zeros((n, len(names)))
    state = np.zeros((len(frac), cells))
    q = np.zeros((len(frac), cells + 1))
    slope = np.zeros_like(state)
    assert f == 0 or (0 < f < 1 and tau > 0 and 0 <= slow < 1)
    relax = (1 - np.exp(-dt / (2 * tau))) if f else 0.0

    def exchange(m):
        transfer = relax * (f * m[0] - (1 - f) * m[1])
        m[0] -= transfer
        m[1] += transfer

    def euler(m):
        # Minmod in line mass for nonuniform advection. Diffusion
        # responds to the gradient of concentration instead.
        if not first:
            dm = m[:, 1:] - m[:, :-1]
            slope[:, 1:-1] = (
                0.25
                * (np.sign(dm[:, :-1]) + np.sign(dm[:, 1:]))
                * np.minimum(abs(dm[:, :-1]), abs(dm[:, 1:]))
            )
        q[:, 1:-1] = (
            np.where(
                speed[:, 1:-1] >= 0, m[:, :-1] + slope[:, :-1], m[:, 1:] - slope[:, 1:]
            )
            * speed[:, 1:-1]
        )
        q[:, 0] = add + np.minimum(speed[:, 0], 0) * m[:, 0]
        q[:, -1] = np.maximum(speed[:, -1], 0) * m[:, -1]
        if k:
            c = m * inv
            q[:, 1:-1] += diff * (c[:, :-1] - c[:, 1:])
        return m + q[:, :-1] - q[:, 1:]

    worst = 0.0
    peak = 0.0
    for i in range(n):
        add = source[i] * launch / count
        speed = velocity[i][None, :] * factors[:, None] * (dt / dx)
        inv = 2.0 / (across[i, 1:] + across[i, :-1])
        diff = across[i, 1:-1] * (k * dt / dx**2)
        sample = state[:, target] + state[:, target - 1]
        # Accumulate both Runge-Kutta stages at each face so the
        # tracer budget can be checked section by section.
        total = np.zeros(cells + 1)
        for _ in range(count):
            if f:
                exchange(state)
            mid = euler(state)
            total += q.sum(axis=0) * 0.5
            state = 0.5 * (state + euler(mid))
            total += q.sum(axis=0) * 0.5
            if f:
                exchange(state)
            worst = min(worst, state.min(), mid.min())
        exits[0] += source[i] - total[0]
        exits[1] += total[-1]
        thru[i] = total[target]
        retain[i] = np.cumsum(state.sum(axis=0))[target - 1]
        peak = max(
            peak,
            np.max(
                np.abs(
                    thru[: i + 1].sum(axis=0)
                    + retain[i]
                    - source[: i + 1].sum()
                    + exits[0]
                )
            ),
        )
        sample += state[:, target] + state[:, target - 1]
        sample *= 0.25 / (across[i, target] * dx)
        samples[0, i] = sample.sum(axis=0)
        samples[1:, i] = sample / frac[:, None]
    error = abs(1.0 - exits.sum() - state.sum())
    assert max(peak, error) < 1e-8 and worst > -1e-14, (peak, error, worst)
    x = faces[:-1] + 0.5 * dx
    center = np.average(x, weights=state.sum(axis=0)) if state.sum() > 1e-14 else None
    variance = (
        np.average((x - center) ** 2, weights=state.sum(axis=0))
        if center is not None
        else None
    )
    info = {
        "k": k,
        "dt": dt,
        "dx": dx,
        "slow_fraction": f,
        "slow_scale": slow,
        "tau": tau if f else None,
        "back_exit": exits[0],
        "down_exit": exits[1],
        "remaining": state.sum(),
        "final_x": center,
        "final_x_variance": variance,
        "minimum": worst,
        "balance_error": error,
        "max_face_error": peak,
        "bias_m": dict(zip(names, faces[target] - pos, strict=True)),
    }
    return Result(0.5 * (grid[1:] + grid[:-1]), names, samples, thru, retain, info)


def inject(day, t, launch="trace"):
    obs = values(day, "R", "dye", t)
    peak = t[obs.argmax()]
    centroid = np.average(t, weights=obs)
    if launch == "trace":
        q = obs
    elif launch == "mean":
        assert day == "aug"
        q = values(day, "R", "dye", t + centroid - 12.075)
    elif launch == "early":
        assert day == "aug"
        q = values(day, "R", "dye", t + peak - 10.8)
    elif launch == "before":
        assert day == "aug"
        q = values(day, "R", "dye", t + centroid - 8.85)
    elif launch == "flux":
        q = obs * np.maximum(0, values(day, "R", "velocity", t))
    elif launch == "compact":
        q = np.exp(-0.5 * ((t - centroid) / 0.15) ** 2)
    else:
        raise ValueError(launch)
    return q / q.sum()


def simulation(
    day,
    flow="point",
    law="river",
    dx=30.0,
    source="trace",
    long=False,
    first=False,
    step=0.67,
    sensor=0.0,
    **kw,
):
    stretch = 13200.0 / X["C"] if long else 1.0
    faces = np.arange(0.0, 17000.0 * stretch + dx, dx)
    probes = {s: X[s] * stretch + sensor for s in AXES[day] if s != "R"}
    g, a, v = hydro(day, faces, flow, stretch=stretch, **kw)
    src = inject(day, 0.5 * (g[1:] + g[:-1]), source)
    z = closures()
    options = {}
    if law in ("memory", "path", "short", "long"):
        k = z["K"]["bed"]
        length = z["tau"] * {"short": 0.5, "long": 2.0}.get(law, 1.0)
        options = {"f": z["fraction"], "slow": z["slow"], "tau": length}
        if law == "path":
            options["fraction"] = 0.0
    elif law in ("bank", "wake", "legacy"):
        # Sensitivity to slow edge water. Two bands of four feet
        # each, or one 10 ft obstacle in the vicinity of Cherry.
        # Treat widths as upper bounds to stagnant area fraction.
        k = z["K"]["river"] if law != "legacy" else z["K"]["bed"]
        side = 8 / 72.5 if law != "wake" else 10 / 118
        options = {"f": side, "slow": 0.0, "tau": 1800.0 if law != "wake" else 5400.0}
    elif law == "none":
        k = 0.0
    else:
        k = z["K"][law]
    return run(g, dx, a, v, src, probes, k, first=first, step=step, **options)


def synthetic():
    # Exact moments of drift plus diffusion at a known time. Source
    # occupies the first 120 seconds, with a single modelled crossing.
    z = {}
    for reverse in (False, True):
        t = np.arange(0, 3 + 1 / 120, 1 / 30)
        for dx in (60.0, 30.0, 15.0):
            for first in (False, True):
                for k in (0.0, 6.0):
                    n = len(t) - 1
                    a = np.full((n, int(5500 / dx) + 1), 25.0)
                    u = np.full_like(a, 0.36)
                    if reverse:
                        u[60:] = -0.36
                    source = np.zeros(n)
                    source[0] = 1.0
                    out = run(t, dx, a, u, source, {"x": 1900.0}, k, first=first)
                    row = out.summary
                    final = 0.36 * (BIN * (30 if reverse else 90) - 60)
                    expected = 2 * k * (BIN * n - 60) + (0.36 * BIN) ** 2 / 12
                    row.update(
                        reverse=reverse,
                        first=first,
                        expected_x_m=final,
                        expected_var_m2=expected,
                        error_x=row["final_x"] - final,
                        apparent_extra_k=(row["final_x_variance"] - expected)
                        / (2 * (BIN * n - 60)),
                        pos=out.outflux.clip(min=0).sum(),
                        neg=-out.outflux.clip(max=0).sum(),
                    )
                    z[f"{reverse}-{dx}-{first}-{k}"] = row
    save("synthetic", z)


if __name__ == "__main__":
    synthetic()
