"""Evaluate transfer to the open 2024 water-temperature study."""

import json
import sys
from pathlib import Path

import numpy as np
from season import NAMES, ROLE, SOURCE, fingerprint, load

BASE = ("hold", "guard", "confidence")
METHODS = (*BASE, "pooled_guard", "pooled_confidence")


def errors(obs, sim):
    target = obs.reshape(-1, obs.shape[-2], 24)
    raw = sim.reshape(target.shape) - target
    ok = np.isfinite(target)
    assert np.isfinite(raw[ok]).all()
    n = ok.sum(axis=2)
    valid = n >= 18
    assert np.all((n == 0) | valid)
    d = np.nansum(raw, axis=2)[valid] / n[valid]
    return {
        "days": len(d),
        "hours": int(n.sum()),
        "rmse": float(np.sqrt(np.mean(d * d))),
        "mae": float(np.mean(abs(d))),
        "hourly": float(np.sqrt(np.mean(raw[ok] ** 2))),
        "bias": float(np.mean(d)),
    }


def test(table, name):
    other = name.removeprefix("pooled_")

    def diff(k):
        return table[k][other]["rmse"] - table[k][name]["rmse"]

    bands = ["all", "week_two", "day_14"]
    parts = [k for k in table if k.startswith(("month_", "station_"))]
    checks = {
        "overall_week_two_final": all(
            table[k][name][v] < table[k][m][v]
            for m in ("hold", other)
            for k in bands
            for v in ("rmse", "mae", "hourly")
        ),
        "spaced": diff("spaced") > 0,
        "stations": sum(diff(k) > 0 for k in parts if k.startswith("station_")) >= 4,
        "worst_group": all(
            table[k][name]["rmse"] <= 1.05 * table[k][other]["rmse"] for k in parts
        ),
        "omissions": all(diff(k) > 0 for k in table if k.startswith("without_")),
    }
    contributions = {
        k: (table[k][other]["rmse"] ** 2 - table[k][name]["rmse"] ** 2)
        * table[k][name]["days"]
        for k in parts
        if k.startswith("station_")
    }
    largest = max(contributions, key=lambda k: abs(contributions[k]))
    return {
        "criteria": checks,
        "passed": all(checks.values()),
        "largest_station": largest,
        "without_largest": diff("without_" + largest),
    }


def run(root, names=METHODS, source="historical", metadata="season", label="transfer"):
    note = load(root / (metadata + ".json"))
    file = root / (source + ".npz")
    assert fingerprint(file) == note["array"]
    with np.load(file) as z:
        months = (
            z["times"].astype("datetime64[s]").astype("datetime64[M]").astype(int) % 12
            + 1
        )
        arrays = {
            k: z[k].reshape(len(months), len(NAMES), 14, 24) for k in ("truth", *names)
        }
    earlier = load(SOURCE / "memory-verification.json")["2024"]["groups"]
    output = {}
    for g, stations in ROLE.items():
        slots = [NAMES.index(s) for s in stations]
        table = {}

        def add(key, days=slice(None), sites=slots, dates=slice(None), table=table):
            def subset(n):
                return arrays[n][dates][:, sites][:, :, days]

            obs = subset("truth")
            table[key] = {k: errors(obs, subset(k)) for k in names}

        add("all")
        add("week_two", days=slice(7, 14))
        add("spaced", dates=slice(0, None, 14))
        for d in range(14):
            add("day_" + str(d + 1), days=slice(d, d + 1))
        for s, j in zip(stations, slots, strict=True):
            add("station_" + s, sites=[j])
            add("without_station_" + s, sites=[i for i in slots if i != j])
        for m in sorted(set(months)):
            add("month_" + str(m), dates=(months == m))
            add("without_month_" + str(m), dates=(months != m))
        for key in ("all", "spaced", *["day_" + str(i + 1) for i in range(14)]):
            archive = earlier[g]["spaced" if key == "spaced" else "all"]
            ref = archive["full" if key in ("all", "spaced") else key[4:]]["error"]
            for m in BASE:
                v = table[key][m]
                assert (
                    ref[m]["n"] == v["days"]
                    and max(abs(ref[m][k] - v[k]) for k in ("rmse", "mae", "bias"))
                    < 1.0e-8
                ), (g, key, m, v, ref[m])
        checks = {m: test(table, m) for m in names if m.startswith("pooled_")}
        output[g] = {"checks": checks, "metrics": table}
        print(g, checks)
        for k in ("all", "week_two", "day_14", "spaced"):
            print(
                g,
                k,
                {m: round(v["rmse"], 6) for m, v in table[k].items()},
                table[k]["hold"]["days"],
            )
    (root / (label + ".json")).write_text(
        json.dumps({"metadata": note, "results": output}, allow_nan=False, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
