"""Combine preregistered terms at issue. Score independent verification fields."""

import sys

import numpy as np
from qh_events import weeks
from qh_measure import thresholds
from qj_metrics import score
from rr_band import bands, calibration
from rr_data import prepare
from rr_metrics import scores
from source_hours import DAY, stamp

from qm_joint import align, assemble
from qm_source import check, read, save


def gates(main, daily, s, stress, band):
    tests = {"travel": s["travel"] >= 0.8 * 96}
    for lead in ("all", "day14"):
        a = main[lead]["scores"]
        d = daily[lead]["scores"]
        for c in ("hold", "bounded"):
            prefix = lead + "_" + c + "_"
            tests[prefix + "daily"] = d["joint"]["rmse"] < d[c]["rmse"]
            for k in ("hourly", "sixth"):
                tests[prefix + k] = a["joint"][k]["rmse"] < a[c][k]["rmse"]
            for k in ("miss", "false"):
                tests[prefix + k] = a["joint"]["event"][k] <= a[c]["event"][k]
        for mode in ("spaced", "civil", "embargo"):
            b = stress[mode][lead]["scores"]
            for k in ("daily", "hourly", "sixth"):
                tests[lead + "_" + mode + "_" + k] = (
                    b["joint"][k]["rmse"] <= b["bounded"][k]["rmse"] + 0.05
                )
        for key, z in band.items():
            sample = z["joint"][lead]
            tests[lead + "_" + key + "_coverage"] = 0.75 <= sample["coverage"] <= 0.85
            for metric in ("brier", "interval_score"):
                tests[lead + "_" + key + "_" + metric] = (
                    sample[metric] < z["bounded"][lead][metric]
                )
    return {"pass": all(tests.values()), "tests": tests}


def trial(y):
    archive = prepare(y)
    z, p, s = assemble(y, "main", archive)
    ids = np.arange(96)
    main = score(z, p, ids)
    averages = {k: v.mean(-1) for k, v in p.items()}
    daily = scores(z, averages, ids)
    align(y, main, daily)
    save(
        f"scores-{y}",
        {"support": s, "full": main, "daily": daily, "weeks": weeks(z, p)},
    )
    small = {k: p[k] for k in ("bounded", "joint", "hold")}
    start = archive[0]
    day = stamp(f"{y}-09-01")
    cross = (start <= day) & (start + 14 * DAY > day)
    assert cross.sum() == 14
    stress = {
        "clean": score(z, small, ids, clean=True),
        "spaced": score(z, small, ids[::14]),
        "cold": score(z, small, ids, -0.3),
        "hot": score(z, small, ids, 0.3),
        "cross": score(z, small, ids[cross]),
        "without": score(z, small, ids[~cross]),
    }
    for mode in ("civil", "embargo"):
        zz, pp, _ = assemble(y, mode, archive)
        stress[mode] = score(zz, {k: pp[k] for k in small}, ids)
    save(f"stress-{y}", stress)
    methods = {"sixth": thresholds(z, p), "daily": (z, averages)}
    if y == 2023:
        save("calibration", {k: calibration(*args) for k, args in methods.items()})
    else:
        errors = read("calibration")
        band = {k: bands(*args, errors[k]) for k, args in methods.items()}
        save(f"bands-{y}", band)
        save(f"tests-{y}", gates(main, daily, s, stress, band))
    print(y, s, main["all"]["n"], flush=True)


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "fit":
        check("pre")
        save("choice", {"method": "joint", "calibration_year": 2023})
        trial(2023)
    elif mode == "evaluate":
        check("chosen")
        trial(2024)
        trial(2026)
    else:
        raise RuntimeError("unknown action")
