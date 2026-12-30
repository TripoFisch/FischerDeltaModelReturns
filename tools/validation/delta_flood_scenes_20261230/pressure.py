"""Transfer a prior mean to the next interval with later external head and rain."""

from datetime import datetime, timedelta

import numpy as np
from address import save
from boundary import hours
from fields import PAIRS, PRIMARY, geometry, inputs, read
from forcing import AREA, EVENT, receipts
from forward import error, pool
from frame import tile
from lift import CAP
from precip import HERE, digest


def flow(lift, law, c):
    if law == "power":
        return np.minimum(CAP, c / np.maximum(lift, 1e-12))
    if law == "quadratic":
        return CAP * np.sqrt(np.maximum(0.0, 1.0 - np.maximum(0.0, lift) / c))
    raise ValueError(law)


def fit(observed, law, target):
    assert len(observed) > 0
    low, high = 1.0e-10, 1.0e6
    if (
        not flow(observed, law, low).mean()
        <= target
        <= flow(observed, law, high).mean()
    ):
        return None
    for _ in range(84):
        mid = (low + high) * 0.5
        if flow(observed, law, mid).mean() < target:
            low = mid
        else:
            high = mid
    assert abs(flow(observed, law, mid).mean() - target) < 1e-7
    return mid


def clock(readings, a, b, shift):
    origin = datetime.fromisoformat(a) + timedelta(hours=shift)
    count = 24 * (datetime.fromisoformat(b) - datetime.fromisoformat(a)).days
    return np.array(
        [readings.get(origin + timedelta(hours=i), np.nan) for i in range(count)]
    )


def simulate(curve, river, dt, start, rain, law, c, gap, nstep):
    dt = dt / len(river) / nstep
    add = rain / len(river) / nstep
    volume = start
    sent = 0.0
    clipped = 0
    capped = 0
    for stage in river:
        for _ in range(nstep):
            h = curve.elevation(volume)
            if law == "fixed":
                q = c
            elif np.isfinite(stage):
                q = float(flow(stage - h, law, c))
            else:
                q = gap
            assert 0 <= q <= CAP
            capped += int(q == CAP)
            available = volume + add
            release = min(available, q * dt)
            clipped += int(release < q * dt)
            volume = available - release
            sent += release
    assert volume >= 0
    err = abs(start + rain - volume - sent)
    assert err < 1e-4
    return {
        "remaining_m3": volume,
        "end_m": float(curve.elevation(volume)),
        "released_m3": sent,
        "residual_m3": err,
        "clipped": clipped,
        "capped": capped,
        "steps": nstep * len(river),
    }


def trial(first, origin, shift, readings, precip, beds, curve, data, raw):
    target = PRIMARY[origin]
    history = clock(readings, first, origin, shift)
    future = clock(readings, origin, target, shift)
    past_mm = precip[first]
    rain_m3 = precip[origin] * 0.001 * AREA
    out = {
        "past_hours": len(history),
        "observed_hours": int(np.isfinite(history).sum()),
        "incoming_m3": rain_m3,
        "interval_hours": len(future),
        "missing": int(np.isnan(future).sum()),
        "rules": {},
    }
    for i, name in enumerate(("majority", "core")):
        record = raw[name][origin]
        dt = record["elapsed_s"][target]
        tests = []
        for fold in record["folds"]:
            obs = data[target][i]
            hold = tile != fold["phase"]
            seed = fold["inputs"]
            prior_volume = seed["earlier_m3"]
            start = seed["issue_m3"]
            gross = (
                seed["rates"]["volume"]["rate"]
                + past_mm * 0.001 * AREA / seed["elapsed_s"]
            )
            hs = np.array(
                [
                    curve.elevation(v)
                    for v in np.linspace(
                        prior_volume, start, len(history), endpoint=False
                    )
                ]
            )
            lifts = (history - hs)[np.isfinite(history)]
            entries = {}
            base = simulate(curve, future, dt, start, rain_m3, "fixed", gross, 0.0, 1)
            baseline = beds[i] < base["end_m"]
            base["score"] = error(obs, baseline, hold, baseline)
            entries["fixed"] = base
            params = {}
            for law in ("power", "quadratic"):
                c = fit(lifts, law, gross)
                params[law] = c
                if c is None:
                    continue
                for gap in (0.0, CAP):
                    for nstep in (1, 2):
                        run = simulate(
                            curve, future, dt, start, rain_m3, law, c, gap, nstep
                        )
                        run["score"] = error(
                            obs, beds[i] < run["end_m"], hold, baseline
                        )
                        entries[
                            law + ("_idle_" if gap == 0 else "_cap_") + str(nstep)
                        ] = run
            tests.append(
                {
                    "phase": fold["phase"],
                    "gross_m3_s": gross,
                    "fit": params,
                    "runs": entries,
                }
            )
        combined = {
            key: pool([v["runs"][key]["score"] for v in tests])
            for key in sorted(set(tests[0]["runs"]) & set(tests[1]["runs"]))
        }
        out["rules"][name] = {
            "folds": tests,
            "combined": combined,
            "untouched_net": record["combined"]["volume"][target],
        }
    return out


def main():
    for k, v in read(HERE / "lift.json")["sha256"].items():
        assert digest(HERE / k) == v
    raw = receipts()
    readings, _ = hours(EVENT)
    _, data, _ = inputs()
    _, beds, curve = geometry()
    tests = {}
    for site, rain in read(HERE / "budgets.json").items():
        series = rain["0"]["interval_mm_by_start"]
        if None in series.values():
            continue
        cases = {}
        for a, b in PAIRS[:2]:
            cases[b] = {
                str(shift): trial(a, b, shift, readings, series, beds, curve, data, raw)
                for shift in (0, 12)
            }
            for mode, v in cases[b].items():
                print(site, b, mode)
                for label, t in v["rules"].items():
                    print(label, {k: r["error"] for k, r in t["combined"].items()})
                    if label == "majority" and mode == "0":
                        previous = rain["0"]["changes"][b]["majority"]["whole"][
                            "combined"
                        ]["observed_next_rain"]
                        assert t["combined"]["fixed"]["error"] == previous["error"]
        tests[site] = cases
    assert tests
    save(
        HERE / "pressure.json",
        {
            "cases": tests,
            "sha256": {
                k: digest(HERE / k) for k in ("pressure.md", "pressure.py", "lift.json")
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
