"""A frozen coupled treatment on a different historical tide and shorter storm step."""

import sys
from contextlib import chdir
from datetime import datetime
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import numpy as np

import coupled
import overspill as sp
import peaks
from original import (
    BASE,
    GRIDS,
    MAIN,
    WORK,
    H,
    accelerated,
    digest,
    frozen,
    physical,
    read,
    timed,
    trials,
)

CHECKS = ("paired", "both_00")
DONOR = BASE.parent / "bay_scheldt_20261229"
PRIVATE = WORK.parent / "scheldt"
PERIOD = "autumn"
MODEL = "crosslag"


def dates():
    original = read(DONOR / "decision.json")
    times = original["periods"][PERIOD]["calendar"]
    assert times == ["2022-10-01", "2022-10-03T00:00:00", "2022-10-17"]
    assert (
        not original["periods"]["spring"]["valid"]
        and original["periods"][PERIOD]["valid"]
    )
    manifest = DONOR / "freeze.sha256"
    assert original["lock"] == digest(manifest)
    for line in manifest.read_text().splitlines():
        h, name = line.split("  ", 1)
        assert Path(name).name == name and digest(DONOR / name) == h
    assert read("compare-crosslag.json")["passed"]
    assert read("decision-crosslag.json")["passed"]
    return times


def launch():
    assert frozen("repeat") and frozen("coupled")
    assert frozen("spill") and frozen("memory") and frozen("drylimit")
    cal = dates()
    with chdir(BASE):
        validator = import_module("validation")
    folder = PRIVATE / "lab"
    windows = {PERIOD: (cal[0], cal[2])}
    with (
        chdir(DONOR),
        patch.object(validator, "LAB", folder),
        patch.object(validator, "WINDOWS", windows),
    ):
        series, meta = validator.load(PERIOD)
    previous = read(DONOR / "decision.json")["periods"][PERIOD]["coverage"]
    assert set(meta) == set(previous) == set(H.SITES)
    for k in H.SITES:
        for f in ("usable", "native_count", "strict_00", "from", "to"):
            assert meta[k][f] == previous[k][f]
    return cal, validator, series, meta


def run_autumn(validator, series, dx, label):
    id = frozen("repeat")
    title = f"repeat-{label}-{dx}"
    assert not Path(title + ".json").exists()
    publication = read(DONOR / "models-autumn-300.json")
    flow = H.zeedata.BOUT
    if label == MODEL:
        observer = sp.Watch(coupled.Coupled(dx, MODEL), PERIOD)
    else:
        assert label == "instant"
        observer = peaks.Observer(accelerated.Iteration(physical(dx), 300), PERIOD)
    with patch.object(timed, "operator", return_value=observer):
        raw = timed.run(PERIOD, {flow: series[flow]}, 300, MAIN, (dx, 3))
    data = validator.pair(PERIOD, series, raw)
    water = raw["info"]
    assert len(raw["times"]) == 16 * 24 * 12
    data.update(
        probes=observer.report(title),
        identity=id,
        archive=digest(DONOR / "models-autumn-300.json"),
    )
    data["decision"] = trials.compare(
        data, publication["current"], publication["exterior"], publication["span"]
    )
    for site in H.TARGETS:
        for panel in CHECKS:
            assert (
                publication["current"]["stations"][site][panel]["n"]
                == data["stations"][site][panel]["n"]
            )
    if label == MODEL:
        data.update(crossings=observer.inner.audit, volume_model=observer.fields.stats)
    H.save(title, data)
    print(
        title,
        water["min_cell_volume_m3"],
        data["mean_rmse"]["paired"],
        data["probes"]["scored"]["peak_ms"],
        flush=True,
    )


def storm(dx):
    title = f"refine-pia-{dx}"
    assert not Path(title + ".json").exists()
    with patch.object(sp, "DT", 150):
        solver = coupled.Coupled(dx, MODEL)
        assert solver.dt == 150
        with patch.object(peaks, "Observer", sp.Watch):
            _, report = peaks.solve(solver, title, "pia", 150)
    assert solver.audit["steps"] == solver.fields.stats["steps"] == 2016
    report.update(
        identity=frozen("repeat"),
        crossings=solver.audit,
        volume_model=solver.fields.stats,
    )
    H.save(title, report)
    print(
        title,
        report["mean_rmse"]["paired"],
        report["probes"]["scored"]["peak_ms"],
        flush=True,
    )


