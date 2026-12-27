"""A daily USGS comparison at the exact forecast reference and target times."""

from collections import defaultdict
from math import ceil, exp, sqrt
from pathlib import Path
from statistics import fmean
import sys

from gulf_products import H, FT3, HERE, instant, read, save
from gulf_versions import DAY, earlier, utc
from nwm_parts import LINKS, starts, source, verify

LEADS = range(1, 15)
BANDS = {"1-3": range(1, 4), "4-7": range(4, 8), "8-14": range(8, 15)}
METHODS = ("held", "nwm", "trial")


def capture(folder):
    records = {}
    for issue in starts():
        for day in LEADS:
            for member in range(1, 5):
                name, _ = source(issue, member, day*24)
                if not (folder / (name+".json")).exists():
                    continue
                receipt = read(folder / (name+".json"))
                values = verify((folder / (name+".parts")).read_bytes(), receipt, issue, member, day*24)
                records[name] = dict(receipt=receipt, values=values)
    return records


def guidance(records, issue, rid):
    means, margins = {}, []
    for day in LEADS:
        members = []
        for member in range(1, 5):
            name, url = source(issue, member, day*24)
            if name not in records:
                return None
            info = records[name]
            ref = info["receipt"]
            assert ref["url"] == url and ref["name"] == name
            stamp = ref["header"]["modified"]
            assert stamp == ref["flow"]["modified"] and stamp >= issue
            if stamp > issue+day*DAY-H:
                return None
            members.append(info["values"][rid]["cms"])
            margins.append((stamp-issue)/H)
        means[day] = fmean(members)
    return means, [min(margins), max(margins)]


def forecast(values, issue, delay):
    anchor = earlier(values, issue, delay)
    assert anchor["ready"]
    t = anchor["last"]
    now, yesterday = [values[k][0]*FT3 for k in (t, t-DAY)]
    assert max(values[k][1] for k in (t, t-DAY)) <= issue
    for d in LEADS:
        valid = issue+d*DAY
        delta = (now-yesterday)*(1.-exp(-(valid-t)/DAY))
        yield d, now, now+max(-.5*now, min(.5*now, delta))


def score(rows):
    result = dict(n=len(rows), unique=len({t for t, _, _ in rows}))
    for k in METHODS:
        errors = sorted(pred[k]-obs for _, obs, pred in rows)
        result[k] = dict(bias=fmean(errors), rmse=sqrt(fmean(e*e for e in errors)),
                         p10=errors[ceil(.10*len(errors))-1], p90=errors[ceil(.90*len(errors))-1])
    return result


def judge(groups, per_start):
    failures = []
    for other in METHODS[:2]:
        for band in BANDS:
            g = groups[band]
            if g[other]["rmse"] == 0 or g["trial"]["rmse"] > .95*g[other]["rmse"]:
                failures.append(f"{band} improvement vs {other}")
            wins = sum(s[band]["trial"]["rmse"] < s[band][other]["rmse"] for s in per_start.values())
            if wins*2 <= len(per_start):
                failures.append(f"{band} starts vs {other}")
        for d in LEADS:
            g = groups[str(d)]
            if g["trial"]["rmse"] > 1.05*g[other]["rmse"]:
                failures.append(f"day {d} vs {other}")
    return dict(passed=not failures, failures=failures)


def assess(site, discharge, records):
    eligible = discharge["audit"]["summary"][site]["eligible"]
    values = {t: (q, m) for t, q, m in discharge["observations"][site]["times"]}
    series = {}
    excluded = []
    for origin in eligible:
        issue = instant(origin+"T00:00Z")
        forecast_set = guidance(records, issue, LINKS[site])
        if forecast_set:
            series[issue] = forecast_set
        else:
            excluded.append(origin)
    enough = len(series) >= 6 and len({utc(t)[:7] for t in series}) >= 3
    result = dict(eligible=eligible, excluded=excluded, sufficient=enough,
                  delivery_hours={utc(t)[:10]: v[1] for t, v in series.items()})
    if not enough:
        return result
    result["delays"] = {}
    for lag in (2, 6):
        by_start = {}
        grouped = defaultdict(list)
        for issue, (nwm, _) in series.items():
            pred = list(forecast(values, issue, lag))
            bucket = defaultdict(list)
            for day, held, trial in pred:
                band = next(k for k, leads in BANDS.items() if day in leads)
                target = issue + day*DAY
                pair = target, values[target][0]*FT3, dict(held=held, trial=trial, nwm=nwm[day])
                for key in (str(day), band, "all"):
                    grouped[key].append(pair)
                    bucket[key].append(pair)
            by_start[utc(issue)[:10]] = {k: score(v) for k, v in bucket.items() if k in BANDS or k == "all"}
        tab = {k: score(v) for k, v in grouped.items()}
        result["delays"][str(lag)] = dict(scores=tab, starts=by_start, decision=judge(tab, by_start))
    result["passed"] = all(g["decision"]["passed"] for g in result["delays"].values())
    return result


def rounded(data):
    if isinstance(data, dict):
        return {k: rounded(v) for k, v in data.items()}
    if isinstance(data, list):
        return [rounded(v) for v in data]
    return round(data, 7) if isinstance(data, float) else data


def evaluate(records):
    observations = read(HERE / "discharge.json")
    return rounded({s: assess(s, observations, records) for s in LINKS})


if __name__ == "__main__":
    path = HERE / "members.json"
    if len(sys.argv) == 2:
        save(path, capture(Path(sys.argv[1])))
    report = evaluate(read(path))
    save(HERE / "matched.json", report)
    for site, result in report.items():
        print(site, result["sufficient"], result["excluded"])
        for lag, outcome in result.get("delays", {}).items():
            print(lag, len(outcome["decision"]["failures"]), "failed checks")
            for band in (*BANDS, "14", "all"):
                g = outcome["scores"][band]
                print(band, g["n"], g["unique"], [round(g[k]["rmse"], 2) for k in METHODS])
