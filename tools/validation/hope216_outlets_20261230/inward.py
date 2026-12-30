"""Retrospective constant sink plus inward supply, over physically ordered heads."""

import numpy as np
from scipy.optimize import linprog
from outlet_sources import HERE, read, emit, samples, rain
from water_balance import storage, records

G = 9.80665
CAP = 780 * 0.3048**3
LAWS = ("linear", "opening", "spill")


def supply(kind, external, internal, crest):
    """Positive inward only. Raised threshold is a screening law, not a drowned-weir rating."""
    dh = np.maximum(external - internal, 0.0)
    if kind == "linear":
        return dh
    if kind == "opening":
        return np.sqrt(2 * G * dh)
    if kind == "spill":
        return np.maximum(external - np.maximum(internal, crest), 0.0) ** 1.5
    if kind == "none":
        return np.zeros_like(dh)
    raise ValueError(kind)


def lower_upper(curve, r, shift, local):
    raw, dt = samples(r["a"], r["b"], shift)
    raw = raw + local
    v = r["begin_m3"] - r["loss_m3"] * (np.cumsum(dt) - 0.5 * dt) / np.sum(dt)
    basin = np.array([curve.level(x) for x in v])
    limited = (
        np.where(np.isfinite(raw), raw, np.nanmin(raw)),
        np.where(np.isfinite(raw), raw, np.nanmax(raw)),
    )
    assert np.all(limited[0] <= limited[1])
    assert np.all((r["end_m"] <= basin) & (basin <= r["begin_m"]))
    return dt, basin, limited


def fit(lo, hi, gross, variable=True):
    """Minimum infinity norm for a common sink P and non-negative multiplier k.
    For window i the attainable net range is [P-k*hi, P-k*lo].
    """
    lo, hi, y = map(np.asarray, (lo, hi, gross))
    if not (
        lo.shape == hi.shape == y.shape
        and len(lo) > 0
        and np.all((lo >= 0) & (hi >= lo))
    ):
        raise ValueError("Invalid factor envelope")
    unit = np.ones_like(y)
    a = np.vstack((np.c_[unit, -hi, -unit], np.c_[-unit, lo, -unit]))
    opt = linprog(
        [0, 0, 1],
        A_ub=a,
        b_ub=np.r_[y, -y],
        bounds=[(0.0, CAP), (0.0, None) if variable else (0.0, 0.0), (0.0, None)],
        method="highs-ds",
    )
    assert opt.success
    p, k, err = map(float, opt.x)
    gap = np.clip(y, p - k * hi, p - k * lo) - y
    assert p >= -1e-8 and p <= CAP + 1e-8 and k >= -1e-8
    assert abs(float(max(abs(gap))) - err) < 1e-7 and err >= -1e-8
    return dict(
        sink_m3s=p,
        multiplier=k,
        minimum_worst_m3s=err,
        interval_residuals_m3s=gap.tolist(),
    )


def synthetic():
    factor = [0.2, 0.4, 0.1]
    good = fit(factor, factor, [4.0, 3.0, 4.5])
    assert abs(good["sink_m3s"] - 5) < 1e-7 and abs(good["multiplier"] - 5) < 1e-7
    assert (
        abs(fit(factor, factor, [4.0, 3.0, 4.5], False)["minimum_worst_m3s"] - 0.75)
        < 1e-7
    )
    assert abs(fit([0, 1, 2], [0, 1, 2], [2, 4, 6])["minimum_worst_m3s"] - 2) < 1e-7
    assert fit([0, 0, 0], [0, 1, 2], [4, 3, 2])["minimum_worst_m3s"] < 1e-7
    assert abs(fit([0, 1], [1, 2], [CAP + 2, 0])["minimum_worst_m3s"] - 2) < 1e-7
    assert all(supply(k, 1, 2, 3) == 0 for k in LAWS)
    for law in LAWS:
        assert supply(law, 4, 1, 2) == supply(law, 6, 3, 4) > 0
    try:
        fit([1], [0.9], [3])
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid bounds accepted")


def run():
    synthetic()
    curve = storage()
    full = read(HERE / "budget.json")["full_area_m2"]
    cases = []
    for phase in (0, 1):
        windows = records()[phase::2]
        crest = windows[0]["begin_m"]
        for shift in (8, 7, 9):
            for local in (0.0, -0.30, 0.30):
                measured = [lower_upper(curve, r, shift, local) for r in windows]
                for law in ("none", *LAWS):
                    bounds = {}
                    for relaxed in [False, True]:
                        low = []
                        high = []
                        for r, (dt, internal, (lower, upper)) in zip(windows, measured):
                            xlo, xhi = (
                                (r["end_m"], r["begin_m"])
                                if relaxed
                                else (internal, internal)
                            )
                            low.append(
                                float(
                                    np.average(
                                        supply(law, lower, xhi, crest), weights=dt
                                    )
                                )
                            )
                            high.append(
                                float(
                                    np.average(
                                        supply(law, upper, xlo, crest), weights=dt
                                    )
                                )
                            )
                        bounds["relaxed" if relaxed else "linear_volume"] = dict(
                            low=low, high=high
                        )
                    assert np.all(
                        np.array(bounds["relaxed"]["low"])
                        <= bounds["linear_volume"]["low"]
                    )
                    assert np.all(
                        np.array(bounds["relaxed"]["high"])
                        >= bounds["linear_volume"]["high"]
                    )
                    tests = {}
                    for src in ("none", "airport", "Daymet"):
                        gross = [
                            r["net_loss_m3s"]
                            + (
                                0.0
                                if src == "none"
                                else rain(src, r["a"], r["b"])
                                * 0.001
                                * full
                                / r["seconds"]
                            )
                            for r in windows
                        ]
                        results = {
                            key: fit(v["low"], v["high"], gross, law != "none")
                            for key, v in bounds.items()
                        }
                        assert (
                            results["relaxed"]["minimum_worst_m3s"]
                            <= results["linear_volume"]["minimum_worst_m3s"] + 1e-7
                        )
                        tests[src] = dict(gross_m3s=gross, **results)
                    cases.append(
                        dict(
                            phase=phase,
                            utc_minus=shift,
                            local_adjustment_m=local,
                            law=law,
                            bounds=bounds,
                            results=tests,
                        )
                    )
    emit(
        dict(
            sink_ceiling_m3s=CAP,
            coefficient_units=dict(linear="m2/s", opening="m2", spill="m^1.5/s"),
            interpretation="Interval envelopes allow unobserved hours to span the measured range. Relaxation need not be a physically consistent trajectory.",
            cases=cases,
        ),
        "return_paths",
    )
    for law in ("none", *LAWS):
        select = [c for c in cases if c["law"] == law]
        for mode in ("linear_volume", "relaxed"):

            def err(c, source="airport"):
                return c["results"][source][mode]["minimum_worst_m3s"]

            typical = [
                round(err(c), 4)
                for c in select
                if c["utc_minus"] == 8 and not c["local_adjustment_m"]
            ]
            all_cases = [err(c, s) for c in select for s in c["results"]]
            print(
                law,
                mode,
                "base",
                typical,
                "range",
                min(all_cases),
                max(all_cases),
                "feasible",
                len([v for v in all_cases if v < 1e-7]),
                len(all_cases),
            )


if __name__ == "__main__":
    run()
