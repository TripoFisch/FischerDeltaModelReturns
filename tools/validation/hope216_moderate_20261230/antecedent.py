"""Measured three-day antecedent records only. No weather or operations assumed."""

from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import urlencode
import sys
import numpy as np
from archives import (
    BASE,
    STORE,
    URL,
    INITIAL,
    EXTRA,
    source,
    read,
    digest,
    capture,
    emit,
    packet,
)
from california import FOOT, ZERO, ZONES
from historical import OLD
from history216 import response


def exposure(day):
    at = datetime.fromisoformat(day)
    earlier = at - timedelta(days=3)
    assert (
        at.year in OLD + EXTRA + (2017, 2019)
        and at.month <= 5
        and earlier.year == at.year
    )
    assert day in read(BASE / "training.json")["data"]["standard"]
    url = URL + urlencode(
        dict(
            Stations="YBY",
            SensorNums=1,
            dur_code="E",
            Start=str(earlier.date()),
            End=day,
        )
    )
    if at.year in INITIAL:
        path = Path(sys.argv[1]) / ("river-" + day + ".json")
        proof = source("statememory.json")["source"][day]
        assert digest(path) == proof["previous_sha"] and url == proof["url"]
        return read(path), dict(sha256=digest(path), url=url)
    root = STORE / "antecedent"
    if not root.exists():
        root.mkdir()
    return capture(url, root / (day + ".json"), 350000)


def acquire():
    for day in sorted(read(BASE / "training.json")["data"]["standard"]):
        try:
            values, _ = exposure(day)
            print(day, len(values), flush=True)
        except (OSError, ValueError, AssertionError) as exc:
            print(day, type(exc).__name__, getattr(exc, "code", None), flush=True)
            break


if __name__ == "__main__" and "fetch" in sys.argv:
    acquire()


def timestamps():
    pre = source("scenes.json")["scenes"]
    mapping = {
        row["utc"][:10]: row["utc"] for row in pre.values() if row["utc"][:4] < "2020"
    }
    for name, key in [("older", "scenes"), ("extra-sources", "records")]:
        for day, v in read(BASE / (name + ".json"))[key].items():
            mapping[day] = v["utc"]
    return mapping


def assess(t, values, zone, h):
    series = {}
    excluded = 0
    for v in values:
        if v["SENSOR_NUM"] != 1:
            continue
        assert v["durCode"] == "E" and v["units"] == "FEET" and v["stationId"] == "YBY"
        instant = datetime.strptime(v["obsDate"], "%Y-%m-%d %H:%M").replace(tzinfo=zone)
        seconds = (instant - t).total_seconds()
        if not -72 * 3600 <= seconds < 0:
            continue
        if v["dataFlag"].strip() or v["value"] is None or v["value"] < -100:
            excluded += 1
            continue
        val = float(v["value"]) * FOOT + ZERO
        if seconds in series:
            assert val == series[seconds]
        series[seconds] = val
    sec = np.array(sorted(series))
    height = np.array([series[i] for i in sec])
    gap = float(np.max(np.diff(np.r_[-72 * 3600, sec, 0.0])))
    info = dict(n=len(sec), excluded=excluded, gap_s=gap, supported=gap <= 1800.0)
    if info["supported"]:
        sec = np.r_[sec, 0.0]
        height = np.r_[height, h]
        z = response(sec, height)
        z["six"] = float(np.interp(-6 * 3600.0, sec, height))
        z["twelve"] = float(np.interp(-12 * 3600.0, sec, height))
        assert all(
            height.min() - 1.0e-10 <= v <= height.max() + 1.0e-10 for v in z.values()
        )
        info.update(drivers=z, change_m=float(h - height[0]))
    return info


def history():
    train = read(BASE / "training.json")["data"]
    times = timestamps()
    output = {}
    for day, values in train["standard"].items():
        t = datetime.fromisoformat(times[day])
        years = next(group for group in (INITIAL, EXTRA, OLD) if t.year in group)
        prior, receipt = exposure(day)
        current, source = packet(day, years)
        row = output[day] = dict(source=receipt, day=source, time=times[day])
        for key, zone in ZONES.items():
            if day not in train[key]:
                row[key] = dict(supported=False)
                continue
            row[key] = assess(t, prior + current, zone, train[key][day]["stage_m"])
    return output


def score(dataset, series):
    from compartments import monotone, scalar

    records = {
        k: r for k, r in dataset.items() if k in series and series[k]["supported"]
    }
    stats = {}
    for part in ("all", "north", "south"):
        estimates = {}
        for day, r in records.items():
            train = [
                k
                for k, row in records.items()
                if k[:4] != day[:4] and "qa" in row[part]
            ]
            actual = {
                k: r[part][k]["fraction"] for k in ("qa", "spectral") if k in r[part]
            }
            if not actual:
                continue
            errors = estimates[day] = {op: {} for op in actual}
            for name, input_value in series[day]["drivers"].items():
                m = monotone(
                    [series[k]["drivers"][name] for k in train],
                    [records[k][part]["qa"]["fraction"] for k in train],
                )
                guess = scalar(m, input_value)
                for op, measured in actual.items():
                    errors[op][name] = abs(guess - measured)
        summary = stats[part] = {"cases": estimates}
        for scope in ("all", "moderate", "rising", "falling"):
            names = [
                k
                for k in estimates
                if scope == "all"
                or (scope == "moderate" and 50 <= records[k]["discharge"] <= 500)
                or (scope == "rising" and series[k]["change_m"] >= 0.12)
                or (scope == "falling" and series[k]["change_m"] <= -0.12)
            ]
            metrics = summary[scope] = {}
            for op in ("qa", "spectral"):
                views = [estimates[k][op] for k in names if op in estimates[k]]
                if not views:
                    continue
                result = metrics[op] = dict(n=len(views), mae={}, without_best={})
                for name in views[0]:
                    delta = [r["instant"] - r[name] for r in views]
                    result["mae"][name] = float(np.mean([v[name] for v in views]))
                    result["without_best"][name] = (
                        (sum(delta) - max(delta)) / (len(delta) - 1)
                        if len(delta) > 1
                        else None
                    )
    return stats


def run():
    h = history()
    cases = read(BASE / "occupation.json")["observations"]
    rows = {k: score(cases, {day: r[k] for day, r in h.items()}) for k in ZONES}
    approved = []
    for method in rows["standard"]["all"]["all"]["qa"]["mae"]:
        if method == "instant":
            continue
        valid = True
        for variant in rows.values():
            for axis in ("north", "south", "all"):
                for op in ("qa", "spectral"):
                    a = variant[axis]["all"][op]
                    valid &= a["mae"][method] <= a["mae"]["instant"]
                    if axis == "all":
                        b = variant[axis]["moderate"][op]
                        valid &= (
                            a["without_best"][method] > 0
                            and b["n"] >= 4
                            and b["mae"][method] < b["mae"]["instant"]
                        )
        if valid:
            approved.append(method)
    return dict(
        input=digest(BASE / "occupation.json"), series=h, clocks=rows, passing=approved
    )


if __name__ == "__main__" and "fetch" not in sys.argv:
    r = run()
    print(r["passing"])
    for key, record in r["clocks"].items():
        for period in ("all", "moderate"):
            for op, view in record["all"][period].items():
                print(
                    key,
                    period,
                    op,
                    view["n"],
                    {k: round(v * 100, 2) for k, v in view["mae"].items()},
                )
    emit(r, "history")
