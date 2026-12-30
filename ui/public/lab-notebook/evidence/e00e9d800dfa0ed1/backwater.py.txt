"""Fixed tailwater and monotone ratings under the same measured discharges."""

from itertools import combinations
import numpy as np
from scipy.optimize import minimize_scalar
from inputs import HERE, read, emit, digest
from section import isotonic
from hydraulic import fit, field, prediction


def calibrate(law, h, q):
    x = np.array([law.flow(z) for z in h])
    y = np.log(q / x)

    def solve(tail):
        levels = y - 0.5 * np.log(h - tail)
        return levels.var(), np.exp(levels.mean())

    lower = law.section.heights[0] - np.ptp(h)
    upper = h.min() - 1.0e-6
    result = minimize_scalar(
        lambda z: solve(z)[0],
        bounds=(lower, upper),
        method="bounded",
        options={"xatol": 1e-12},
    )
    assert result.success
    level = min([lower, result.x, upper], key=lambda z: solve(z)[0])
    var, factor = solve(level)

    def inverse(q0):
        if not np.isfinite(q0) or q0 < 0:
            raise ValueError("Require nonnegative discharge")
        lo = max(float(level), float(law.section.heights[0]))
        if q0 == 0:
            return lo, 0.0
        hi = max(lo + 1.0, float(law.section.heights[-1]))

        def at(z):
            return factor * law.flow(z) * np.sqrt(z - level)

        for i in range(30):
            if at(hi) >= q0:
                break
            hi = lo + 2.0 * (hi - lo)
        else:
            raise ValueError("Cannot bracket discharge")
        for i in range(75):
            mid = (hi + lo) / 2.0
            if at(mid) > q0:
                hi = mid
            else:
                lo = mid
        z = (lo + hi) / 2.0
        error = abs(at(z) - q0)
        assert error < 1e-7 * max(q0, 1.0)
        return float(z), float(error)

    return inverse, dict(
        level=float(level),
        multiplier=float(factor),
        min_bound=float(lower),
        max_bound=float(upper),
        log_variance=float(var),
        on_bound=bool(level == lower or level == upper),
    )


def prepare(earlier):
    model = fit(earlier)
    h, b, a, q = np.array(
        [
            [r[k] for k in ("stage", "width", "area", "discharge")]
            for r in earlier.values()
        ]
    ).T
    curves = {
        k: isotonic(np.log(q), v)
        for k, v in [("stage", h), ("width", np.log(b)), ("area", np.log(a))]
    }
    back = {name: calibrate(model[2][name], h, q) for name in ("plug", "manning")}

    def evaluate(q0):
        scope = {k: float(np.interp(np.log(q0), *t)) for k, t in curves.items()}
        pred, _ = prediction(model, q0)
        options = dict(
            reference=pred["reference"],
            empirical=model[1].predict(scope["stage"]),
            direct=[float(np.exp(scope[k])) for k in ("width", "area")],
        )
        levels = {"empirical": scope["stage"]}
        residuals = {}
        for key, (f, _) in back.items():
            levels[key], residuals[key] = f(q0)
            options[key] = model[1].predict(levels[key])
        return dict(
            choices=options,
            levels=levels,
            residual=residuals,
            limited=bool(q0 < q.min() or q0 > q.max()),
        )

    return evaluate, {k: m for k, (f, m) in back.items()}


def pairs(cases):
    levels = []
    ratios = []
    for left, right in combinations(cases, 2):
        l, r = [cases[key] for key in (left, right)]
        dh = abs(r["stage"] - l["stage"])
        factor = max(r["discharge"] / l["discharge"], l["discharge"] / r["discharge"])
        row = dict(times=[left, right], dh=dh, q_ratio=factor)
        if dh <= 0.03:
            levels.append(row)
        if factor <= 1.1:
            ratios.append(row)
    return dict(levels=levels, ratios=ratios)


def compare(region):
    data = field(region, False)
    earlier = {k: r for k, r in data.items() if k[:4] < "2020"}
    later = {k: r for k, r in data.items() if k[:4] >= "2020"}
    baseline = read(HERE / "hydraulics.json")["groups"][region]
    assert baseline["eligible"] and set(later) == set(baseline["dates"])
    apply, fitdata = prepare(earlier)
    records = {d: apply(r["discharge"]) for d, r in later.items()}
    metrics = {}
    passes = []
    closure = max(value for r in records.values() for value in r["residual"].values())
    for method in (
        "reference",
        "plug",
        "manning",
        "empirical",
        "direct",
        "observed_stage",
    ):
        comparison = []
        changes = []
        for d, v in records.items():
            obs = later[d]
            original = baseline["dates"][d]
            assert v["choices"]["reference"] == original["fitted"]["reference"]
            b, a = (
                original["fitted"][method]
                if method == "observed_stage"
                else v["choices"][method]
            )
            err = np.array([b - obs["width"], a - obs["area"], np.log(obs["area"] / a)])
            comparison.append(err)

            def loss(x):
                return np.array([abs(x[0]), abs(x[1]), x[2] * x[2]])

            changes.append(loss(original["errors"]["reference"]) - loss(err))
        delta = np.asarray(changes)
        score = np.asarray(comparison)
        gains = delta.sum(axis=0) - delta.max(axis=0)
        if (
            method != "observed_stage"
            and (gains > 0.0).all()
            and (delta.sum(axis=0) > 0.0).all()
        ):
            passes.append(method)
        metrics[method] = dict(
            mae=np.abs(score).mean(axis=0).tolist(),
            gain_drop=gains.tolist(),
            log_speed_rmse=float(np.sqrt(np.mean(score[:, 2] ** 2))),
        )
    return dict(
        training_pairs=pairs(earlier),
        parameters=fitdata,
        clamped=sum(v["limited"] for v in records.values()),
        metrics=metrics,
        passing=passes,
        worst_flow_closure=closure,
        outputs=records,
    )


def run():
    return dict(
        source=digest(HERE / "hydraulics.json"),
        samples={k: compare(k) for k in ("near", "all")},
    )


if __name__ == "__main__":
    result = run()
    for k, g in result["samples"].items():
        print(k, g["passing"], g["clamped"], g["worst_flow_closure"], g["parameters"])
        for name, x in g["training_pairs"].items():
            print(
                name,
                len(x),
                max((r["dh"] for r in x), default=None),
                max((r["q_ratio"] for r in x), default=None),
            )
        for name, v in g["metrics"].items():
            print(
                name, [round(x, 3) for x in v["mae"][:2]], round(v["log_speed_rmse"], 3)
            )
    emit(result, "backwater")
