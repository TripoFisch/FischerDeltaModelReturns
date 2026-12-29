"""Separate freely draining pulses from an online test of persistence."""

import sys
from pathlib import Path
from unittest.mock import patch

import account as a
import numpy as np

import dto
import issuance as u

TAGS = ("hold", "drain", "fraction", "ensemble")


def response(release, ratio, level, elapsed):
    if release <= level:
        return np.full_like(elapsed, release, dtype=float)
    return level + (release - level) * ratio**elapsed


def reservoir(x, offset):
    assert x.shape == (28,) and np.isfinite(x).all()
    level = np.quantile(x, 0.25)
    y = np.maximum(0.0, x - level)
    den = y[:-1] @ y[:-1]
    alpha = np.clip(y[:-1] @ y[1:] / den, 0.0, 1.0) if den > 0 else 1.0
    forecast = response(x[-1], alpha, level, offset + u.HORIZON)
    assert np.all(np.diff(forecast) <= 1.0e-10)
    assert min(forecast) >= min(x[-1], level) - 1.0e-10
    assert max(forecast) <= x[-1] + 1.0e-10
    return forecast, level, alpha


def checks():
    n = np.arange(15)
    release = response(130.0, 0.8, 30.0, n)
    excess = release - 30.0
    inventory = excess / (1.0 - 0.8)
    assert max(abs(np.diff(inventory) + excess[:-1])) < 1.0e-10
    assert np.all(response(-20.0, 0.3, 40.0, n) == -20.0)
    assert (reservoir(np.full(28, -5.0), 0)[0] == -5.0).all()
    assert np.all(reservoir(np.arange(28), 0)[0] == 27.0)
    assert np.all(np.diff(reservoir(100.0 * 0.98 ** np.arange(28), 2)[0]) < 0.0)
    return {"inventory_residual": max(abs(np.diff(inventory) + excess[:-1]))}


def blend(previous, meter, cutoff, leads):
    # Each endpoint has its own history. Only use outcomes already reached.
    assert previous.shape == (len(leads), 5, 14) and len(meter) == cutoff + 1
    output = np.zeros((4, 14))
    latest = np.full(14, -1, dtype=int)
    for j in range(14):
        valid = leads + j <= cutoff
        if valid.sum() < 14:
            continue
        rows = previous[valid, :, j]
        target = leads[valid] + j
        latest[j] = target.max()
        y = meter[target] - rows[:, 0]
        x = rows[:, 1:] - rows[:, 0:1]
        denom = (x * x).sum(axis=0)
        coeff = np.divide(y @ x, denom, out=np.zeros(4), where=denom > 0.0)
        output[:, j] = np.clip(coeff, 0.0, 1.0)
    assert max(latest) <= cutoff and np.all(np.isfinite(output))
    return output, latest


def estimate(data, days, launches, delay, base):
    n = len(launches)
    fitted = np.zeros((n, 4, 14))
    eligible = np.full((n, 14), -1, dtype=int)
    source = np.zeros((n, 5, 14))
    source[:, :4] = base
    params = np.zeros((n, 2))
    answer = np.zeros((n, 4, 14))
    poison = 0
    for j, k in enumerate(launches):
        cutoff = k - delay - 1
        subset = data[: cutoff + 1]
        values, lower, r = reservoir(subset[-28:], delay)
        source[j, -1] = values
        params[j] = (lower, r)
        w, last = blend(source[:j], subset, cutoff, launches[:j])
        fitted[j] = w
        eligible[j] = np.where(last < 0, -1, days[last])
        if j % 31 == 0 or j == n - 1:
            poison += 1
            bad = data.copy()
            bad[cutoff + 1 :] = 1.0e7
            assert np.array_equal(
                reservoir(bad[cutoff - 27 : cutoff + 1], delay)[0], values
            )
            replaced = source[:j].copy()
            replaced[launches[:j] > cutoff] = 2.0e7
            actual, ids = blend(replaced, bad[: cutoff + 1], cutoff, launches[:j])
            assert np.array_equal(actual, w) and np.array_equal(ids, last)
            p = u.predict(bad, days, k, delay)[0]
            assert np.array_equal(p, base[j])
        hold = source[j, 0]
        mixes = hold + w * (source[j, 1:] - hold)
        answer[j] = [hold, values, mixes[-1], mixes.mean(axis=0)]
        assert np.all(np.isfinite(answer[j]))
    return answer, params, fitted, eligible, poison


