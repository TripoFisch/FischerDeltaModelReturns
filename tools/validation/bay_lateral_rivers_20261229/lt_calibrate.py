"""Global resistance on three laboratory shapes. Field data never enter here."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from flume_measurements import CHALLENGE, MYERS, TRAIN
from flume_newcastle import SITES
from scipy.optimize import least_squares

from lt_momentum import VARIABLE, response
from lt_profiles import grid, levels, profile
from lt_sources import MAIN, OLD, SETUPS, read, save, site


@lru_cache
def settings():
    return read("transfer", OLD)["fitted"]


@lru_cache
def reference(key, n=96, variant="standard"):
    h, q = levels(key)
    wet = grid(key, n, variant == "limits").wet(h, variant != "separate")
    return wet, q


def sections():
    return {
        "fit": list(TRAIN),
        "wallingford": list(CHALLENGE),
        "myers": list(MYERS),
        "newcastle": list(SITES),
        "field": list(MAIN),
    }


@lru_cache
def trained():
    return read("calibrations")["parameters"]


def characteristics(key, method, assumption="standard"):
    natural = key in SETUPS
    if natural:
        main = 0.032
        banks = {
            "standard": 0.05,
            "low": 0.04,
            "high": 0.06,
            "uniform": main,
            "archive": None,
        }[assumption]
        if banks is None:
            return site(key).n
    else:
        row = trained()[method]
        main = row["main"]
        banks = row["bench"] if profile(key).rough else main
    return np.array([banks, main, banks])


def estimate(key, method, wet, assumption="standard"):
    x = profile(key)
    n = characteristics(key, method, assumption)
    return response(wet, n, x.slope, method, settings()["exchange"]["drag"])


def calibration(method):
    def error(xx):
        main, ratio = xx
        values = []
        for key in TRAIN:
            wet, q = reference(key)
            x = profile(key)
            banks = main * ratio if x.rough else main
            out = response(wet, [banks, main, banks], x.slope, method)
            values.append(np.log(out.discharge / q))
        return np.concatenate(values)

    result = least_squares(
        error,
        [0.01, 2.0],
        bounds=([0.004, 1.0], [0.035, 10.0]),
        loss="soft_l1",
        f_scale=0.03,
        max_nfev=250,
    )
    assert result.success
    main, ratio = result.x
    return {
        "main": main,
        "bench": ratio * main,
        "ratio": ratio,
        "objective": result.cost,
        "boundary": bool(np.any(result.active_mask)),
        "calls": result.nfev,
    }


def compare_controls():
    from flume_geometry import shape
    from flume_newcastle import parsed
    from flume_physics import Params, flux

    result = {}
    for key in (*TRAIN, *CHALLENGE, *MYERS, *SITES):
        x = profile(key)
        h, _ = levels(key)
        sec = parsed()[key].sec if key in SITES else shape(key)
        now = reference(key)[0]
        result[key] = {}
        for method in ("divided", "exchange"):
            p = Params(**settings()[method])
            old = flux(sec.wet(h), p, x.rough, sec.slope, method)
            banks = p.bench if x.rough else p.main
            new = response(now, [banks, p.main, banks], x.slope, method, p.drag)
            err = np.max(abs(new.discharge / old - 1.0))
            assert err < 1.0e-8, (key, method, err)
            result[key][method] = err
    return result


def fit():
    inputs = {"training": TRAIN, "match": compare_controls()}
    p = {method: settings()[method] for method in ("divided", "exchange")}
    for method in VARIABLE:
        p[method] = calibration(method)
    save("calibrations", inputs | {"parameters": p})
    print("matched", len(inputs["match"]), "calibrated", len(VARIABLE))


if __name__ == "__main__":
    fit()
