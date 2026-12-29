"""Compare missing quarter-hour channel forcing with four coarse clocks."""

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from subframe_data import (
    SCENARIOS,
    SECONDS,
    STEPS,
    TIME,
    WINDOW,
    case,
    mix,
    old,
    save,
    waves,
    weights,
    write_private,
)


def harmonics(indices):
    t = TIME[indices]
    return np.column_stack(
        [
            np.ones(len(t)),
            t / 86400.0,
            np.cos(t * waves.M2),
            np.sin(t * waves.M2),
            np.cos(t * waves.K1),
            np.sin(t * waves.K1),
        ]
    )


def fit(base, coarse, step):
    output = np.empty((len(WINDOW), coarse.shape[1]))
    x = harmonics(base)
    condition = 0.0
    for j in range(len(base) - 1):
        first = np.clip(j - 3, 0, len(base) - 8)
        group = np.arange(first, first + 8)
        coef, _, rank, sigma = np.linalg.lstsq(x[group], coarse[group], rcond=None)
        assert rank == x.shape[1]
        condition = max(condition, float(sigma[0] / sigma[-1]))
        block = np.arange(base[j], base[j + 1] + 1)
        predicted = harmonics(block) @ coef
        residual = coarse[[j, j + 1]] - predicted[[0, -1]]
        alpha = np.arange(step + 1)[:, None] / step
        output[block] = predicted + (1 - alpha) * residual[:1] + alpha * residual[1:]
    assert abs(output[base] - coarse).max() < 1.0e-6
    output[base] = coarse
    return output, condition


def jumps(series):
    hits = series[:-1] * series[1:] < 0
    t = TIME[:-1][hits] + SECONDS * series[:-1][hits] / (
        series[:-1][hits] - series[1:][hits]
    )
    return t, np.sign(series[:-1][hits])


def phase(a, b):
    joined = []
    missing = 0
    extra = 0
    counts = 0
    for x, y in zip(a.T, b.T, strict=True):
        t1, d1 = jumps(x)
        t2, d2 = jumps(y)
        counts += len(t2)
        # Pair same-sense zero crossings to the closest candidates within
        # three hours. Each event is consumed at most once.
        pairs = sorted(
            (abs(u - v), i, j)
            for i, u in enumerate(t1)
            for j, v in enumerate(t2)
            if d1[i] == d2[j] and abs(u - v) <= 10800.0
        )
        used = set()
        found = set()
        for dt, i, j in pairs:
            if i in used or j in found:
                continue
            used.add(i)
            found.add(j)
            joined.append(dt)
        missing += len(t2) - len(found)
        extra += len(t1) - len(used)
    return {
        "target": counts,
        "missing": missing,
        "extra": extra,
        "matched": len(joined),
        "median_s": float(np.median(joined)) if joined else None,
        "p95_s": float(np.quantile(joined, 0.95)) if joined else None,
        "peak_s": float(max(joined, default=0.0)),
    }


def compare(estimate, true, targets):
    result = old.residual(estimate[targets], true[targets])
    error = estimate - true
    left, right = error[:-1], error[1:]
    signed = 0.5 * SECONDS * (left + right)
    absolute = abs(signed)
    change = left * right < 0
    absolute[change] = (
        0.5
        * SECONDS
        * (left[change] ** 2 + right[change] ** 2)
        / abs(left[change] - right[change])
    )
    result.update(
        signed_m3=float(signed.sum()),
        absolute_m3=float(absolute.sum()),
        by_contact_net=signed.sum(0).tolist(),
        by_contact_abs=absolute.sum(0).tolist(),
        rmse_m3s=float(np.mean(error[targets] ** 2) ** 0.5),
        mae_m3s=float(abs(error[targets]).mean()),
        phase=phase(estimate, true),
    )
    return result


def run(name):
    z, _origin, _c = case(name)
    true = z.q[WINDOW].astype(float)
    assert np.isfinite(true).all()
    result = {}
    files = {"truth": true, "time": TIME}
    for step in STEPS:
        base, target, _ = weights(step)
        coarse = true[base]
        linear = true.copy()
        linear[target] = mix(coarse, step)
        models = {
            "linear": linear,
            "cubic": CubicSpline(TIME[base], coarse, axis=0)(TIME),
            "monotone": PchipInterpolator(TIME[base], coarse, axis=0)(TIME),
        }
        models["tidal"], condition = fit(base, coarse, step)
        attempts = {}
        for k, v in models.items():
            assert abs(v[base] - coarse).max() < 1.0e-6
            v[base] = coarse
            attempts[k] = {
                region: compare(v[:, s], true[:, s], target)
                for region, s in (("old", slice(0, 25)), ("restored", slice(25, 31)))
            }
            files[k + str(step)] = v
        result[str(step)] = {
            "spacing_s": step * SECONDS,
            "snapshots": len(base),
            "hidden": len(target),
            "condition": condition,
            "approaches": attempts,
        }
        print(
            name,
            step,
            [
                (k, round(w["restored"]["rmse_m3s"], 5), w["restored"]["release"])
                for k, w in attempts.items()
            ],
            flush=True,
        )
    return {"series": write_private("alias-" + name, files), "spacings": result}


if __name__ == "__main__":
    save("alias", {"cases": {n: run(n) for n in SCENARIOS}})
