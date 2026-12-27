"""Replay a predeclared station thermometer forecast and compare original NOAA files."""

from collections import defaultdict
from math import ceil, exp, fsum, isclose, sqrt
from statistics import fmean, median

from intake_columbia import DAY, H, HERE, read, save, utc
from longview_sources import CYCLES, hour_key

METHODS = ("held", "seasonal", "memory")
DAYS = {str(i): (i, i) for i in range(1, 15)}
BANDS = {"2-3": (2, 3), "4-7": (4, 7), "8-14": (8, 14), "1-3": (1, 3)}
SHORT = {d: DAYS[d] for d in ("1", "2", "3")} | {"1-3": (1, 3)}


def predict(hourly, calendar, cycle, delay):
    """Input at or before cutoff only, with history fixed before the target year."""
    cutoff = cycle - delay * H
    inputs = sorted(t for t in hourly if cutoff - 72 * H < t <= cutoff)
    status = dict(origin=utc(cycle), cutoff=utc(cutoff), n=len(inputs))
    if len(inputs) < 58 or cutoff - inputs[-1] > 2 * H:
        return status | dict(error="missing or stale readings"), {}
    last = inputs[-1]
    targets = list(range(cycle + H, cycle + 14 * DAY + H, H))
    support = min(calendar.get(hour_key(t), (0,))[0] for t in inputs + targets)
    status.update(last=utc(last), minimum_years=support)
    if support < 6:
        return status | dict(error="insufficient calendar"), {}
    offset = fmean(hourly[t] - calendar[hour_key(t)][1] for t in inputs)
    out = {}
    for t in targets:
        climate = calendar[hour_key(t)][1]
        out[t] = dict(
            held=hourly[last], seasonal=climate, memory=climate + offset * exp(-(t - last) / (14 * DAY))
        )
    return status | dict(anomaly_c=offset), out


def category(t):
    return int(t >= 18) + int(t >= 20.5)


def bounds(y, lo, hi):
    assert lo <= hi
    return max(0, lo - y, y - hi), max(abs(y - lo), abs(y - hi))


def rms(x):
    return sqrt(fsum(v * v for v in x) / len(x))


def score(rows, methods):
    result = dict(n=len(rows), distinct_hours=len({r[1] for r in rows}))
    if not rows:
        return result
    for m in methods:
        signed = []
        starts = defaultdict(list)
        grid = [[0] * 3 for _ in range(3)]
        for c, t, y, pred in rows:
            val = pred[m]
            error = val - y
            signed.append(error)
            starts[c].append(error)
            grid[category(y)][category(val)] += 1
        signed.sort()
        spread = sorted(rms(x) for x in starts.values())
        result[m] = dict(
            rmse=rms(signed),
            bias=fmean(signed),
            p10=signed[ceil(0.1 * len(rows)) - 1],
            p90=signed[ceil(0.9 * len(rows)) - 1],
            start_rmse=[spread[0], median(spread), spread[-1]],
            thermal_counts=grid,
        )
    if "noaa" in methods:
        for i, name in enumerate(("minimum", "maximum")):
            result["profile_" + name + "_rms"] = rms([p["bounds"][i] for c, t, y, p in rows])
    return result


def combine(groups, windows, methods):
    return {
        name: score([row for day in range(a, b + 1) for row in groups[day]], methods)
        for name, (a, b) in windows.items()
    }


def agency_hours(profile):
    cycle = profile["cycle"]
    if profile.get("unavailable"):
        return {}, []
    ready = profile["available"]
    end = profile["end"]
    assert cycle <= ready and end == cycle + 3 * DAY
    targets = [t for t in range(cycle + H, end + H, H) if ready < t]
    assert len(targets) == profile["eligible"]
    out = {}
    for t, val, lo, hi in profile["predictions"]:
        assert t in targets and t not in out and lo <= val <= hi
        out[t] = (val, lo, hi)
    return out, targets


def supported(n, total):
    return len(n) == len(total) and all(q > 0 and 0.8 * q <= v <= q for v, q in zip(n, total))


