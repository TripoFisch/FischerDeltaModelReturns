"""Fit empirical residual samples once, then apply the fixed alternatives."""

import sys

from rr_band import bands, calibration
from rr_data import prepare
from rr_metrics import groups

from qh_events import tests, weeks
from qh_forecast import alignment, assemble
from qh_measure import points, thresholds
from qh_source import check, read, save


def evaluate(y):
    archived = prepare(y)
    z, p, meta = assemble(y, archived, "main")
    align = alignment(y, z, p, meta)
    ids = groups(96)
    full = ids["full"]
    main = points(z, p, full)
    for key, prior in (("mean", "mean"), ("cycle", "bounded_early_3")):
        old = align["previous"]["scores"][prior]["hours"]
        assert all(main["all"]["scores"][key]["event"][k] == v for k, v in old.items())
    save(f"alignment-{y}", align)
    save(f"hourly-{y}", main)
    save(f"weeks-{y}", weeks(z, p))
    trials = ("mean", "cycle", "parcel", "local", "median", "proxy")
    sub = {k: p[k] for k in trials}
    stress = {
        "clean": points(z, sub, full, clean=True),
        "spaced": points(z, sub, ids["spaced"]),
        "cold": points(z, sub, full, -0.3),
        "hot": points(z, sub, full, 0.3),
    }
    for mode in ("civil", "embargo", "more", "less"):
        truth, pred, _ = assemble(y, archived, mode)
        stress[mode] = points(truth, {k: pred[k] for k in trials}, full)
    save(f"stress-{y}", stress)
    older, models = thresholds(z, p)
    if y == 2023:
        save("residuals", calibration(older, models))
        save("choice", {"method": "parcel", "training": y, "n": main["all"]["n"]})
    else:
        assert read("choice")["training"] == 2023
        band = bands(older, models, read("residuals"))
        save(f"intervals-{y}", band)
        save(f"gates-{y}", tests(main, stress, band))
    print(y, main["all"]["n"], flush=True)


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "fit":
        check("pre")
        evaluate(2023)
    elif mode == "evaluate":
        check("chosen")
        evaluate(2024)
        evaluate(2026)
    else:
        raise RuntimeError("unexpected action")
