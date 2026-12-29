"""Routine reproducibility checks on every previously scored candidate."""

import numpy as np

from archive_hw import WORK, save, scenarios
from background_hw import climate, front, reconcile, supply
from bounds_hw import signals
from corrections import bias, momentum, repeated
from dose_hw import daily
from heat_age import generate
from stores import equilibrium, reservoirs


def run():
    out = {}
    for year, season, x in scenarios():
        cutoff = len(x["clock"]) // 2
        inputs = {
            key: (
                array[:cutoff]
                if array.ndim and array.shape[0] == len(x["clock"])
                else array
            )
            for key, array in x.items()
            if key not in ("truth", "error", "new")
        }
        n = 0
        worst = 0
        for family in (
            generate,
            equilibrium,
            reservoirs,
            bias,
            repeated,
            momentum,
            climate,
            supply,
            reconcile,
            front,
        ):
            for name, pred in family(year, season, inputs):
                with np.load(WORK / f"{name}-{year}-{season}.npz") as z:
                    diff = pred.mean(-1) - z["full"][:cutoff]
                    worst = max(worst, np.nanmax(abs(diff)))
                    np.testing.assert_allclose(
                        pred.mean(-1), z["full"][:cutoff], rtol=0, atol=1e-10
                    )
                n += 1
        y, p = daily(year, season, x)
        for group in ("interior", "rivers"):
            k = x[group]
            full = signals(x, y[:, k], p["middle"][:, k])
            # Remove even the verification ending on the final issue date.
            yshort = y[:cutoff, k].copy()
            for d in range(14):
                yshort[max(0, cutoff - d - 2) :, :, d] = np.nan
            prior = signals(inputs, yshort, p["middle"][:cutoff, k])
            np.testing.assert_allclose(prior, full[:cutoff], atol=1e-12, rtol=0)
        out[f"{year}-{season}"] = {
            "tested": n,
            "origins": cutoff,
            "maximum_difference": worst,
        }
    save("audit.json", out)


if __name__ == "__main__":
    run()
