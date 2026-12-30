"""Infer a common gradient from two dates of bounded satellite fractions."""

import sys
from pathlib import Path

import numpy as np
from orientation import XY, Surface, Terrain, check, denominator, evaluate, write
from scipy.optimize import minimize


def solve(design, low, high):
    assert np.all(low <= high)

    def objective(theta):
        eta = design @ theta
        residual = eta - np.clip(eta, low, high)
        grad = np.clip(residual, -0.10, 0.10)
        loss = grad * (residual - 0.5 * grad)
        return loss.mean(), design.T @ grad / len(low)

    limit = {
        "type": "ineq",
        "fun": lambda x: 0.01 - np.dot(x[2:], x[2:]),
        "jac": lambda x: np.r_[0.0, 0.0, -2 * x[2:]],
    }
    result = minimize(
        objective,
        np.zeros(4),
        method="SLSQP",
        jac=True,
        constraints=limit,
        options={"ftol": 1e-14, "maxiter": 300},
    )
    assert result.success and np.linalg.norm(result.x[2:]) <= 0.100001
    return result.x, float(result.fun)


def estimator(terrain, tolerance):
    order = np.lexsort((terrain.ground, terrain.ix))
    samples = terrain.ground[order]
    lengths = np.bincount(terrain.ix)
    starts = np.cumsum(lengths) - lengths

    def estimate(first, second, take):
        n = int(take.sum())
        x = XY[take]
        lows, highs, clipped = [], [], []
        for image in (first, second):
            p = image[take]
            assert np.all(p >= 0)
            maximum = lengths[take]
            offset = starts[take]
            lower = np.maximum(
                0, np.ceil((p - tolerance) * denominator[take] - 1e-9)
            ).astype(int)
            upper = np.minimum(
                maximum, np.floor((p + tolerance) * denominator[take] + 1e-9)
            ).astype(int)
            clipped.append(int((lower > maximum).sum()))
            lower = np.minimum(lower, maximum)
            lo = np.where(lower > 0, samples[offset + lower - 1], -np.inf)
            hi = np.where(
                upper < maximum,
                samples[offset + np.minimum(upper, maximum - 1)],
                np.inf,
            )
            assert np.all(lower <= upper)
            lows.append(lo)
            highs.append(hi)
        matrix = np.column_stack((np.repeat(np.eye(2), n, axis=0), np.vstack([x, x])))
        solution, loss = solve(matrix, np.concatenate(lows), np.concatenate(highs))
        return solution[2:], {
            "fitted": solution.tolist(),
            "capacity_clipped": clipped,
            "robust_loss": loss,
            "per_date": n,
        }

    return estimate


def synthetic():
    out = []
    ground = Terrain()
    for slope in ([0.0, 0.0], [0.044, -0.028], [-0.031, 0.035]):
        surface = Surface(ground, np.array(slope))
        levels = np.quantile(ground.ground, [0.65, 0.35])
        x, y = [surface.observed(h) for h in levels]
        fit, _ = estimator(ground, 0)(x, y, np.ones(len(XY), bool))
        assert np.linalg.norm(slope - fit) < 0.002
        out.append({"input": slope, "estimate": fit.tolist()})
    return out


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    report = {"known": synthetic(), "tests": {}}
    for width in (0.10, 0.20):
        rows = evaluate(dest, lambda base, t=width: estimator(base, t))
        gates = check(rows)
        print(width, {k: sum(v) for k, v in gates.items()})
        for r in rows:
            if r["source"] == "fraction":
                print(
                    r["test"],
                    r["phase"],
                    np.round(r["gradient"]["fitted"][2:], 5),
                    {
                        k: round(v["fixed"]["mae"] * 100, 2)
                        for k, v in r["cases"].items()
                    },
                )
        report["tests"][str(width)] = {"rows": rows, "passes": gates}
    write(dest / "censor.json", report)
