"""Retain every alternative and all the original comparison rules."""

import numpy as np
from rr_band import bands
from rr_data import prepare, sample
from rr_gate import rule
from rr_metrics import alerts, groups, previous, scores
from rr_model import hours

from rx_measured import release, timings
from rx_model import forecast
from rx_schedule import marks
from rx_source import RR, check, read, save


def indicator(y, z, pred):
    # The 65 F daily average screen is limited to June through September.
    end = marks(y)[2]
    use = (
        (z["dates"] <= end)
        & z["clean"]
        & np.isfinite(np.stack(list(pred.values()))).all(0)
    )
    warm = z["daily"] > (65 - 32) * 5 / 9 + 1e-10
    out = {}
    for k, v in pred.items():
        high = v > (65 - 32) * 5 / 9 + 1e-10
        out[k] = {
            "miss": (use & warm & ~high).sum(),
            "false": (use & ~warm & high).sum(),
        }
    return {
        "n": use.sum(),
        "positive": (use & warm).sum(),
        "dates": np.unique(z["dates"][use & warm]).size,
        "scores": out,
    }


def evaluate(y):
    raw = prepare(y)
    x, z, _ = sample(y, raw, "main")
    pred, src, n = forecast(y, x)
    save(f"source-{y}", release(y, raw, z, src))
    save(
        f"timing-{y}",
        {
            clock + str(clean): timings(y, raw, clock, clean)
            for clock in ("main", "civil")
            for clean in (False, True)
        },
    )
    if y == 2023:
        return None
    ix = groups(len(x["start"]))
    tables = {
        k: scores(z, pred, i)
        for k, i in ix.items()
        if k in ("full", "prior", "spaced", "late")
    }
    old = read(f"temperature-{y}", RR)
    for k, g in tables.items():
        for l in ("all", "day14"):
            np.testing.assert_allclose(
                g[l]["scores"]["clear"]["rmse"],
                old[k][l]["scores"]["clear"]["rmse"],
                rtol=0,
                atol=1e-10,
            )
    ref = previous(y, tables["prior"])
    h = hours(x, pred)
    full = ix["full"]
    exposure = {
        key: alerts(z, h, ix[key]) for key in ("full", "spaced", "prior", "late")
    }
    exposure.update({str(d): alerts(z, h, full, d) for d in (-0.3, 0.3)})
    exposure["65F"] = indicator(y, z, pred)
    stress = {}
    for mode in ("civil", "embargo"):
        f, m, _ = sample(y, raw, mode)
        options = forecast(y, f)[0]
        stress[mode] = {
            "temperature": scores(m, options, full),
            "events": alerts(m, hours(f, options), full),
        }
    interval = bands(z, pred, read("residuals"))
    gates = rule(tables, ref, stress, exposure["full"], interval)
    for k, v in gates.items():
        for l in ("all", "day14"):
            scores_at = tables["full"][l]["scores"]
            v["tests"]["clear_" + l] = (
                scores_at[k]["rmse"] < scores_at["clear"]["rmse"] - 1e-10
            )
        v["pass"] = all(v["tests"].values())
    save(f"river-{y}", {"n": n, "scores": tables, "previous": ref})
    save(f"alerts-{y}", exposure)
    save(f"stress-{y}", stress)
    save(f"uncertainty-{y}", interval)
    print(y, [k for k, v in gates.items() if v["pass"]])
    return gates


if __name__ == "__main__":
    check("chosen")
    selected = read("choice")
    assert selected["training"] == 2023
    evaluate(2023)
    save(
        "results",
        {
            "selected": selected["selected"],
            "years": {str(y): evaluate(y) for y in (2024, 2026)},
        },
    )
