"""Every issued temperature in the locked study, via the independent local API."""

from dataclasses import asdict
import numpy as np

from fdmr_plugins.river_routing import seasonal_memory as lib

from climate_score import HERE, put, load_year, sun
from heat_climate import series, DAY
from climate_memory import make
from climate_verify import verify
import json


def models():
    records = {}
    periods = []
    for y in range(2019, 2023):
        t = series(y)
        periods.append((int(t[0] - DAY), int(t[-1])))
        with np.load(HERE / f"climate-{y}.npz") as readings:
            for s in readings.files:
                records.setdefault(s, []).append(readings[s])
    return {
        s: lib.calibrate(np.vstack(p)[:, :2], periods, periods[-1][1], replay=True)
        for s, p in records.items()
    }


def metrics(z):
    err = z[np.isfinite(z)]
    if not len(err):
        return None
    return dict(
        n=len(err),
        rmse=float(np.sqrt(np.mean(err**2))),
        bias=float(err.mean()),
        mae=float(abs(err).mean()),
        median=float(np.median(abs(err))),
        p90=float(np.quantile(abs(err), 0.9)),
    )


def compare(data):
    rms = {k: metrics(v) for k, v in data.items()}
    gain = data["guard"] ** 2 - data["confidence"] ** 2
    per_start = np.nansum(gain, axis=tuple(range(1, gain.ndim)))
    omit = int(np.argmax(abs(per_start)))
    return dict(
        error=rms, largest=omit, sse_without=float(per_start.sum() - per_start[omit])
    )


def evaluate(year, fitted):
    names, groups, inputs, base, truth = load_year(year)
    original = make()
    weights = json.loads((HERE / "climate-coefficients.json").read_text())
    candidate = np.full_like(truth, np.nan)
    largest = 0.0
    count = altered = 0
    for i, issue in enumerate(sun.ISSUES):
        for j, s in enumerate(names):
            row = base[i, j].reshape(-1, 6)
            if not np.isfinite(row[0, 0]):
                continue
            # This frozen benchmark deliberately uses measurement time alone.
            a = inputs[s][:, :2]
            args = dict(
                solar=row[:, 5],
                cycles=row[:, 2],
                suspect=not np.array_equal(row[:, 4], row[:, 5]),
                replay=True,
            )
            trial = lib.predict(fitted[s], a, issue, **args)
            restricted = a[a[:, 0] <= issue]
            np.testing.assert_array_equal(
                trial, lib.predict(fitted[s], restricted, issue, **args)
            )
            check = original(restricted, issue, weights[s], row)[:, 1]
            diff = float(abs(check - trial).max())
            assert diff <= 1.0e-9
            count += 1
            largest = max(largest, diff)
            altered += int(not np.array_equal(trial, row[:, 5]))
            candidate[i, j] = trial.reshape(14, 24)
    print(year, count, altered, largest)
    errors = {}
    for k, x in (
        ("hold", base[..., 0]),
        ("solar", base[..., 4]),
        ("guard", base[..., 5]),
        ("confidence", candidate),
    ):
        valid = np.isfinite(truth)
        den = valid.sum(3)
        assert np.isfinite(x[valid]).all()
        errors[k] = np.where(
            den >= 18, np.nansum(x - truth, axis=3) / np.maximum(1, den), np.nan
        )
    results = dict(n=count, altered=altered, max_error=largest, stations={}, groups={})
    for j, s in enumerate(names):
        row = results["stations"][s] = compare({k: v[:, j] for k, v in errors.items()})
        row["calibration"] = fitted[s] is not None
    for g, sites in groups.items():
        ids = [names.index(s) for s in sites]
        r = results["groups"][g] = {}
        for key, start in (("all", slice(None)), ("spaced", slice(0, None, 14))):
            subset = {k: v[start][:, ids] for k, v in errors.items()}
            z = r[key] = {"full": compare(subset)}
            for day in range(1, 15):
                z[str(day)] = compare({k: v[:, :, day - 1] for k, v in subset.items()})
    return results


if __name__ == "__main__":
    verify()
    f = models()
    put("memory-models.json", {s: asdict(m) if m else None for s, m in f.items()})
    put(
        "memory-verification.json", {str(y): evaluate(y, f) for y in (2023, 2024, 2026)}
    )
