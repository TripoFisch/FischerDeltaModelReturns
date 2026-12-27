"""An early-period test of sockeye timing and daily passage. No current-season data."""
from math import ceil, fsum, sqrt
from statistics import fmean

from lock_history import HERE, days, read, save

TRAIN = tuple(range(2010, 2015))
TEST = (2015, 2017, 2018, 2019)
DATES = tuple(days("06-12", "07-31"))
STARTS = ("06-25", "07-02", "07-09", "07-16")
METHODS = ("held", "calendar", "recent")
BANDS = {"1-3": range(1, 4), "4-7": range(4, 8), "8-14": range(8, 15)}
SHARES = (10, 50, 90)


def calendar(past):
    assert tuple(sorted(past)) == TRAIN
    means = [fmean(past[y][d] for y in TRAIN) for d in DATES]
    return [fmean(means[max(0, i-2):i+3]) for i in range(len(DATES))]


def crossing(x, share):
    """First day when cumulative counts reach a fixed percentage within the season."""
    target = fsum(x)*share/100
    assert len(x) == len(DATES) and min(x) >= 0 and target > 0 and 0 < share <= 100
    return next(i for i in range(len(x)) if fsum(x[:i+1]) >= target)


def timing(base, counts):
    curves = dict(even=[1]*len(DATES), calendar=base)
    errors, comparison = {}, {}
    for pct in SHARES:
        fixed = {k: crossing(v, pct) for k, v in curves.items()}
        measured = {str(y): crossing([counts[y][d] for d in DATES], pct) for y in TEST}
        errors[str(pct)] = {k: [i-j for j in measured.values()] for k, i in fixed.items()}
        comparison[str(pct)] = dict(method={k: DATES[i] for k, i in fixed.items()},
                                    observed={k: DATES[i] for k, i in measured.items()},
                                    mae={k: fmean(map(abs, v)) for k, v in errors[str(pct)].items()})
    ok = all(c["mae"]["calendar"] < c["mae"]["even"] for c in comparison.values())
    ok &= max(map(abs, errors["50"]["calendar"])) <= 3
    return dict(by_share=comparison, error_days=errors, passed=ok)


def predict(history, base, date, lag):
    """history must stop exactly at the reporting cutoff, including the full last week."""
    i = DATES.index(date)
    stop = i-lag
    assert lag in (3, 7) and stop >= 6 and i+14 <= len(DATES)
    assert set(history) == set(DATES[:stop+1])
    prior = sum(history[d] for d in DATES[stop-6:stop+1])
    reference = fsum(base[stop-6:stop+1])
    assert reference > 0
    factor = min(prior/reference, 4.)
    return dict(cutoff=DATES[stop], recent=prior, reference=reference, scale=factor,
                predictions=[dict(date=DATES[j], lead=j-i+1, held=history[DATES[stop]],
                                  calendar=base[j], recent=factor*base[j]) for j in range(i, i+14)])


def distribution(errors):
    x = sorted(errors)
    return dict(rmse=sqrt(fmean(z*z for z in x)), bias=fmean(x), p10=x[ceil(.1*len(x))-1],
                p90=x[ceil(.9*len(x))-1], mae=fmean(map(abs, x)), limits=[x[0], x[-1]])


def score(rows):
    table = dict(n=len(rows), dates=len({(y, p["date"]) for y, p in rows}))
    for method in METHODS:
        table[method] = distribution([p[method]-p["observed"] for y, p in rows])
        table[method]["year_rmse"] = {
            str(year): distribution([p[method]-p["observed"] for y, p in rows if y == year])["rmse"]
            for year in TEST
        }
    return table


def failures(bands, totals):
    failed = []
    for control in METHODS[:2]:
        for label, block in bands.items():
            if not block[control]["rmse"] or block["recent"]["rmse"] > .95*block[control]["rmse"]:
                failed.append(label+" vs "+control)
        if not totals[control]["mae"] or totals["recent"]["mae"] > .95*totals[control]["mae"]:
            failed.append("14-day sum vs "+control)
        trial = bands["8-14"]["recent"]["year_rmse"]
        old = bands["8-14"][control]["year_rmse"]
        if sum(v < old[y] for y, v in trial.items()) < 3:
            failed.append("few years vs "+control)
        for year, value in trial.items():
            if value > 1.10*old[year]:
                failed.append(year+" week two vs "+control)
    return failed


def evaluate(base, counts, lag):
    runs, rows = [], []
    for year in TEST:
        for start in STARTS:
            history = {d: counts[year][d] for d in DATES[:DATES.index(start)-lag+1]}
            run = predict(history, base, start, lag)
            for p in run["predictions"]:
                p["observed"] = counts[year][p["date"]]
                rows.append((year, p))
            total = {k: fsum(p[k] for p in run["predictions"]) for k in (*METHODS, "observed")}
            runs.append(dict(year=year, start=start, total=total, **run))
    assert len(rows) == 224 and len(runs) == 16
    daily = {str(l): score([(y, p) for y, p in rows if p["lead"] == l]) for l in range(1, 15)}
    bands = {k: score([(y, p) for y, p in rows if p["lead"] in leads]) for k, leads in BANDS.items()}
    totals = {k: distribution([r["total"][k]-r["total"]["observed"] for r in runs]) for k in METHODS}
    failed = failures(bands, totals)
    return dict(runs=runs, overall=score(rows), daily=daily, bands=bands, totals=totals, passed=not failed,
                failures=failed)


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [rounded(v) for v in obj]
    return round(obj, 7) if isinstance(obj, float) else obj


def calculate(study):
    assert study["chart_species"] == "sockeye" and not study["passed"]
    assert [int(k) for k, row in sorted(study["years"].items()) if row["eligible"]] == list(TRAIN + TEST)
    counts = {y: {d: study["observations"][str(y)][d] for d in DATES} for y in TRAIN + TEST}
    base = calendar({year: counts[year] for year in TRAIN})
    by_lag = {str(lag): evaluate(base, counts, lag) for lag in (3, 7)}
    return rounded(dict(training=list(TRAIN), test=list(TEST), dates=list(DATES), calendar=base,
                        timing=timing(base, counts), delays=by_lag, passed=all(g["passed"] for g in by_lag.values())))


if __name__ == "__main__":
    result = calculate(read(HERE/"counts.json"))
    save(HERE/"passage.json", result)
    print(result["timing"])
    for delay, g in result["delays"].items():
        print(delay, g["failures"], g["overall"]["dates"])
        for label, b in list(g["bands"].items())+[("14", g["daily"]["14"])]:
            print(label, [round(b[k]["rmse"]) for k in METHODS],
                  [round(b["recent"][x]) for x in ("bias", "p10", "p90")])
        print("total", [round(g["totals"][m]["mae"]) for m in METHODS])
