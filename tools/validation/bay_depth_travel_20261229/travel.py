"""A moving supply signal must reach the gauge before it moves the estimate."""

import numpy as np
from clocks import entire, matrices
from engine import TRAIN, N, good, last
from gradient import chord
from reservoir import data
from stage import generation, measures


def age(y):
    ix = np.flatnonzero(np.isfinite(y))
    return int(15 * (N - ix[-1])) if len(ix) else None


def history(y, A):
    # At a negative lead use only the preceding 25 hours of the prior residual.
    fit, _, _, q, slope, _ = data(y, A)
    r = y - fit[:N]
    ok = np.isfinite(r)
    earlier = np.zeros(N)
    counts = np.convolve(ok.astype(float), np.ones(100))[:N]
    levels = np.convolve(np.where(ok, r, 0.0), np.ones(100))[:N]
    use = counts >= 75.0
    earlier[use] = levels[use] / counts[use]

    def predict(h):
        prior = np.interp(h, TRAIN - 336.0, earlier)
        return np.where(
            h < 0.0,
            prior,
            q + 7.0 * slope * (1.0 - np.exp(-np.maximum(h, 0.0) / 168.0)),
        )

    return fit[N:], predict


def travel(w, k):
    site = k.split("-")[-1]
    A = matrices(w)[0]
    v = w["flow"].mean(1)
    left, right = ("CM31", "TOL") if site == "TOL" else ("CM24", "CM31")
    L, D = w["L"], w["H"]
    np.testing.assert_allclose(chord(left, right)[1], L)
    assert np.array_equal(
        w["bottom"], w["west" if site == left else "east"], equal_nan=True
    )
    other = w["east" if site == left else "west"]
    sign = -1.0 if site == left else 1.0
    supported = all(good(w[g]).sum() >= 0.8 * N for g in ("west", "east", "flow"))
    speed = float(np.nanstd(v) * np.sqrt(2.0))
    diff = float(abs(np.nanmean(w["west"]) - np.nanmean(w["east"])))
    travel = {
        "instant": 0.0,
        "external": L / np.sqrt(9.81 * D) / 3600.0,
        "internal": 2.0
        * L
        / np.sqrt(9.81 * D * 0.00075 / 1500.0 * max(diff, 1.0))
        / 3600.0,
        "tidal": L / (speed / np.pi) / 3600.0,
    }
    excursion = 12.420601 * 3600.0 * speed / np.pi
    reach = min(1.0, excursion / L) if supported else 0.0
    info = {
        "west": left,
        "east": right,
        "neighbor_age": age(other),
        "local_age": age(w["bottom"]),
        "depth": D,
        "meters": L,
        "speeds": speed,
        "delta": diff,
        "delays": travel,
        "enabled": bool(supported),
        "excursion": excursion,
    }
    if supported:
        _, remote = history(other, A)
    fields = {}
    for tag, layer in (("lower", 0), ("upper", 1)):
        y = measures(w).get(tag)
        if y is None:
            continue
        trial, predict = history(y, A)
        local = predict(TRAIN)
        u = sign * entire(A, w["flow"][:, layer])
        fields[tag] = {
            "held": last(y),
            "harmonic": trial,
            "prior": np.clip(trial + local, 1.0, 60000.0),
        }
        info[tag + "_age"] = age(y)
        weights = {}
        for scheme, h in travel.items():
            count = min(N, max(1, round(4.0 * h)))
            hit = np.convolve((u > 0.0).astype(float), np.ones(count) / count, "valid")[
                N - count + 1 :
            ]
            weight = reach * hit
            if scheme == "instant":
                weight = np.full(N, reach * 0.5)
            moved = remote(TRAIN - h) if supported else local
            fields[tag][scheme] = np.clip(
                trial + (1.0 - weight) * local + weight * moved, 1.0, 60000.0
            )
            weights[scheme] = float(weight.mean())
        # Use travel over one lunar tide without imposing a reach-wide crossing.
        displacement = np.convolve(u, np.ones(50) * 900.0, "valid")[N - 49 :]
        alpha = np.clip(displacement / L, 0.0, 1.0) * reach
        moved = remote(TRAIN - 12.5) if supported else local
        fields[tag]["net"] = np.clip(
            trial + local + alpha * (moved - local), 1.0, 60000.0
        )
        info[tag + "_weights"] = {**weights, "net": float(alpha.mean())}
    if "upper" in fields:
        fields["delta"] = {
            tag: x - fields["upper"][tag] for tag, x in fields["lower"].items()
        }
        fields["delta"]["held"] = last(w["jump"])
    return fields, info


if __name__ == "__main__":
    generation("travel", travel)
