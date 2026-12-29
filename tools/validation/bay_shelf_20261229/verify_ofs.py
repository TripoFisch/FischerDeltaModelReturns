"""Independently check primary centered SFBOFS errors without model dependencies."""

import json
from pathlib import Path

import numpy as np


def main():
    report = json.loads(Path("sfbofs.json").read_bytes())["primary"]["all"]
    models = report["models"]
    dates = np.array(report["days"], dtype=str)
    with np.load("errors-sfbofs.npz", allow_pickle=False) as z:
        n = z["pairs"]
        np.testing.assert_array_equal(n, report["hours"])
        np.testing.assert_array_equal((n > 0).sum(0), report["starts"])
        assert np.all((n == 0) | (n >= 40))
        np.testing.assert_array_equal(np.diff(z["issue"]), 21 * 86400)
        all_sites = (n > 0).all(1)
        for key, values in models.items():
            e = z[key]
            assert e.shape == (14, 48, 7)
            np.testing.assert_array_equal(np.isfinite(e).sum(1), n)
            np.testing.assert_allclose(np.nansum(e, axis=1), 0, atol=1e-10)
            rms = np.sqrt(np.nanmean(e * e, axis=(0, 1)))
            np.testing.assert_allclose(rms, values["rmse_m"], rtol=0, atol=1e-12)
            np.testing.assert_allclose(
                rms.mean(), values["equal_rmse_m"], rtol=0, atol=1e-12
            )
            individual = np.sqrt(np.nanmean(e[all_sites] ** 2, axis=1)).mean(1)
            np.testing.assert_allclose(
                individual, values["complete_cycle_rmse_m"], rtol=0, atol=1e-12
            )
            np.testing.assert_array_equal(dates[all_sites], values["complete_days"])
    print(len(models), "centered comparisons verified")


if __name__ == "__main__":
    main()
