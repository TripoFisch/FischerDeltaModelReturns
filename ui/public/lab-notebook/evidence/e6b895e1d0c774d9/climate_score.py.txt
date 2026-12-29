"""Unchanged thermal support, including explicit nonresponding stations."""

import json
import os
import sys
from pathlib import Path

import numpy as np

from heat_climate import ARMS, fit, forecast
from thermal_memory import HERE, inputs, put, sun
from thermal_years import set_year
from wave_review import report


def training():
    groups, _ = inputs()
    stations = {s: {} for sites in groups.values() for s in sites}
    for y in range(2019, 2023):
        with np.load(HERE / f"climate-{y}.npz") as data:
            for s, archive in stations.items():
                archive[y] = data[s]
    result = {s: fit(a) for s, a in stations.items()}
    put("climate-coefficients.json", result)
    print("supported", [s for s in result if "wave" in result[s]])
    return result


def load_year(year):
    assert year in (2024, 2026) or (
        year == 2023 and (HERE / "climate-lock.json").exists()
    )
    set_year(year)
    groups, records = inputs()
    if year != 2026:
        with np.load(HERE / f"weather-{year}.npz") as data:
            records = {s: data[s] for s in records}
    with np.load(Path(os.environ["RESEARCH"]) / f"build/transfer-{year}.npz") as z:
        names, base, truth = z["names"].tolist(), z["forecast"][..., :6], z["obs"]
    assert names == list(records)
    return names, groups, records, base, truth


def run(year, model=forecast, methods=ARMS, label="normals"):
    names, groups, records, base, truth = load_year(year)
    coeff = json.loads((HERE / "climate-coefficients.json").read_text())
    x = np.repeat(base[..., -1:], len(methods), axis=-1)
    for i, t in enumerate(sun.ISSUES):
        for j, s in enumerate(names):
            row = base[i, j].reshape(-1, 6)
            if not np.isfinite(row[0, -1]):
                continue
            a = records[s]
            a = a[a[:, 0] <= t]
            y = model(a, t, coeff[s], row)
            if "wave" not in coeff[s] or not np.array_equal(row[:, 4], row[:, 5]):
                np.testing.assert_array_equal(y, np.broadcast_to(row[:, 5:6], y.shape))
            x[i, j] = y.reshape(14, 24, -1)
    qual = report(
        label, year, names, groups, truth, np.concatenate((base, x), axis=-1), methods
    )
    print(year, [m for m in qual if all(q["passes"] for q in qual[m].values())])


if __name__ == "__main__":
    if sys.argv[1:] == ["confirm"]:
        run(2023)
    else:
        training()
        for y in (2024, 2026):
            run(y)
