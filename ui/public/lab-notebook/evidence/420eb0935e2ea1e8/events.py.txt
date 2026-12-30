"""Compute exact daily-change and timing skill. No shifts feed a forecast."""

import json
import sys
from contextlib import closing
from pathlib import Path
from statistics import mean, median

import numpy as np
from daylight_scores import KEYS, OLD, SITES, VARIANTS, load
from evaluate import metric
from measure import connect
from memory import readings

MODES = ("fallback", "base", "hold", "coherence", "residual", *VARIANTS)


def rms(x):
    assert np.isfinite(x).all() and len(x) > 0
    return float(np.sqrt(np.mean(x**2)))


def fast(x, valid):
    """Use identical target masks in the two centred averages."""
    window = np.ones(97)
    total = np.convolve(np.where(valid, x, 0.0), window, "same")
    den = np.convolve(valid, window, "same")
    keep = valid & (den >= 80)
    keep[:48] = False
    keep[-48:] = False
    return np.where(keep, x - total / np.maximum(den, 1.0), np.nan)


def strongest(values):
    if max(abs(v) for v in values.values()) == 0:
        return None
    return min(values, key=lambda i: (-abs(values[i]), i))


def events(obs, methods):
    valid = np.isfinite(obs)
    ended = np.flatnonzero(valid[96:] & valid[:-96]) + 96
    assert len(ended) > 0
    series = {"observed": obs, **methods}
    differences = {m: v[ended] - v[ended - 96] for m, v in series.items()}
    eligible = [i for i in range(2, len(obs) // 96 + 1) if np.sum(ended // 96 + 1 == i) >= 80]
    daily = {
        m: {i: float(np.mean(v[ended // 96 + 1 == i])) for i in eligible} for m, v in differences.items()
    }
    top = strongest(daily["observed"]) if len(eligible) >= 5 else None
    interior = np.flatnonzero(valid[1:-1]) + 1
    shifts = range(-6, 7)
    high = {k: fast(v, valid) for k, v in series.items()}
    core = np.arange(24, len(obs) - 24)
    phase = core[np.logical_and.reduce([np.isfinite(high["observed"][core + h * 4]) for h in shifts])]
    assert len(phase) > 0
    records = {}
    for name, model in methods.items():
        targets = {str(j): rms(model[interior + j] - obs[interior]) for j in (-1, 0, 1)}
        a = {str(k): rms(high[name][phase + 4 * k] - high["observed"][phase]) for k in shifts}
        best = min(shifts, key=lambda k: (a[str(k)], abs(k), k)) if name != "hold" else None
        rec = {
            "change": rms(differences[name] - differences["observed"]),
            "clock": targets,
            "fast": a,
            "best": best,
        }
        if top:
            event = strongest(daily[name])
            rec.update(
                day=event,
                same_sign=bool(daily[name][top] * daily["observed"][top] > 0),
                signed_error=daily[name][top] - daily["observed"][top],
                lag=None if event is None else event - top,
            )
        records[name] = rec
    return {
        "n": int(valid.sum()),
        "daily_pairs": len(ended),
        "days": len(eligible),
        "observed_day": top,
        "interior_n": len(interior),
        "phase_n": len(phase),
        "methods": records,
    }


def summarize(rows, modes=MODES):
    summary = {}
    for mode in modes:
        all_rows = [x["methods"][mode] for v in rows.values() for x in v.values() if x["observed_day"]]
        change = {d: mean(x["methods"][mode]["change"] for x in v.values()) for d, v in rows.items()}
        peak = {
            d: mean(abs(x["methods"][mode]["signed_error"]) for x in v.values() if x["observed_day"])
            for d, v in rows.items()
        }
        lags = [abs(v["lag"]) for v in all_rows if v["lag"] is not None]
        against = {
            name: sum(
                change[d] < mean(x["methods"][name]["change"] for x in v.values()) for d, v in rows.items()
            )
            for name in ("base", "hold")
        }
        summary[mode] = {
            "dates": change,
            "rmse": mean(change.values()),
            "amplitude": mean(peak.values()),
            "events": len(all_rows),
            "same": sum(r["same_sign"] for r in all_rows),
            "wins": against,
            "delay": median(lags) if lags else None,
            "within_one_day": sum(t <= 1 for t in lags),
            "event_days": len(lags),
        }
    for x in summary.values():
        x["passed"] = 3 * x["same"] >= 2 * x["events"] and all(
            x["wins"][k] >= 5 and x["rmse"] < summary[k]["rmse"] and x["amplitude"] < summary[k]["amplitude"]
            for k in ("base", "hold")
        )
    return summary


def run(root, archive, out, study="daylight", name="events", folder="scores", modes=MODES):
    frozen = load(out / (study + ".json"))
    prior = load(OLD.parent / "delta_heat_renewal_20261230" / "results.json")
    records = {}
    with closing(connect(archive)) as conn:
        for d in KEYS:
            case = frozen["issues"][d]
            issue = case["meta"]["issue"]
            n = int(case["meta"]["supported_h"] * 4)
            records[d] = {}
            with (
                np.load(out / folder / (d + ".npz")) as fc,
                np.load(root / "heatrenewal" / (d + ".npz")) as old,
            ):
                t = fc["times"][:n]
                np.testing.assert_array_equal(t, old["times"][:n])
                assert list(fc["sites"]) == list(old["sites"]) == list(SITES)
                for j, s in enumerate(SITES):
                    if s not in case["metrics"]["all"]:
                        continue
                    hist = readings(conn, s, issue - 25 * 3600, issue)
                    assert max(hist) <= issue
                    methods = {m: fc[m][:n, j].astype(float) for m in modes if m not in ("hold", "fallback")}
                    methods["fallback"] = old["base"][:n, j].astype(float)
                    methods["hold"] = np.full(n, hist[max(hist)][0])
                    actual = readings(conn, s, issue + 1, int(t[-1]))
                    obs = np.array([actual.get(int(a), (np.nan, None))[0] for a in t])
                    valid = np.isfinite(obs)
                    for k, v in methods.items():
                        saved = (
                            case["metrics"]["all"][s][k]
                            if k != "fallback"
                            else prior["issues"][d]["metrics"]["all"][s]["base"]
                        )
                        assert metric(v[valid] - obs[valid]) == saved
                    records[d][s] = events(obs, methods)
    assert sum(x["n"] for r in records.values() for x in r.values()) == 50345
    data = {"events": records, "summary": summarize(records, modes)}
    (out / (name + ".json")).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["summary"]["residual"])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
