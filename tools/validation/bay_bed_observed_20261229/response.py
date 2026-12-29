"""Can a causal shear response improve upon a single observed column mean?
Development at Roe for 14 days. All other windows use the same coefficients.
"""

import numpy as np

from observation import SITES, check, checked, finish, get, iso, noaa
from observed import DIRECTIONS, M2, crossing, finite, layers, match


def matrix(t, x):
    observed = layers(x)
    u = observed.mean(1)
    ok = finite(observed)
    dt = t[1] - t[0]
    assert dt == 6
    # Velocity, acceleration over the last twelve minutes, intercept and
    # short turbulence proxy based on trailing speed magnitude and direction.
    z = np.full((len(t), 5), np.nan)
    weights = np.exp(-np.arange(11) * dt / 30.0)
    weights /= weights.sum()
    for i in range(10, len(t)):
        if not ok[i - 10 : i + 1].all():
            continue
        history = u[i - 10 : i + 1][::-1]
        acc = (history[0] - history[2]) / (t[i] - t[i - 2])
        z[i] = [
            u[i],
            acc,
            1.0,
            np.tanh(weights @ history / 0.35),
            acc * np.tanh(weights @ abs(history) / 0.35),
        ]
    return z, observed, u


def fit(t, x):
    z, o, _u = matrix(t, x)
    y = 0.5 * (o[:, 0] - o[:, 1])
    ok = finite(z)
    assert ok.sum() >= len(t) * 0.8
    models = {
        "mean": np.zeros(5),
        "historical": np.array(
            [0, np.tan(2 * np.pi * 10 / M2) * M2 / (2 * np.pi), 0, 0, 0]
        ),
    }
    for key, n in (("linear", 2), ("residual", 3), ("memory", 5)):
        fit, _, rank, _ = np.linalg.lstsq(z[ok, :n], y[ok], rcond=None)
        assert rank == n
        models[key] = np.pad(fit, (0, 5 - n))
    return models


def opposed(o):
    return (np.min(o, 1) <= -0.02) & (np.max(o, 1) >= 0.02)


def ahead(t, x, models):
    z, obs, u = matrix(t, x)
    ok = finite(z)
    obs[~ok] = np.nan
    u = np.where(ok, u, np.nan)
    means = crossing(t, u)
    ref = [crossing(t, y) for y in obs.T]
    actual = opposed(obs)
    arms = {}
    for name, beta in models.items():
        delta = z @ beta
        estimate = np.column_stack([u + delta, u - delta])
        error = estimate[ok] - obs[ok]
        assert np.array_equal(finite(estimate), ok)
        closure = abs(estimate[ok].mean(1) - u[ok]).max()
        assert closure < 1e-12
        predicted = opposed(estimate)
        p = [crossing(t, y) for y in estimate.T]
        a = arms[name] = {
            "closure": closure,
            "layer_rmse_m_s": np.sqrt(np.mean(error**2)),
            "peak_prediction_m_s": abs(estimate[ok]).max(),
            "opposed_hits": int((actual & predicted).sum()),
            "false_opposed": int((predicted & ~actual).sum()),
            "missed_opposed": int((actual & ~predicted).sum()),
            "directions": {},
        }
        for key in DIRECTIONS:
            truth = match(t, means[key], [r[key] for r in ref])
            joint = match(t, means[key], [r[key] for r in ref + p])

            def contiguous(r):
                i, j = np.searchsorted(t, [min(r), max(r)])
                return ok[max(i - 1, 0) : j + 1].all()

            truth = [r for r in truth if contiguous(r)]
            joint = [r for r in joint if contiguous(r)]
            assert joint and len(joint) <= len(truth)
            arr = np.array(joint)
            baseline = abs(arr[:, 1:3] - arr[:, :1])
            trial = abs(arr[:, 1:3] - arr[:, 3:5])
            a["directions"][key] = {
                "observed": len(truth),
                "joint": len(joint),
                "missed": len(truth) - len(joint),
                "baseline_matching_mae_min": baseline.mean(),
                "joint_mae_min": trial.mean(),
                "lower_mae_min": trial[:, 0].mean(),
                "upper_mae_min": trial[:, 1].mean(),
                "penalized_mae_min": (trial.sum() / 2 + 90 * (len(truth) - len(joint)))
                / len(truth),
                "matching_wins": int((trial.sum(1) < baseline.sum(1)).sum()),
            }
    for a in arms.values():
        velocity = a["layer_rmse_m_s"] < arms["mean"]["layer_rmse_m_s"]
        timing = all(
            v["joint_mae_min"] < v["baseline_matching_mae_min"]
            and v["joint"] >= 12
            and v["joint"] >= 0.9 * v["observed"]
            and v["missed"] <= arms["mean"]["directions"][k]["missed"]
            for k, v in a["directions"].items()
        )
        a["passed"] = bool(velocity and timing and ok.mean() >= 0.8)
    return {
        "first": iso(t[0]),
        "last": iso(t[-1]),
        "n": len(t),
        "valid": int(ok.sum()),
        "opposed": int(actual.sum()),
        "arms": arms,
    }


def main():
    check("exchange")
    files = get("support")
    for name, spec in files["sources"].items():
        if name.endswith(".json"):
            assert checked(name) == spec
    t, x, _, _ = noaa("SFB1323")
    coeff = fit(t[:3360], x[:3360, :-1])
    result = {}
    for site in SITES:
        t, x, _, _ = noaa(site)
        a, b = np.split(np.arange(len(t)), [np.searchsorted(t, t[0] + 14 * 1440)])
        result[site] = [ahead(t[i], x[i, :-1], coeff) for i in (a, b)]
    finish(
        "exchange",
        coefficients={k: v.tolist() for k, v in coeff.items()},
        windows=result,
    )


if __name__ == "__main__":
    main()
