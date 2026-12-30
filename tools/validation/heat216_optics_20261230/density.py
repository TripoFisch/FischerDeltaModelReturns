"""Diagnostic paired salt and temperature observations, never a salt forecast."""

import json
import os
import tomllib
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density
from measure import connect
from memory import ARCHIVE, SITES, digest, readings
from origin import KEYS, load
from paired import baseline

SOURCE = Path("regions/sf-bay-delta/dsm2.toml")
PREVIOUS = (
    Path(__file__).resolve().parent.parent / "delta_heat_branches_20261230/levels.json"
)
THERMAL = "water_temperature"
CONDUCT = "specific_conductance"
METHODS = ("common", "hold", "pair", "base")


def get(db, s, par, lo, hi):
    rows = list(
        db.execute(
            """SELECT o.t, o.value, o.qualifier, s.unit, o.fetched_at
        FROM obs o JOIN series s ON s.id=o.series_id
        WHERE s.source='cdec' AND s.site=? AND s.parameter=? AND o.t BETWEEN ? AND ?
        ORDER BY o.t""",
            (s, par, int(lo), int(hi)),
        )
    )
    unit, low, high = ("degC", -2, 45) if par == THERMAL else ("uS/cm", 1, 60000)
    count = Counter(r[0] for r in rows)
    accepted = {}
    causes = Counter()
    for time, value, flag, u, _ in rows:
        if u != unit:
            raise ValueError("Unrecognized gauge units")
        if count[time] != 1:
            causes["duplicate"] += 1
        elif flag or value is None or not low <= value <= high:
            causes["flag_or_range"] += 1
        elif time % 900:
            causes["off_quarter"] += 1
        else:
            accepted[time] = value
    return accepted, {
        "rows": len(rows),
        "kept": len(accepted),
        "excluded": dict(causes),
    }


def match(z, temperature, model, held, den):
    n = len(z) // den
    sort = np.argsort(z, kind="stable")
    first, last = sort[:n], sort[-n:]
    lo, hi = float(z[first].mean()), float(z[last].mean())
    if hi - lo < 0.5:
        return None

    def diff(left, right):
        return float(density(hi, right) - density(lo, left))

    a, b = temperature[first].mean(), temperature[last].mean()
    truth = diff(a, b)
    orig = diff(temperature.mean(), temperature.mean())
    predictions = {"common": orig, "hold": diff(held, held)}
    predictions.update(
        {k: diff(val[first].mean(), val[last].mean()) for k, val in model.items()}
    )
    return {
        "reference": truth,
        "thermal": truth - orig,
        "actual": bool(2.0 <= lo <= hi <= 35.0),
        "reverse": truth <= 0,
        "shift": [diff(a + x, b - x) - orig for x in (-0.1, 0.1)],
        "temperature_change": float(b - a),
        "predicted": predictions,
        "salinity_difference": float(hi - lo),
        "pairs": len(z),
    }


def analyze(db, s, day, t, models, index, issue, eligible):
    obs, temp_count = get(db, s, THERMAL, t[0], t[-1])
    conductivity, salt_count = get(db, s, CONDUCT, t[0], t[-1])
    history = readings(db, s, issue - 25 * 3600, issue)
    keys = set(obs) & set(conductivity)
    rec = {
        "date": day,
        "station": s,
        "temperature": temp_count,
        "conductance": salt_count,
        "quarters": len(t),
        "paired": len(keys),
        "eligible": eligible,
        "blocks": 0,
        "full_blocks": len(t) // 100,
        "tail": len(t) % 100,
    }
    rows = []
    if not eligible or not history:
        return rec, rows
    held = history[max(history)][0]
    for i in range(0, len(t) - 99, 100):
        points = [j for j in range(i, i + 100) if t[j] in keys]
        if len(points) < 80 or max(np.diff([i - 1, *points, i + 100])) > 9:
            continue
        rec["blocks"] += 1
        z = from_conductance([conductivity[t[j]] for j in points])
        temperature = np.array([obs[t[j]] for j in points])
        forecasts = {k: models[k][points, index] for k in ("base", "pair")}
        for den in (10, 5):
            line = match(z, temperature, forecasts, held, den)
            if line:
                rows.append(
                    {
                        "date": day,
                        "station": s,
                        "block": i // 100,
                        "fraction": den,
                        **line,
                    }
                )
    return rec, rows


def registry():
    cfg = tomllib.loads(SOURCE.read_text())
    z = {k["site"]: k for k in cfg["assimilation"]["stations"] if k["site"] in SITES}
    ts = {k["site"]: k for k in cfg["temp_checks"]}
    assert set(ts) == set(z) == set(SITES)
    result = {}
    for site, s in ts.items():
        x = z[site]
        assert s["channel"] == x["channel"] and s["source"] == x["source"] == "cdec"
        assert s["duration"] == x["duration"] == "E" and x["parameter"] == CONDUCT
        assert s["parameter"] == THERMAL
        result[site] = {
            "channel": s["channel"],
            "offset_ft": s["distance"] - x["distance"],
        }
    return result


def run():
    registrations = registry()
    prior = load(PREVIOUS)
    root = Path(os.environ["X"])
    readings_file = Path(os.environ["REF"])
    assert digest(readings_file) == ARCHIVE
    counts = []
    rows = []
    with closing(connect(readings_file)) as db:
        for day in KEYS:
            _, models, meta = baseline(day, root)
            t = models["times"][: int(meta["supported_h"] * 4)]
            assert t[0] == meta["issue"] + 900 and np.all(np.diff(t) == 900)
            for j, s in enumerate(SITES):
                eligible = s in prior["issues"][day]["metrics"]["all"]
                row, extra = analyze(db, s, day, t, models, j, meta["issue"], eligible)
                counts.append(row)
                rows += extra
    out = {
        "archive": ARCHIVE,
        "registry": digest(SOURCE),
        "channels": registrations,
        "coverage": counts,
        "rows": rows,
    }
    (Path(os.environ["U"]) / "density.json").write_text(
        json.dumps(out, allow_nan=False) + "\n"
    )
    print(len(rows), registrations)
    for s in SITES:
        print(
            s,
            sum(v["paired"] for v in counts if v["station"] == s),
            sum(v["blocks"] for v in counts if v["station"] == s),
            sum(v["fraction"] == 10 and v["station"] == s for v in rows),
        )


if __name__ == "__main__":
    run()
