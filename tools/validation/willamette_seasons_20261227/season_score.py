"""Compare unextended and extended bulletins with Newberg measurements outside December."""

from season_cases import FT3, HERE, LEADS, read, save, travel
from season_guidance import assemble, requests_for
from upper_reaches import source
from extend_flow import BANDS, DAYS, ensemble, upstream
from math import ceil
from statistics import fmean

CONTROLS = ("held", "trial")


def pairs_for(drivers, slot, series, age, held, values):
    origin = slot["origin"]
    curves = {lid: travel.select(drivers, lid, origin, age)[1] for lid in travel.LAGS}
    cutoff = min(curves[lid][-1][0]+lag for lid, lag in travel.LAGS.items())
    for lid in travel.LAGS:
        assert curves[lid][-1][0] == slot["last"][str(age)][lid]
    _, _, trial = travel.translated(drivers, dict(origin=origin, held=held), age)
    rows = []
    for lead in LEADS:
        target = origin+lead
        if target not in values:
            continue
        prior = trial(target)
        if series is None:
            extended = prior
        else:
            changes = [upstream(curves[lid], series[lid], target-lag)-travel.value(curves[lid], origin-lag)
                       for lid, lag in travel.LAGS.items()]
            extended = max(0., held+sum(changes))
        if target <= cutoff or series is None:
            assert extended == prior
        q = values[target][0]*FT3
        err = dict(held=held-q, trial=prior-q, extended=extended-q)
        rows.append((1+(lead-1)//travel.DAY, target, err))
    return cutoff, rows


def compare(group, daily=False):
    result = {}
    for key, (low, high) in ({**BANDS, **DAYS} if daily else BANDS).items():
        chosen = [s for s in group if low <= s[0] <= high]
        scores = dict(n=len(chosen), unique=len({s[1] for s in chosen}))
        for method in (*CONTROLS, "extended"):
            errors = sorted(s[2][method] for s in chosen)
            scores[method] = dict(rmse=travel.rmse([v*v for v in errors]), bias=fmean(errors),
                                  p10=errors[ceil(.10*len(errors))-1], p90=errors[ceil(.90*len(errors))-1])
        result[key] = scores
    return result


def decision(rows, sections, scores):
    failed = []
    if sum(s["delivery"]["eligible"] for s in rows) < 9:
        failed.append("coverage")
    for split, group in sections.items():
        if group["supported"] < 3:
            failed.append(split+" support")
    for name, group in [(s, v["scores"]["11-14"]) for s, v in sections.items()] + [("14", scores["14"])]:
        for key in CONTROLS:
            if group[key]["rmse"] <= 0 or group["extended"]["rmse"] > .95*group[key]["rmse"]:
                failed.append(name+" vs "+key)
    wins, losses = [], []
    for row in rows:
        g = row["scores"]["11-14"]
        if g["extended"]["rmse"] < g["trial"]["rmse"]:
            wins.append(row["date"])
        elif g["extended"]["rmse"] > g["trial"]["rmse"]:
            losses.append(row["date"])
    if 2*len(wins) <= len(rows):
        failed.append("majority")
    for day in DAYS:
        g = scores[day]
        if g["extended"]["rmse"] > 1.05*g["trial"]["rmse"]:
            failed.append("day "+day)
    return dict(passed=not failed, failures=failed, improved=wins, worse=losses)


def replay(info, survey, slots, members, age):
    rows = []
    samples = {"Jun-Aug": [], "Sep-Nov": []}
    values = {t: (q, mod) for t, q, mod in info["gauge"]["hours"]}
    lookup = {r["origin"]: r for r in survey["screen"]["checked"] if not r["excluded"]}
    for slot in slots:
        t = slot["origin"]
        selected = lookup[t]
        delay = 2 if age == 1 else 6
        held = selected["anchors"][str(delay)]
        assert held["modified"] <= t and values[held["t"]][1] == held["modified"]
        assert values[held["t"]][0]*FT3 == held["held"] and delay <= held["delay"] <= 12
        assert held["t"] == t-held["delay"]*travel.HOUR
        streams, status = ensemble(members, slot)
        edge, pairs = pairs_for(survey["issued"], slot, streams, age, held["held"], values)
        assert len(pairs) == sum(selected["per_day"])
        name = "Jun-Aug" if selected["date"] < "2026-09" else "Sep-Nov"
        samples[name].extend(pairs)
        rows.append(dict(date=selected["date"], group=name, origin=t, cycle=slot["cycle"],
                         delivery=status, first_edge=edge, scores=compare(pairs)))
    blocks = {name: dict(scores=compare(data, True),
                         supported=sum(r["delivery"]["eligible"] for r in rows if r["group"] == name))
              for name, data in samples.items()}
    pooled = sum(samples.values(), [])
    assert len({x[1] for x in pooled}) == len(pooled) == 540
    scores = compare(pooled, True)
    return dict(starts=rows, splits=blocks, scores=scores, decision=decision(rows, blocks, scores))


def study(members):
    from extend_flow import round_display

    info, survey = read(HERE/"support.json"), read(HERE/"windows.json")
    frozen = assemble()
    assert set(members) <= {source(*task)[0] for task in requests_for(frozen)}
    runs = {str(age): replay(info, survey, frozen["timing"], members, age) for age in (1, 6)}
    return round_display(dict(runs=runs, passed=all(v["decision"]["passed"] for v in runs.values())))


if __name__ == "__main__":
    result = study(read(HERE/"members.json"))
    save(HERE/"results.json", result)
    for delay, trial in result["runs"].items():
        print(delay, trial["decision"])
        for k, data in [*trial["splits"].items(), ("all", trial)]:
            for band in (("11-14", "14") if k != "all" else (*BANDS, "14")):
                vals = data["scores"][band]
                print(k, band, vals["n"], [round(vals[x]["rmse"], 2) for x in (*CONTROLS, "extended")])
