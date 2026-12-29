"""Compare all raw oxygen meters with paired and independent histories."""

import numpy as np

from pw_eval import calendar_subset
from pw_models import CONTROLS, controls, pulse
from pw_score import maximum_run, summary, timing, warning
from pw_source import DAY, H, iso, read
from pw_unpaired import telemetry


def forecasts(x, age):
    w = np.array(read("arrival")["cases"]["river"]["weights"])
    n = age + 336
    est = controls(x, n)
    est["pulse"] = pulse(x, w, n)["pulse"]
    est["bounded"] = np.clip(est["pulse"], 0.0, 30.0)
    return {k: a[:, age:] for k, a in est.items()}


def severity(pred, truth, times, level):
    valid = np.isfinite(truth)
    est = pred < level
    obs = truth < level
    hourly = warning(est[valid], obs[valid])
    n = len(pred)
    valid_day = valid.reshape(n, 14, 24).all(axis=-1)

    def count(a):
        return a.reshape(n, 14, 24)[valid_day]

    pe = count(est)
    ob = count(obs)
    e = pe.sum(axis=1)
    o = ob.sum(axis=1)
    start = count(times)[:, 0]
    p_run = maximum_run(pe)
    o_run = maximum_run(ob)
    return {
        "hour": hourly,
        "distinct_observed_hours": len(np.unique(times[obs & valid])),
        "day": warning(e >= 6, o >= 6),
        "days": len(np.unique(start[o >= 6])),
        "longest": warning(p_run >= 6, o_run >= 6),
        "duration": summary(e - o),
    }


def one(guesses, truth, time):
    return {
        k: {
            "scores": timing(v - truth),
            "min": v.min(),
            "negative": (v < 0).sum(),
            "low6": severity(v, truth, time, 6.0),
            "low9_5": severity(v, truth, time, 9.5),
        }
        for k, v in guesses.items()
    }


def resample(guess, truth, launch):
    # Calendar weeks, never randomly selected individual hours.
    groups = np.unique((launch - launch[0]) // (7 * DAY), return_inverse=True)[1]
    count = groups.max() + 1
    freq = np.random.default_rng(620917).multinomial(
        count, np.full(count, 1 / count), size=4000
    )
    result = {"weeks": count, "draws": len(freq)}
    for key in ("first", "second", "short"):
        limits = {"first": slice(6), "second": slice(6, 12), "short": slice(12)}[key]
        n = np.isfinite(truth[:, limits]).sum(axis=-1)

        def aggregate(d):
            return freq @ np.bincount(groups, weights=d)

        rows = aggregate(n)

        def sqdiff(name, limits=limits):
            return np.nansum((guess[name][:, limits] - truth[:, limits]) ** 2, axis=-1)

        reports = {}
        for base in CONTROLS:
            change = sqdiff("pulse") - sqdiff(base)
            keep = rows > 0
            diff = aggregate(change)[keep] / rows[keep]
            reports[base] = {
                "mse_delta": change.sum() / n.sum(),
                "valid_draws": keep.sum(),
                "p025_p50_p975": np.quantile(diff, [0.025, 0.5, 0.975]).tolist(),
                "weeks_better": (np.bincount(groups, weights=change) < 0).sum(),
                "improved_fraction": (diff < 0).mean(),
            }
        result[key] = reports
    return result


def details(x, y, age, time, launch):
    f = forecasts(x, age)
    disjoint = calendar_subset(time)

    def scores(pred, true):
        return {k: timing(v - true)["short"] for k, v in pred.items()}

    clean = np.isfinite(y).all(axis=1)
    report = {
        "whole14": scores({k: v[clean] for k, v in f.items()}, y[clean]),
        "separate": scores({k: v[disjoint] for k, v in f.items()}, y[disjoint]),
        "separate_starts": [iso(launch[i]) for i in disjoint],
        "starts_whole": clean.sum(),
        "weekly": resample(f, y, launch),
    }
    prefix = {k: v[:, :24] for k, v in f.items()}
    report["first_day"] = {
        k: [summary(err) for err in (v - y[:, :24]).T] for k, v in prefix.items()
    }
    report["stress"] = {}
    for site in (0, 1):
        for window in (24, 48):
            for amount in (-0.3, 0.3):
                shifted = x.copy()
                shifted[:, site, -window:] += amount
                q = forecasts(shifted, age)
                if site == 1 and window == 48:
                    np.testing.assert_allclose(
                        q["pulse"], f["pulse"], atol=2e-14, rtol=0.0
                    )
                report["stress"][f"site{site}_{window}_{amount}"] = scores(q, y)
    return report


def check(tag, mode):
    t, issuance, paired, readings, support = telemetry(tag, mode == "civil")
    shift = 12 if mode == "noon" else 0
    age = int(mode in ("civil", "embargo"))
    issuance = issuance + H * shift
    launch = issuance[issuance + 14 * DAY <= t[-1]]
    idx = np.searchsorted(t, launch)
    start = idx[:, None] - age + np.arange(-47, 1)
    assert start.min() >= 0 and (t[start] <= launch[:, None]).all()
    raw = readings[:, 1, start].transpose(1, 0, 2)
    valid_pair = np.isfinite(paired[:, :, start]).all(axis=(0, 1, 3))
    valid_o = np.isfinite(raw).all(axis=(1, 2))
    assert not (valid_pair & ~valid_o).any()
    doc = {
        "requested": len(issuance),
        "in_period": len(idx),
        "paired": valid_pair.sum(),
        "oxygen": valid_o.sum(),
        "age_h": age,
        "extra": [iso(h) for h in launch[valid_o & ~valid_pair]],
    }
    if mode == "base":
        assert np.flatnonzero(valid_pair).tolist() == read("audit-" + tag)["kept"]
        doc["telemetry"] = support
    for name, valid in (
        ("both", valid_pair),
        ("raw", valid_o),
        ("extra", valid_o & ~valid_pair),
    ):
        if not valid.any() or (name == "raw" and (valid_o == valid_pair).all()):
            continue
        x = raw[valid]
        future = idx[valid, None] + np.arange(1, 337)
        times = t[future]
        assert np.all(times > launch[valid, None])
        y = readings[0, 1, future]
        p = paired[0, 1, future]
        if mode == "base" and name == "both":
            doc["robust"] = details(x, p, age, times, launch[valid])
        f = forecasts(x, age)
        obs = one(f, y, times)
        doc[name] = {
            "raw": obs,
            "missing_raw": np.isnan(y).sum(),
            "missing_paired": np.isnan(p).sum(),
        }
        if np.array_equal(y, p, equal_nan=True):
            digest = obs
            doc[name]["paired_equals_raw"] = True
        else:
            digest = one(f, p, times)
            doc[name]["paired"] = digest
        if mode == "base" and name == "both":
            np.testing.assert_allclose(
                read("scores-" + tag)["O"]["river_pulse"]["short"]["rmse"],
                digest["pulse"]["scores"]["short"]["rmse"],
                rtol=0.0,
                atol=1.0e-12,
            )
    return doc