def main():
    assert not Path("drainage.json").exists()
    lock = Path("recession.sha256")
    for line in lock.read_text().splitlines():
        sha, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == sha
    validation = checks()
    dates, days, x, primary, launch = u.assemble()
    baseline, histories, old_tests = u.simulate(days, x, launch)
    previous = dto.read(Path("outlook.json"))
    path = Path("outlook-errors.npz")
    assert previous["error_sha256"] == a.sha(path)
    assert old_tests == previous["future_poison_checks"]
    prediction = []
    extra = {"launch_ordinal": days[launch], "limits_ordinal": histories}
    fit = {}
    for i, delay in enumerate(u.DELAYS):
        result, params, weights, visible, count = estimate(
            x, days, launch, delay, baseline[i]
        )
        prediction.append(result)
        assert np.all(visible <= histories[i, :, 0:1])
        extra.update(
            {
                f"parameters_{delay}": params,
                f"weights_{delay}": weights,
                f"last_match_ordinal_{delay}": visible,
            }
        )
        fit[delay] = {
            "poison_checks": count,
            "mean_weights_by_lead": weights.mean(axis=0).tolist(),
            "retention": np.quantile(
                params[:, 1], [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
            ).tolist(),
            "moving": int(
                (abs(result[:, 0] - result[:, 1]).max(axis=1) > 1.0e-9).sum()
            ),
        }
    pred = np.stack(prediction)
    # Validate all old predictions and signed differences before scoring any new ones.
    rows = launch[:, None] + np.arange(14)[None, :]
    proxy = u.support(dates)
    truths = {"Dayflow": primary[rows], "DTO": x[rows], "four_provisional": proxy[rows]}
    with np.load(path, allow_pickle=False) as old:
        assert np.array_equal(old["limits_ordinal"], histories)
        assert np.array_equal(old["launch_ordinal"], days[launch])
        for name, obs in truths.items():
            assert np.array_equal(
                old[name], baseline - obs[None, :, None, :], equal_nan=True
            )
    years = np.array([dates[i].year for i in launch])
    panels = {"all": years > 0, **{str(y): years == y for y in u.YEARS}}
    for i, d in enumerate(u.DELAYS):
        for yr, mask in panels.items():
            assert previous["fallback"][str(d)][yr] == int(
                (histories[i, mask, 1] == -1).sum()
            )
    targets = {}
    with patch.object(u, "METHODS", TAGS):
        for name, truth in truths.items():
            extra[name] = pred - truth[None, :, None, :]
            targets[name] = {
                str(delay): {
                    g: u.summary(pred[i], truth, days[launch], mask)
                    for g, mask in panels.items()
                }
                for i, delay in enumerate(u.DELAYS)
            }
            main = targets[name]["2"]["all"]
            assert (
                main["all"]["hold"]
                == previous["targets"][name]["2"]["all"]["all"]["hold"]
            )
            print(
                name,
                main["issues"],
                {
                    k: (round(float(v["rms"]), 2), round(float(v["mae"]), 2))
                    for k, v in main["all"].items()
                },
                flush=True,
            )
        reports = {k: u.qualify(targets, k) for k in TAGS[1:]}
    dst = Path("drainage-errors.npz")
    np.savez_compressed(dst, **extra)
    print(reports, flush=True)
    a.store(
        "drainage",
        {
            "identity": a.sha(lock),
            "error_sha256": a.sha(dst),
            "delays": u.DELAYS,
            "methods": TAGS,
            "inputs": list(u.METHODS[1:]) + ["drain"],
            "tests": validation,
            "fitted": fit,
            "targets": targets,
            "passes": reports,
        },
    )


if __name__ == "__main__":
    assert len(sys.argv) == 1
    main()
