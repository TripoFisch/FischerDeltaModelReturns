"""Pre-issue river temperatures and their later checks at Morgan City, Louisiana."""
from collections import defaultdict
from datetime import date, datetime, timezone
from math import ceil, exp, fsum, sqrt
from statistics import fmean, median
import tomllib

from morgan_water import DAY, DELAYS, H, HERE, TRIAL, origin, prior, read, save, support

YEARS = range(2015, 2022)
LEADS = range(1, 15)
QUARTERS = (2, 3, 4)
BANDS = {"1-3": range(1, 4), "4-7": range(4, 8), "8-14": range(8, 15)}
METHODS = ("held", "season", "fixed", "fitted")
FISH = HERE.parents[2] / "regions/mississippi-atchafalaya/fishing.toml"


def stamp(t):
    return datetime.fromtimestamp(t, timezone.utc).date()


def quarter(t):
    return (stamp(t).month - 1)//3 + 1


def day_key(t):
    d = stamp(t)
    day = 28 if (d.month, d.day) == (2, 29) else d.day
    return (date(2001, d.month, day) - date(2001, 1, 1)).days


def daily(data):
    days = defaultdict(list)
    for t, v in data.items():
        assert t % H == 0
        days[t//DAY*DAY].append(v)
    return {d: fmean(values) for d, values in days.items() if len(values) >= 20}


def climatology(means):
    """First average dates per year, then average those years with sufficient observations."""
    by_day = defaultdict(list)
    for t, value in means.items():
        year = stamp(t).year
        assert year in YEARS
        by_day[day_key(t)].append((year, value))
    summaries = {}
    for k in range(365):
        groups = defaultdict(list)
        for j in range(k-15, k+16):
            for year, value in by_day[j % 365]:
                groups[year].append(value)
        summaries[k] = {year: fmean(v) for year, v in groups.items() if len(v) >= 15}
    return summaries


def normal_values(summary, omit=None):
    result = {}
    for k, group in summary.items():
        values = [v for year, v in group.items() if year != omit]
        if len(values) >= 5:
            result[k] = fmean(values)
    return result


def history(values, issue, delay, normal):
    t = issue - delay*H
    stamps = [k for k in range(t, t-72*H, -H) if k in values]
    if len(stamps) < 58 or stamps[0] < t-2*H or any(day_key(k) not in normal for k in stamps):
        return None
    anomaly = fmean(values[k]-normal[day_key(k)] for k in stamps)
    return dict(count=len(stamps), last=stamps[0], held=values[stamps[0]], anomaly=anomaly)


def calibrate(past):
    assert all(stamp(t).year in YEARS for t in past)
    means = daily(past)
    summaries = climatology(means)
    pairs = defaultdict(list)
    for year in YEARS:
        normal = normal_values(summaries, year)
        for issue in range(origin(year, 1, 5), origin(year, 12, 18), DAY):
            q = quarter(issue)
            if q not in QUARTERS:
                continue
            for delay in DELAYS:
                h = history(past, issue, delay, normal)
                if h is None:
                    continue
                for lead in LEADS:
                    t = issue + (lead-1)*DAY
                    assert stamp(t).year == year
                    if t in means and day_key(t) in normal:
                        pairs[delay, q, lead].append((year, h["anomaly"], means[t]-normal[day_key(t)]))
    result = {}
    for delay in DELAYS:
        for q in QUARTERS:
            for lead in LEADS:
                rows = pairs[delay, q, lead]
                years = sorted({y for y, _, _ in rows})
                assert len(rows) >= 100 and len(years) >= 5
                raw = fsum(x*z for _, x, z in rows)/fsum(x*x for _, x, _ in rows)
                result[delay, q, lead] = dict(n=len(rows), years=years, factor=min(1., max(0., raw)))
    return normal_values(summaries), result


def forecast(h, normal, fit, delay, issue):
    assert h["last"] <= issue - delay*H
    rows = []
    for lead in LEADS:
        t = issue+(lead-1)*DAY
        base = normal[day_key(t)]
        age = (t + DAY//2 - h["last"])/DAY
        fixed = base + h["anomaly"] * exp(-age/14)
        fitted = base + h["anomaly"] * fit[delay, quarter(issue), lead]["factor"]
        rows.append(dict(issue=issue, target=t, lead=lead, predictions=dict(
            held=h["held"], season=base, fixed=fixed, fitted=fitted)))
    return rows


def run(archive):
    check = support(archive)
    assert check == read(HERE / "support.json")
    allowed = [t["issue"] for t in check["starts"] if t["ok"]]
    assert len(allowed) == 25 and all(quarter(t) in QUARTERS for t in allowed)
    obs = {t: (v, m) for t, v, m in archive["observations"]}
    past = {t: v for t, (v, m) in obs.items() if stamp(t).year in YEARS and m <= TRIAL}
    normal, fit = calibrate(past)
    audit = {}
    for delay in DELAYS:
        clocks = []
        rows = []
        for issue in allowed:
            # Do not give forecast() the later data, even with an artificial reporting delay.
            stop = issue-delay*H
            available = {t: obs[t][0] for t in range(stop-71*H, stop+H, H)
                         if t in obs and obs[t][1] <= issue}
            h = history(available, issue, delay, normal)
            gate = prior(obs, issue, delay)
            assert gate["ok"] and h["count"] == gate["available"] and h["last"] == gate["latest"]
            clocks.append(dict(issue=issue, latest_change=max(obs[t][1] for t in available), **h))
            rows.extend(forecast(h, normal, fit, delay, issue))
        assert len(rows) == 25*14
        audit[str(delay)] = dict(clocks=clocks, rows=rows)
    truth = daily({t: v for t, (v, _) in obs.items() if t >= TRIAL})
    for obj in audit.values():
        for row in obj["rows"]:
            row["observed"] = truth[row["target"]]
    return dict(normals={str(k): v for k, v in normal.items()},
                factors={f"{delay}-{q}-{l}": g for (delay, q, l), g in fit.items()}, delays=audit)

def categories():
    params = tomllib.loads(FISH.read_text("utf8"))["gulf_red_drum"]["temperature_bands"]
    assert [(p["below"], p["score"]) for p in params] == [(12, .55), (28, 1.), (99, .65)]
    return [p["below"] for p in params[:-1]]


def thermal(v):
    return int(v >= 12) + int(v >= 28)


def rms(errors):
    return sqrt(fmean(x*x for x in errors))


def summarize(rows, methods=METHODS):
    data = dict(n=len(rows), starts=len({r["issue"] for r in rows}),
                distinct_dates=len({r["target"] for r in rows}))
    for m in methods:
        errors = defaultdict(list)
        matrix = [[0]*3 for _ in range(3)]
        for row in rows:
            truth, estimate = row["observed"], row["predictions"][m]
            errors[row["issue"]].append(estimate - truth)
            matrix[thermal(truth)][thermal(estimate)] += 1
        spread = sorted(x for group in errors.values() for x in group)
        individual = [rms(g) for g in errors.values()]
        p10 = spread[ceil(.1*len(rows))-1]
        p90 = spread[ceil(.9*len(rows))-1]
        cold = sum(matrix[i][j] for i in range(3) for j in range(i))
        warm = sum(matrix[i][j] for i in range(3) for j in range(i+1, 3))
        data[m] = dict(rmse=rms(spread), bias=fmean(spread), p10=p10, p90=p90, width=p90-p10,
                       by_start=[min(individual), median(individual), max(individual)],
                       crossed_cold=cold, crossed_warm=warm, wrong=cold+warm, categories=matrix)
    return data


def score(rows, methods=METHODS):
    def by_band(records):
        return {k: summarize([r for r in records if r["lead"] in group], methods) for k, group in BANDS.items()}

    return dict(overall=summarize(rows, methods), bands=by_band(rows),
                lead={str(i): summarize([r for r in rows if r["lead"] == i], methods) for i in LEADS},
                quarters={str(q): by_band([r for r in rows if quarter(r["issue"]) == q]) for q in QUARTERS})


def decision(metrics, name):
    failures = []
    controls = ("held", "season", "fixed") if name == "fitted" else ("held", "season")
    for label, band in metrics["bands"].items():
        for c in controls:
            if band[c]["rmse"] == 0 or band[name]["rmse"] > .95*band[c]["rmse"]:
                failures.append(f"{label} RMSE vs {c}")
            if c != "season" and band[name]["wrong"] > band[c]["wrong"]:
                failures.append(f"{label} category errors vs {c}")
        if label == "8-14" and band[name]["width"] >= band["held"]["width"]:
            failures.append("week two spread")
    for day, block in metrics["lead"].items():
        if block[name]["rmse"] > 1.05*block["held"]["rmse"]:
            failures.append(f"day {day} regression")
    for q, table in metrics["quarters"].items():
        for label, block in table.items():
            if block[name]["rmse"] > 1.05*block["held"]["rmse"]:
                failures.append(f"quarter {q} {label} regression")
    return dict(passed=not failures, failures=failures)


def rounded(data):
    if isinstance(data, float):
        return round(data, 9)
    if isinstance(data, dict):
        return {k: rounded(v) for k, v in data.items()}
    if isinstance(data, list):
        return [rounded(v) for v in data]
    return data


def calculate():
    categories()
    trial = run(read(HERE / "temperatures.json"))
    for group in trial["delays"].values():
        metrics = score(group["rows"])
        group.update(scores=metrics, decision={k: decision(metrics, k) for k in ("fixed", "fitted")})
    return rounded(trial)


if __name__ == "__main__":
    output = calculate()
    save(HERE / "memory.json", output)
    for delay, trial in output["delays"].items():
        for key, g in trial["scores"]["bands"].items():
            print(delay, key, g["distinct_dates"], [[round(g[m][metric], 3) for m in METHODS]
                                                     for metric in ("rmse", "width", "wrong")])
        print(trial["decision"])
