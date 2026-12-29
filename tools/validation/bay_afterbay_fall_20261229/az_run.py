"""All years use the selected primary correction and the same fixed alternatives."""

import numpy as np

from az_model import PRIMARY, clean, inputs, make
from az_records import records
from az_score import effects, exposure, score, sensitivity, transfer
from az_source import YEARS, check, save


def run(year):
    data, _ = records(year)
    f, t, truth, count, models = inputs(year, "main", data)
    pred, info = make(f, models)
    report = score(truth, pred, t)
    alerts = {str(shift): exposure(truth, pred, t, shift) for shift in (0, -0.3, 0.3)}
    delta = effects(f, pred, truth)
    stable = sensitivity(truth, pred, t, clean(year, t) & (count == 24))
    mask = np.isfinite(truth) & np.isfinite(np.stack(list(pred.values()))).all(0)
    changed = abs(pred[PRIMARY] - pred["pulse"]) > 1e-10
    # The correction cannot alter the Sacramento or change missingness.
    np.testing.assert_array_equal(pred[PRIMARY][:, :5], pred["pulse"][:, :5])
    np.testing.assert_array_equal(
        np.isfinite(pred[PRIMARY]), np.isfinite(pred["pulse"])
    )
    info["altered"] = (mask & changed).sum((0, 2))
    info["last_altered"] = (mask & changed)[..., -1].sum(0)
    gates = transfer(report, alerts)
    audit = {"main": info}
    for mode in ("civil", "embargo", "strict"):
        if mode == "strict":
            z, dates, actual, previous = f, t, truth, models
        else:
            z, dates, actual, _n, previous = inputs(year, mode, data)
        v, a = make(z, previous, strict=mode == "strict")
        sub = {k: v[k] for k in ("pulse", PRIMARY)}
        audit[mode] = {"eligible": a["available"], "scores": score(actual, sub, dates)}
    save(f"starts-{year}", audit)
    save(f"scores-{year}", report)
    save(f"events-{year}", alerts)
    save(f"effects-{year}", delta)
    save(f"stress-{year}", stable)
    print(
        year,
        "eligible",
        info["available"],
        "altered",
        info["altered"],
        "passed",
        [name for name, row in gates.items() if row["daily"]],
        flush=True,
    )
    return gates


def main():
    check("chosen")
    rows = {str(y): run(y) for y in YEARS}
    accepted = {
        criterion: [
            k for k in rows["2023"] if all(g[k][criterion] for g in rows.values())
        ]
        for criterion in ("daily", "all")
    }
    save("transfer", {"tests": rows, "primary": PRIMARY, "passed": accepted})
    print(accepted)


if __name__ == "__main__":
    main()