def evaluate(study, delay):
    measured = dict(study["hourly"])
    assert len(measured) == len(study["hourly"])
    long, short = defaultdict(list), defaultdict(list)
    origins = []
    for profile in study["profiles"]:
        c = profile["cycle"]
        meta, estimates = predict(measured, study["calendar"], c, delay)
        noaa, eligible = agency_hours(profile)
        potential = [sum(c + i * DAY < t <= c + (i + 1) * DAY for t in eligible) for i in range(3)]
        full, common = [0] * 14, [0] * 3
        for t, pred in estimates.items():
            if t not in measured:
                continue
            d = (t - c - 1) // DAY
            y = measured[t]
            full[d] += 1
            long[d + 1].append((c, t, y, pred))
            if t in noaa:
                val, lo, hi = noaa[t]
                common[d] += 1
                short[d + 1].append((c, t, y, pred | dict(noaa=val, bounds=bounds(y, lo, hi))))
        origins.append(
            meta
            | dict(
                scheduled=full,
                eligible=potential,
                matched=common,
                covers_full=supported(full, [24] * 14),
                covers_competitor=supported(common, potential),
            )
        )
    return dict(
        delay=delay,
        origins=origins,
        days=combine(long, DAYS | BANDS, METHODS),
        common=combine(short, SHORT, (*METHODS, "noaa")),
    )


def decision(item, paired):
    reason = []
    suffix = "competitor" if paired else "full"
    groups = item["common" if paired else "days"]
    if sum(row["covers_" + suffix] for row in item["origins"]) < 3:
        reason.append("coverage")
    for key in SHORT if paired else ("1", "2-3", "4-7", "8-14", "1-3"):
        scores = groups[key]
        if not scores["n"]:
            reason.append(key + " absent")
            continue
        controls = {"held": scores["held"]["rmse"]}
        if paired:
            controls["profile minimum"] = scores["profile_minimum_rms"]
        else:
            controls["seasonal"] = scores["seasonal"]["rmse"]
        required = key in ("1-3", "8-14")
        for name, reference in controls.items():
            value = scores["memory"]["rmse"]
            if value > reference * (0.95 if required else 1.05) or (required and reference == 0):
                reason.append(key + " vs " + name)
    return dict(passed=not reason, failed=reason)


def calculate(inputs):
    result = {}
    for season, (month, days) in CYCLES.items():
        study = inputs["seasons"][season]
        assert [utc(p["cycle"]) for p in study["profiles"]] == [
            f"2026-{month:02}-{d:02}T03:00:00+00:00" for d in days
        ]
        for delay in (2, 6):
            row = evaluate(study, delay)
            row["memory_gate"] = decision(row, False)
            row["agency_gate"] = decision(row, True)
            result[f"{season}-{delay}"] = row
    return dict(
        cases=result,
        propose_thermometer=all(r["memory_gate"]["passed"] for r in result.values()),
        propose_comparison=all(r["agency_gate"]["passed"] for r in result.values()),
    )


def compare(actual, saved):
    """Allow for platform variation in math.exp only, never in a gate or count."""
    if isinstance(saved, float):
        assert isclose(saved, actual, rel_tol=1e-13, abs_tol=1e-13)
    elif isinstance(saved, list):
        assert len(actual) == len(saved)
        for x, y in zip(actual, saved):
            compare(x, y)
    elif isinstance(saved, dict):
        assert actual.keys() == saved.keys()
        for key in saved:
            compare(actual[key], saved[key])
    else:
        assert actual == saved


if __name__ == "__main__":
    result = calculate(read(HERE / "windows.json"))
    path = HERE / "scores.json"
    if path.exists():
        compare(result, read(path))
    else:
        save(path, result)
    for name, row in result["cases"].items():
        print(name, row["memory_gate"], row["agency_gate"])
        for mode, groups in (("days", ["1", "2-3", "1-3", "4-7", "8-14"]), ("common", SHORT)):
            for key in groups:
                s = row[mode][key]
                print(
                    mode,
                    key,
                    s["n"],
                    s["distinct_hours"],
                    *(round(s[x]["rmse"], 3) for x in METHODS if x in s),
                    *(
                        [
                            round(v, 3)
                            for v in (s["noaa"]["rmse"], s["profile_minimum_rms"], s["profile_maximum_rms"])
                        ]
                        if "noaa" in s
                        else []
                    ),
                )
