"""Can yesterday's change and the latest reading correct a lagged thermal initial condition?"""
from collections import defaultdict
from math import exp, expm1, fsum

from morgan_exchange import CAPACITY, EXCHANGE, channel, evaluate
from morgan_memory import (
    BANDS, DAY, DELAYS, H, HERE, LEADS, QUARTERS, TRIAL, YEARS, climatology, daily, day_key,
    history, normal_values, origin, quarter, read, rounded, save, score, stamp,
)

METHODS = ("held", "fixed", "unforced", "weather", "start_only", "start_weather")


def limited(x):
    return max(0., min(x, 1.))


def weights(pairs):
    """Minimize the convex two-variable loss on a square, including its boundary."""
    assert len(pairs) >= 1
    aa = fsum(a*a for a, b, z in pairs)
    bb = fsum(b*b for a, b, z in pairs)
    ab = fsum(a*b for a, b, z in pairs)
    az = fsum(a*z for a, b, z in pairs)
    bz = fsum(b*z for a, b, z in pairs)
    candidates = {(a, b) for a in (0., 1.) for b in (0., 1.)}
    for c in (0., 1.):
        if aa > 0:
            candidates.add((limited((az-ab*c)/aa), c))
        if bb > 0:
            candidates.add((c, limited((bz-ab*c)/bb)))
    det = aa*bb - ab*ab
    if det > 0:
        a = (az*bb-bz*ab)/det
        b = (bz*aa-az*ab)/det
        if 0 <= a <= 1 and 0 <= b <= 1:
            candidates.add((a, b))

    def error(ab_pair):
        p, q = ab_pair
        return fsum((p*a + q*b - z)**2 for a, b, z in pairs)

    return min(sorted(candidates), key=error)


def change(available, latest):
    earlier = latest - DAY
    if earlier not in available:
        return 0., False
    return available[latest]-available[earlier], True


def factors(section):
    # Daily means of the same exponential zero-air response, independent of weather.
    h = EXCHANGE * DAY/(section["depth"]*CAPACITY)
    return {l: exp(-(l-1)*h)*(-expm1(-h))/h for l in LEADS}


def fit(past, decay):
    assert past and all(stamp(t).year in YEARS for t in past)
    means = daily(past)
    norms = climatology(means)
    groups = defaultdict(list)
    for y in YEARS:
        normal = normal_values(norms, y)
        for t in range(origin(y, 1, 5), origin(y, 12, 18), DAY):
            q = quarter(t)
            if q not in QUARTERS:
                continue
            for lag in DELAYS:
                h = history(past, t, lag, normal)
                if h is None:
                    continue
                diff, paired = change(past, h["last"])
                for l in LEADS:
                    target = t+(l-1)*DAY
                    if target not in means or day_key(target) not in normal:
                        continue
                    base = normal[day_key(target)] + h["anomaly"]*decay[l]
                    groups[lag, q, l].append((h["held"]-base, diff, means[target]-base, y, paired))
    result = {}
    for lag in DELAYS:
        for q in QUARTERS:
            for l in LEADS:
                rows = groups[lag, q, l]
                years = sorted({r[3] for r in rows})
                assert len(years) >= 5 and len(rows) >= 100
                hold, trend = weights([r[:3] for r in rows])
                result[lag, q, l] = dict(years=years, n=len(rows), no_pair=sum(not r[4] for r in rows),
                                         hold=hold, trend=trend)
    return result


def prediction(values, gains, diff):
    base = values["unforced"]
    w = gains["hold"]
    water = base + w*(values["held"]-base) + gains["trend"]*diff
    return dict(start_only=water, start_weather=water + (1-w)*(values["weather"] - base))


def decision(table):
    failures = []
    better = []
    key = "start_weather"
    for label in BANDS:
        g = table["bands"][label]
        trial = g[key]
        if trial["rmse"] > .95*g["held"]["rmse"] or not g["held"]["rmse"]:
            failures.append(f"{label} vs holding")
        if trial["rmse"] > (.95 if label == "1-3" else 1.05)*g["weather"]["rmse"]:
            failures.append(f"{label} vs original weather")
        if trial["rmse"] < g["start_only"]["rmse"]:
            better.append(label)
        if label == "8-14" and trial["width"] >= g["held"]["width"]:
            failures.append("week two spread")
        for c in ("held", "weather"):
            if trial["wrong"] > g[c]["wrong"]:
                failures.append(f"{label} category errors vs {c}")
        for q in QUARTERS:
            block = table["quarters"][str(q)][label]
            if block[key]["rmse"] > 1.05*block["held"]["rmse"]:
                failures.append(f"quarter {q} {label} vs holding")
    if len(better) < 2 or "8-14" not in better:
        failures.append("weather contribution")
    for day, g in table["lead"].items():
        if g[key]["rmse"] > 1.05*g["held"]["rmse"]:
            failures.append(f"day {day} vs holding")
        if day == "1" and g[key]["rmse"] > .95*g["weather"]["rmse"]:
            failures.append("day 1 vs original weather")
    return dict(passed=not failures, failures=failures, weather_helped=better)


def calculate():
    raw = read(HERE / "temperatures.json")
    past = {t: v for t, v, m in raw["observations"] if stamp(t).year in YEARS and m <= TRIAL}
    decay = factors(channel())
    frozen = fit(past, decay)
    old = evaluate()
    assert old == read(HERE / "exchange.json")
    data = {t: (v, m) for t, v, m in raw["observations"]}
    evidence = read(HERE / "memory.json")
    result = dict(gains={f"{lag}-{q}-{l}": g for (lag, q, l), g in frozen.items()}, delays={})
    for lag in DELAYS:
        group = old["delays"][str(lag)]
        state = {}
        for h in evidence["delays"][str(lag)]["clocks"]:
            issue = h["issue"]
            last = h["last"]
            assert last <= issue-lag*H
            available = {t: data[t][0] for t in (last, last-DAY) if t in data and data[t][1] <= issue}
            assert available[last] == h["held"]
            diff, paired = change(available, last)
            state[issue] = dict(change=diff, paired=paired, anomaly=h["anomaly"])
        assert len(state) == 25
        for row in group["rows"]:
            issue, lead = row["issue"], row["lead"]
            p = row["predictions"]
            assert abs(p["unforced"]-p["season"]-decay[lead]*state[issue]["anomaly"]) < 1e-7
            p.update(prediction(p, frozen[lag, quarter(issue), lead], state[issue]["change"]))
        metrics = score(group["rows"], METHODS)
        result["delays"][str(lag)] = dict(starts={str(k): v for k, v in state.items()},
                                         rows=group["rows"], scores=metrics, decision=decision(metrics))
    return rounded(result)


if __name__ == "__main__":
    out = calculate()
    save(HERE / "initial.json", out)
    for label, g in out["delays"].items():
        print(label, sum(not s["paired"] for s in g["starts"].values()), g["decision"])
        for k, block in g["scores"]["bands"].items():
            print(k, [[round(block[m][name], 3) for m in METHODS] for name in ("rmse", "wrong", "width")])