def check(case, baseline, dx):
    site = {}
    for panel in CHECKS:
        site[panel] = {
            name: case["stations"][name][panel]["rmse"]
            - baseline["stations"][name][panel]["rmse"]
            for name in H.TARGETS
        }
    a = case["hydraulics"]
    b = baseline["hydraulics"]
    wave = case["probes"]["scored"]
    peak = wave["peak_ms"]
    prior = baseline["probes"]["scored"]["peak_ms"]
    relative = peak / prior - 1.0
    prism = a["mean_scored_prism_m3"] / b["mean_scored_prism_m3"] - 1.0

    def clock(r):
        value = r["first_closed"]
        return 0.0 if value is None else datetime.fromisoformat(value).timestamp()

    timing = clock(a) - clock(b)
    grades = {
        "stages": max(abs(d) for p in site.values() for d in p.values()) <= 0.02,
        "velocity": peak <= 8.0 and wave["max_reference_froude"] <= 1.0,
        "prism": abs(prism) < 0.05,
        "budget": a["net_storage_fraction_prism"] < 0.001
        and a["max_abs_flow_shut_m3s"] < 0.01,
        "positive": a["min_cell_volume_m3"] > 0.0
        and case["crossings"]["minimum_power_W"] >= -1.0
        and a["worst_signed_power_w"] >= -1.0,
        "head": max(
            abs(s["extreme"]["linear_momentum_error_m"])
            for s in case["probes"].values()
        )
        < 1.0e-7,
        "closures": a["starts"] == b["starts"],
        "previous": case["decision"]["passes"],
    }
    return {
        "dx": dx,
        "relative_prism": prism,
        "speed": peak,
        "relative_speed": relative,
        "time_change_s": timing,
        "sites": site,
        "checks": grades,
    }


def daily_omission(entry):
    samples = [v["daily"] for v in entry["stations"].values()]
    scores = np.array(
        [[[p[str(j)][k] for j in range(1, 15)] for k in ("n", "rmse")] for p in samples]
    )
    n = scores[:, 0]
    squared = n * scores[:, 1] ** 2
    smaller = (squared.sum(axis=1, keepdims=True) - squared) / (
        n.sum(axis=1, keepdims=True) - n
    )
    return np.sqrt(smaller).mean(axis=0)


def summary():
    key = frozen("repeat")
    rows = {}
    for dx in GRIDS:
        x = read(f"repeat-{MODEL}-{dx}.json")
        y = read(f"repeat-instant-{dx}.json")
        z = read(f"refine-pia-{dx}.json")
        assert x["identity"] == y["identity"] == z["identity"] == key
        autumn = check(x, y, dx)
        autumn["checks"].update(
            exact_gate=autumn["time_change_s"] == 0.0,
            enough_days=x["minimum_strict_coverage"] >= 0.90,
            speed_drop=dx != 100 or autumn["relative_speed"] <= -0.2,
            mean=all(x["mean_rmse"][p] < y["mean_rmse"][p] for p in CHECKS),
            all_stations=max(d for t in autumn["sites"].values() for d in t.values())
            <= 0.0,
        )
        # The autumn comparison allows improvements exceeding 2 cm.
        autumn["checks"]["stages"] = all(
            max(v.values()) <= 0.02 for v in autumn["sites"].values()
        )
        omit = daily_omission(x) - daily_omission(y)
        autumn["omit_day_mean_change_m"] = omit.tolist()
        pia = check(z, read(f"crosslag-pia-{dx}.json"), dx)
        pia["checks"].update(
            pressure_limit=abs(pia["time_change_s"]) <= 300.0,
            stable_speed=abs(pia["relative_speed"]) <= 0.20,
        )
        rows[dx] = {"autumn": autumn, "pia": pia}
    rates = {
        p: rows[100][p]["speed"] / rows[200][p]["speed"] - 1.0
        for p in ("autumn", "pia")
    }
    ok = {
        p: bool(
            abs(rates[p]) <= 0.20
            and all(all(r[p]["checks"].values()) for r in rows.values())
        )
        for p in rates
    }
    H.save(
        "repeat-evidence",
        {
            "cases": rows,
            "resolution_change": rates,
            "numerical_pass": ok,
            "spring": "unsupported",
            "complete_transfer": False,
        },
    )
    print(ok, rates, flush=True)


if __name__ == "__main__":
    assert frozen("repeat") and frozen("coupled")
    for mode in sys.argv[1:]:
        if mode == "storm":
            for dx in GRIDS:
                storm(dx)
        elif mode == "review":
            summary()
        else:
            clock, trial, values, evidence = launch()
            if mode == "check":
                assert not Path("repeat-support.json").exists()
                H.save(
                    "repeat-support",
                    {
                        "identity": frozen("repeat"),
                        "calendar": clock,
                        "autumn": evidence,
                        "spring": "unavailable",
                    },
                )
                print({s: v["usable"] for s, v in evidence.items()})
                continue
            assert mode in ("instant", MODEL)
            with patch.dict(H.zeedata.CALENDAR, {PERIOD: clock}):
                for dx in GRIDS:
                    run_autumn(trial, values, dx, mode)
