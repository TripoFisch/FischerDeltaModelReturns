"""Report meter coverage and explicitly masked panels, including both weeks."""

import csv
import numpy as np
import json
import sys
from region_review import assembly, BANDS, CASES, HERE, compare, save, csv_rows, qual
from meter_ec import GROUPS, get_sites, digest, timeseries, forecast, design, BASE
from new_stations import supplement


def scores(label, arms):
    out = []
    for c in CASES:
        h, y, b, names, data = assembly(c, arms)
        records = get_sites(c)
        assert names == [r["name"] for r in records]
        for j, site in enumerate(records):
            for band, (lo, hi) in dict(BANDS, week1=(0, 168)).items():
                use = (h > lo) & (h <= hi) & np.isfinite(y[:, j])
                if use.sum() < 24:
                    continue

                def error(x):
                    return np.sqrt(np.mean((x - y[use, j]) ** 2))

                row = dict(
                    case=c,
                    site=site["site"],
                    band=band,
                    n=use.sum(),
                    excluded=(2 <= j < 10),
                    hold=error(b[j]) if np.isfinite(b[j]) else None,
                )
                for key, z in data.items():
                    row[key] = error(z[use, j])
                out.append(row)
    groups = {}
    for mode in ["all", "excluded", "included", "preserve"]:
        byarm = groups[mode] = {}
        for arm in arms:
            pool = out
            if mode in ("excluded", "included"):
                pool = [r for r in out if r["excluded"] == (mode == "excluded")]
            if mode == "preserve":
                pool = [
                    dict(r, **{arm: r["prior"] if r["excluded"] else r[arm]})
                    for r in out
                ]
            byarm[arm] = {}
            for k in ("whole", "week1", "week2", "d14"):
                z = [r for r in pool if r["band"] == k]
                r = compare(z, arm)
                byarm[arm][k] = r
    save(label + "-meter.json", groups)
    supplement(label, arms)
    for a in arms:
        v = groups["preserve"][a]["whole"]
        w = groups["all"][a]
        print(
            a,
            round(v["after"], 3),
            v["hold"]["all"]["after"],
            v["above5"],
            *(round(w[x]["after"], 2) for x in ("week1", "week2", "d14")),
        )


def checks():
    t = np.arange(1 - 60 * 96, 1) / 4
    h = np.arange(1, 14 * 96 + 1) / 4
    s = lambda x: design(x, BASE) @ np.array([2, -1, 3, 11, 1, -1, 1, 4])
    mask = np.full(len(t), np.nan)
    control = np.full(len(h), 100.0)
    assert np.array_equal(forecast(mask, h, control)[0]["tide"], control)
    y = 100 + s(t)
    v, m, b = forecast(y, h, control)
    err = np.mean((v["tide"] - 100 - s(h)) ** 2) ** 0.5
    assert err < 1
    flat = forecast(y * 0 + 100, h, control)[0]
    for a in flat:
        np.testing.assert_allclose(flat[a], 100)
    print("flat, blank and synthetic tidal tests pass", err)


if __name__ == "__main__":
    checks()
    for label, arms in GROUPS.items():
        scores("ec" + label, arms)
