"""Test an extension only after each river bulletin runs out, on sealed historical pairs."""

from math import ceil, isfinite, isclose
from statistics import fmean

from upper_reaches import H, HERE, LINKS, RIVER, STEP, plan, read, save, source, travel
from river_files import requests_for

CONTROLS = ("model", "held", "trial")
METHODS = (*CONTROLS, "extended")
DAYS = {str(i): (i, i) for i in range(1, 15)}
BANDS = {f"{lo}-{hi}": (lo, hi) for lo, hi in travel.BANDS}


def ensemble(members, slot):
    """Reject the entire start if any required file is unavailable at the cutoff."""
    issue, origin = slot["cycle"], slot["origin"]
    assert issue == ((origin-18*H)//STEP)*STEP
    series = {lid: {} for lid in LINKS}
    delays = []
    for t in range(slot["start"], slot["end"]+STEP, STEP):
        group = {lid: [] for lid in LINKS}
        for m in range(1, 5):
            name, url = source(issue, m, (t-issue)//H)
            if name not in members:
                return None, dict(eligible=False, reason="missing member", file=name)
            info = members[name]
            receipt = info["receipt"]
            assert (receipt["name"], receipt["url"]) == (name, url)
            head, block = receipt["header"], receipt["flow"]
            assert all(head[k] == block[k] for k in ("length", "etag", "modified"))
            stamp = block["modified"]
            assert issue <= stamp <= min(block["retrieved"], head["retrieved"])
            if stamp > origin-6*H:
                return None, dict(eligible=False, reason="late file", file=name)
            delays.append((origin-stamp)/H)
            assert set(info["flows"]) == set(LINKS.values())
            for lid, rid in LINKS.items():
                value = info["flows"][rid]["cms"]
                assert isfinite(value) and value >= 0
                group[lid].append(value)
        for lid, flows in group.items():
            series[lid][t] = fmean(flows)
    return series, dict(eligible=True, min_age=min(delays), max_age=max(delays), members=len(delays))


def upstream(curve, continuation, at):
    end = curve[-1][0]
    bulletin = travel.value(curve, at)
    if at <= end:
        return bulletin
    left, fraction = divmod(at-end, STEP)
    t = end+left*STEP
    v = continuation[t]
    if fraction:
        v += (continuation[t+STEP]-v)*(fraction/STEP)
    return max(0., bulletin+(v-continuation[end]))


def predictions(drivers, start, age, slot, series):
    issue = start["origin"]
    assert issue == slot["origin"]
    curves = {lid: travel.select(drivers, lid, issue, age)[1] for lid in LINKS}
    edges = {lid: v[-1][0] for lid, v in curves.items()}
    assert edges == slot["last"][str(age)]
    earliest = min(edges[k]+lag for k, lag in travel.LAGS.items())
    _, _, trial = travel.translated(drivers, start, age)

    def extended(t):
        if series is None:
            return trial(t)
        changes = []
        for lid, lag in travel.LAGS.items():
            q = upstream(curves[lid], series[lid], t-lag)
            changes.append(q-travel.value(curves[lid], issue-lag))
        return max(0., start["held"]+sum(changes))

    assert extended(earliest) == trial(earliest)
    assert extended(issue) == trial(issue) == start["held"]
    samples = []
    for target, observed, model, measured in start["pairs"]:
        day = 1+(target-start["published"]-1)//travel.DAY
        values = (model, start["held"], trial(target), extended(target))
        assert 1 <= day <= 14 and all(isfinite(x) for x in values)
        if target <= earliest or series is None:
            assert values[2] == values[3]
        errors = {k: v-measured for k, v in zip(METHODS, values)}
        samples.append((day, target, observed, target > earliest, errors))
    return earliest, samples


def metrics(samples, lo, hi):
    selected = [s for s in samples if lo <= s[0] <= hi]
    result = dict(n=len(selected), target_times=len({s[1] for s in selected}),
                  observation_times=len({s[2] for s in selected}),
                  after_edge=sum(s[3] for s in selected))
    for method in METHODS:
        e = sorted(s[4][method] for s in selected)
        result[method] = dict(rmse=travel.rmse([v*v for v in e]), bias=fmean(e),
                              p10=e[ceil(.1*len(e))-1], p90=e[ceil(.9*len(e))-1])
    return result


def summarize(samples, by_day=False):
    groups = {**BANDS, **DAYS} if by_day else BANDS
    return {k: metrics(samples, *bounds) for k, bounds in groups.items()}


def judge(starts, sections, scores):
    failed = []
    if sum(s["delivery"]["eligible"] for s in starts) < 9:
        failed.append("fewer than nine eligible starts")
    for key, split in sections.items():
        if split["supported"] < 3:
            failed.append(key+" insufficient support")
        g = split["scores"]["11-14"]
        for control in CONTROLS:
            if g[control]["rmse"] <= 0 or g["extended"]["rmse"] > .95*g[control]["rmse"]:
                failed.append(key+" vs "+control)
    for control in CONTROLS:
        g = scores["14"]
        if g[control]["rmse"] <= 0 or g["extended"]["rmse"] > .95*g[control]["rmse"]:
            failed.append("day 14 vs "+control)
    worse, better = [], []
    for s in starts:
        g = s["scores"]["11-14"]
        if g["extended"]["rmse"] < g["trial"]["rmse"]:
            better.append(s["issue"])
        elif g["extended"]["rmse"] > g["trial"]["rmse"]:
            worse.append(s["issue"])
    if 2*len(better) <= len(starts):
        failed.append("no majority")
    for d in DAYS:
        if scores[d]["extended"]["rmse"] > 1.05*scores[d]["trial"]["rmse"]:
            failed.append(f"day {d} regression")
    return dict(passed=not failed, failures=failed, improved=better, worse=worse)


def replay(archive, drivers, timing, members, original):
    age = original["minimum_age"]
    rows, samples = [], []
    for start, slot in zip(archive["starts"], timing, strict=True):
        series, delivery = ensemble(members, slot)
        edge, pairs = predictions(drivers, start, age, slot, series)
        rows.append(dict(issue=start["issue"], origin=start["origin"], published=start["published"],
                         cycle=slot["cycle"], first_edge=edge, delivery=delivery, scores=summarize(pairs)))
        samples.append(pairs)
    combined = sum(samples, [])
    assert len(combined) == 951
    scores = summarize(combined, True)
    for d, previous in enumerate(original["daily"], 1):
        current = scores[str(d)]
        assert current["n"] == previous["n"]
        for c in CONTROLS:
            assert isclose(previous[c]["rmse"], current[c]["rmse"], abs_tol=1.e-10, rel_tol=0)
    sections = {}
    for name, sl in (("earlier", slice(0, 6)), ("later", slice(6, None))):
        sections[name] = dict(supported=sum(r["delivery"]["eligible"] for r in rows[sl]),
                              scores=summarize(sum(samples[sl], []), True))
    return dict(starts=rows, splits=sections, scores=scores, decision=judge(rows, sections, scores))


def round_display(x):
    if isinstance(x, list):
        return [round_display(r) for r in x]
    if isinstance(x, dict):
        return {k: round_display(v) for k, v in x.items()}
    return round(x, 7) if isinstance(x, float) else x


def study(members):
    info = read(HERE / "sources.json")
    assert info["timing"] == plan()
    assert set(members) <= {source(*task)[0] for task in requests_for(info)}
    archive, drivers = read(RIVER/"newberg.json"), read(RIVER/"drivers.json")
    previous = travel.study(drivers, archive)
    assert previous == read(RIVER/"results.json")
    runs = {str(o["minimum_age"]): replay(archive, drivers, info["timing"], members, o)
            for o in previous["runs"]}
    assert set(runs) == {"1", "6"}
    return round_display(dict(runs=runs, passed=all(r["decision"]["passed"] for r in runs.values())))


if __name__ == "__main__":
    data = study(read(HERE/"members.json"))
    save(HERE/"extension.json", data)
    for k, run in data["runs"].items():
        print(k, run["decision"])
        for name, split in run["splits"].items():
            print(name, split["supported"], [round(split["scores"]["11-14"][c]["rmse"], 2)
                                            for c in METHODS])
        for d in ("9", "10", "11", "12", "13", "14", "11-14"):
            g = run["scores"][d]
            print(d, g["n"], g["after_edge"], [round(g[c]["rmse"], 2) for c in METHODS])
