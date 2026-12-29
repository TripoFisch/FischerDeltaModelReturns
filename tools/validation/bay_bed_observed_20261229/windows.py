"""Freeze a common column from the first fortnight. Keep test velocities separate."""

from zipfile import ZipFile

import numpy as np

from acquire import RAW
from observation import SITES, checked, get, iso, noaa, stamp
from observed import DIRECTIONS, crossing, finite, layers, match
from response import opposed
from usgs_read import clock, name

WINDOWS = ("2021-08", "2022-01", "2022-08", "2022-05")
PROFILES = ("CM24", "CM31", "TOL")


def source(z, site):
    times = clock(z, site)
    ranges = np.loadtxt(z.open(name(site, "Ranges")), delimiter=",")
    assert max(abs(np.diff(ranges) - 0.3)) < 1e-6
    take = np.zeros(len(times), bool)
    for month in WINDOWS:
        offset = times - stamp(month + "-01")
        take |= (offset >= 0) & (offset < 28 * 1440)

    def restrict(key):
        with z.open(name(site, key)) as fp:
            rows = []
            for i, line in enumerate(fp):
                if take[i]:
                    rows.append(line)
            assert i + 1 == len(times)
        return np.loadtxt(rows, delimiter=",")

    depth = restrict("Water Surface")
    along = restrict("Along-Channel Velocity")
    across = restrict("Cross-Channel Velocity")
    assert along.shape == across.shape == (take.sum(), len(ranges))
    wet = (
        (ranges[None, :] < 0.85 * depth[:, None])
        & (depth[:, None] > 0)
        & (abs(along) < 6)
        & (abs(across) < 6)
    )
    return times[take], ranges, np.where(wet, -along, np.nan)


def split(t, x, width, profile):
    idx = np.searchsorted(t, t[0] + 14 * 1440)
    if profile:
        refs = x[:idx]
        valid = np.isfinite(refs).any(1)
        if not valid.any():
            return None
        eligible = np.flatnonzero(np.isfinite(refs[valid]).mean(0) >= 0.90)
        if len(eligible) < 5:
            return None
        groups = np.split(eligible, np.flatnonzero(np.diff(eligible) > 1) + 1)
        chosen = max(groups, key=len)
    else:
        chosen = np.arange(x.shape[1] - 1)
    if len(chosen) < 5:
        return None
    y = layers(x[:, chosen])
    return {
        "height_m": width * len(chosen),
        "start_bin_one_based": int(chosen[0] + 1),
        "end_bin_one_based": int(chosen[-1] + 1),
        "fit": (t[:idx], y[:idx]),
        "test": (t[idx:], y[idx:]),
    }


def campaigns():
    for path, proof in get("support")["sources"].items():
        assert checked(path) == proof
    for site in SITES:
        t, x, _, meta = noaa(site)
        yield site, split(t, x, meta["nominal_bin_width_m"], False)
    with ZipFile(RAW / "observed.zip") as z:
        for site in PROFILES:
            times, _, x = source(z, site)
            for month in WINDOWS:
                if month == "2022-05" and site == "TOL":
                    continue
                t = np.arange(
                    stamp(month + "-01"), stamp(month + "-01") + 28 * 1440, 15
                )
                idx = np.isin(times, t)
                zlocal = np.full((len(t), x.shape[1]), np.nan)
                zlocal[np.searchsorted(t, times[idx])] = x[idx]
                yield site + "-" + month, split(t, zlocal, 0.30, True)


def usable(q):
    return q is not None and all(finite(q[k][1]).mean() >= 0.8 for k in ("fit", "test"))


def clock_summary(q):
    if q is None:
        return {"supported": False, "reason": "no supported training profile"}
    fit_t, fit = q["fit"]
    test_t, test = q["test"]
    return {
        "supported": usable(q),
        "fit_utc": iso(fit_t[0]),
        "test_utc": iso(test_t[0]),
        "last_test_utc": iso(test_t[-1]),
        "fit_count": len(fit),
        "valid_fit": finite(fit).sum(),
        "test_count": len(test),
        "valid_test": finite(test).sum(),
        "height_m": q["height_m"],
        "first_bin": q["start_bin_one_based"],
        "last_bin": q["end_bin_one_based"],
    }


def tendency(t, x):
    u = x.mean(1)
    change = 0.5 * (x[:, 0] - x[:, 1])
    coef = np.full((len(x), 3), np.nan)
    step = int(np.median(np.diff(t)))
    lag = 2 if step == 6 else 1
    for i in range(lag, len(x)):
        if np.isfinite(u[i - lag : i + 1]).all():
            coef[i] = [u[i], (u[i] - u[i - lag]) / (t[i] - t[i - lag]), 1.0]
    return coef, change


def local(t, x):
    mat, y = tendency(t, x)
    ok = finite(mat)
    a, _, rank, _ = np.linalg.lstsq(mat[ok], y[ok], rcond=None)
    assert rank == 3
    return a


def pair(mean, shear):
    return np.column_stack([mean + shear, mean - shear])


def rms(d):
    return np.sqrt(np.mean(d * d))


def score(t, obs, models, base, depthmean):
    """All arms are evaluated at the same observed timestamps and events."""
    ok = finite(obs)
    centers = crossing(t, obs.mean(1))
    true_events = [crossing(t, j) for j in obs.T]
    reference = [crossing(t, j) for j in models[base].T]
    actual = opposed(obs)
    arms = {}
    for key, trial in models.items():
        assert np.array_equal(ok, finite(trial))
        pred = opposed(trial)
        err = trial - obs
        flow = trial.mean(1) - depthmean
        closure = abs(flow[ok]).max()
        if key not in ("last", "recurrence"):
            assert closure < 1e-12
        a = arms[key] = {
            "rmse_m_s": rms(err[ok]),
            "mean_error_m_s": err[ok].mean(0).tolist(),
            "opposed_hits": (actual & pred).sum(),
            "opposed_misses": (actual & ~pred).sum(),
            "opposed_false": (~actual & pred).sum(),
            "maximum_column_departure_m_s": closure,
            "direction": {},
        }
        candidate = [crossing(t, j) for j in trial.T]
        for way in DIRECTIONS:
            center = centers[way]

            def valid(pairs):
                good = []
                for p in pairs:
                    i, j = np.searchsorted(t, [min(p), max(p)])
                    if ok[max(0, i - 1) : j + 1].all():
                        good.append(p)
                return good

            def matched(parts, way=way, center=center):
                return valid(match(t, center, [r[way] for r in parts]))

            measured = matched(true_events)
            alone = matched(true_events + candidate)
            both = matched(true_events + candidate + reference)
            v = {
                "measured": len(measured),
                "matched": len(alone),
                "missed": len(measured) - len(alone),
                "joint": len(both),
                "trial_mae_min": None,
                "base_mae_min": None,
            }
            if both:
                times = np.array(both)
                v.update(
                    trial_mae_min=abs(times[:, 1:3] - times[:, 3:5]).mean(),
                    base_mae_min=abs(times[:, 1:3] - times[:, 5:7]).mean(),
                )
            a["direction"][way] = v
    for a in arms.values():
        a["passes"] = bool(
            ok.mean() >= 0.8
            and a["rmse_m_s"] < arms[base]["rmse_m_s"]
            and all(
                r["joint"] >= 12
                and r["trial_mae_min"] < r["base_mae_min"]
                and r["missed"] <= arms[base]["direction"][w]["missed"]
                for w, r in a["direction"].items()
            )
        )
    return {
        "n": int(ok.sum()),
        "possible": len(ok),
        "opposed": int(actual.sum()),
        "arms": arms,
    }
