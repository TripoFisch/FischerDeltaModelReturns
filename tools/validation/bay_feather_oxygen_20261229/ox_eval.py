"""Use one summer for selection and the next eligible summer for testing."""

from __future__ import annotations

import sys

import numpy as np

from ox_map import read, save
from ox_models import chemical, heat, output, water_of
from ox_route import lag_table
from ox_score import alarm_table, bounds, chart, coverage, gate
from ox_sources import SCENARIOS, audit, sample, source


def choose(rows, exclude=()):
    return min(
        (k for k in rows if k not in exclude),
        key=lambda k: (rows[k]["all"]["daily"]["rmse"], k),
    )


def observations(target, z, mode="oxygen"):
    return {k: chart(target[mode], x, target["flag"]) for k, x in z.items()}


def sensitivity(f, y, pick, meta):
    x, z = output(f, pick["heat"])
    k = pick["oxygen"]
    names = ("hold", "mean", k)
    table = observations(y, {j: z[j] for j in names})
    alerts = {j: alarm_table(y, z[j], x[water_of(j, pick["heat"])]) for j in names}
    return {"support": meta, "comparison": table, "gate": gate(table, k, alerts)}


def hindsight(f, y, z, pick):
    # Isolate the impact of giving the column a perfect future temperature,
    # retaining every pre-launch input and restricting to complete paths.
    good = np.isfinite(y["temp"]).all(axis=(1, 2))
    if not good.any():
        return {"runs": 0}
    alt = {k: v[good] if isinstance(v, np.ndarray) else v for k, v in f.items()}
    trial = chemical(alt, y["temp"][good])
    out = {}
    for k in {pick["oxygen"], "middle_none", "capacity", "level", "phase"}:
        x = z[k][good]
        out[k] = {
            "forecast": chart(y["oxygen"][good], x, y["flag"][good]),
            "observed_water": chart(
                y["oxygen"][good], trial.get(k, x), y["flag"][good]
            ),
        }
    return {"runs": int(good.sum()), "methods": dict(sorted(out.items()))}


def run(y):
    development = y == 2024
    if not development:
        from ox_lock import selected

        selected()
        pick = read("selection")
    raw = source(y)
    f, obs, meta = sample(y, "main", raw)
    assert len(f["history"]) >= 8
    ts = observations(obs, heat(f), "temp")
    water = choose(ts) if development else pick["heat"]
    x, z = output(f, water)
    table = observations(obs, z)
    key = choose(table, ("hold", "mean", "repeat")) if development else pick["oxygen"]
    names = ("hold", "mean", "repeat", key, "middle_none")
    if development:
        pick = {"heat": water, "oxygen": key}
        save("selection", pick)
        band = {k: bounds(obs["oxygen"], z[k]) for k in dict.fromkeys(names)}
        save("historical", band)
    else:
        band = read("historical")
        score = {k: coverage(obs["oxygen"], z[k], band[k]) for k in band}
        save("coverage", score)
    alerts = {j: alarm_table(obs, v, x[water_of(j, water)]) for j, v in z.items()}
    july = np.array(meta["kept"]) >= 22
    later = {k: v[july] for k, v in obs.items()}
    julytest = observations(later, {j: v[july] for j, v in z.items()})
    julyalerts = {
        j: alarm_table(later, z[j][july], x[water_of(j, water)][july]) for j in names
    }
    stress = {}
    for case in SCENARIOS[1:]:
        alt = source(y, True) if case == "civil" else raw
        hist, target, clock = sample(y, case, alt)
        stress[case] = sensitivity(hist, target, pick, clock)
    quality = audit(*raw[1:])
    save(f"support-{y}", {"support": meta, "qc": quality})
    save(f"lags-{y}", lag_table(raw[1]))
    save(f"water-{y}", ts)
    save(f"oxygen-{y}", table)
    save(f"warning-{y}", alerts)
    save(
        f"july-{y}", {"n": int(july.sum()), "scores": julytest, "warnings": julyalerts}
    )
    save(f"stress-{y}", stress)
    save(f"replacement-{y}", hindsight(f, obs, z, pick))
    final = {
        "selection": pick,
        "all": gate(table, key, alerts),
        "july": gate(julytest, key, julyalerts),
        "robust": {k: v["gate"]["passed"] for k, v in stress.items()},
    }
    save(f"decision-{y}", final)
    print(
        y,
        pick,
        meta["issued"],
        len(final["all"]["failures"]),
        len(final["all"]["incomplete"]),
    )


if __name__ == "__main__":
    year = int(sys.argv[1])
    assert year in (2024, 2026)
    run(year)
