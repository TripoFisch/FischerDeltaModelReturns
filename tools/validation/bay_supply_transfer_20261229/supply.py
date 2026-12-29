"""Pairing and clock guard for a two-donor salinity transfer, Python 3.11+."""
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
import json
from math import sqrt
import os
from pathlib import Path
from statistics import mean, median
import sys


HERE = Path(__file__).resolve().parent
VAL = Path(os.getenv("BAY_STUDIES", HERE.parent))
GRAPH = VAL / "bay_reaches_20261229"
SCORES = VAL / "bay_montezuma_20261229"
DATES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19", "december")
STAMP = {k: datetime.fromisoformat("2026-" + d + "+00:00").timestamp()
         for k, d in zip(DATES, ("08-19T08:00", "09-03T08:00", "10-03T08:00",
                          "10-18T08:00", "11-02T08:00", "11-19T12:00", "12-05T00:00"), strict=True)}
BANDS = ("whole", "d1-2", "d3-5", "d6-10", "d11-14", "week2", "d14")
HELD = set("OBI MDM PPT PCT CSE EMM ANH JER".split())
LOCAL = set("OBI MDM OH4 VIC WCI".split())
RAW = SCORES / "discovery-transfer-regional.json"
QUAL = SCORES / "discovery-transfer-competitor.json"
TRACE = SCORES / "oct03-oopen-trace.json"
BASE = {RAW: "4e868f49b9aba720bb68f9501915577716fc587fa8e2c9fb1c18d713102a69d5",
        QUAL: "60f58418d922d88255946380260a912abd781cf3dac180fbde23f211ee57b6f0",
        TRACE: "14cbf1491332f3158a578fe1e10114f022df809704315f9c1b0581be2f3b339f"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(name, result):
    (HERE / (name + ".json")).write_text(
        json.dumps(result, allow_nan=False, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf8", newline="\n")


def fetch(path):
    return json.loads(path.read_bytes())


def geometry():
    stations = list(csv.DictReader((GRAPH / "aligned-locations.csv").read_text().splitlines()))
    sites = [r["site"] for r in stations]
    assert len(sites) == len(set(sites)) == 43 and set(sites[2:10]) == HELD
    source = fetch(TRACE)["opening"]["distances"]
    # Match the independently archived labels to the graph by channel and chainage.
    points = {}
    for r in stations:
        names = [s for s, v in source.items() if int(v["channel"]) == int(r["channel"])
                 and abs(v["m"] / v["length"] - float(r["fraction"])) < 1e-6]
        assert len(names) == 1, (r, names)
        points[names[0]] = r["site"]
    assert len(points) == 43
    return sites, points, {r["site"]: int(r["channel"]) for r in stations}


def pairs(sites):
    ready = fetch(GRAPH / "meter-ec-receipts.json")["aug19"]
    assert ready["through"] == STAMP["aug19"]
    pairs = {s: [] for s in sites}
    with (GRAPH / "aligned-edges.csv").open() as f:
        for r in csv.DictReader(f):
            if r["case"] != "aug19" or r["metric"] != "path" or int(r["rank"]) > 2:
                continue
            target, donor = r["target"], r["donor"]
            assert target != donor and donor not in HELD and donor in sites
            assert (target in HELD) == (r["excluded"] == "True")
            assert ready["sites"][donor]["status"] == "meter"
            assert int(r["rank"]) == len(pairs[target]) + 1
            pairs[target].append(dict(site=donor, path_m=float(r["path_m"])))
    for row in pairs.values():
        assert len({d["site"] for d in row}) == 2
        assert 0 < row[0]["path_m"] <= row[1]["path_m"]
    return pairs


def correction(method, observations):
    # The four records contain no errors at the receiving gauge.
    biases = [r["whole"]["bias"] for r in observations]
    sign = 1 if biases[0] > 0 else -1
    if not all(sign * b > 0 for b in biases):
        return 0., "mixed signs"
    if method == "neighbors":
        return sign * min(map(abs, biases)), "agreement"
    from alternatives import more
    return more(method, observations, sign)


def estimate(method, history, donors):
    if len(history) < 2:
        return dict(shift=0., why="short history")
    means = []
    for date, by_band in history.items():
        for station in donors:
            d = {}
            for band in BANDS[:5]:
                item = by_band[band][station]
                assert not item["withheld"]
                if item["eligible"] and item["n"] >= 24:
                    d[band] = item["prior"]
            if "whole" not in d:
                return dict(shift=0., why="no pair")
            means.append(d)
    value, reason = correction(method, means)
    return dict(shift=value, why=reason, signed=[x["whole"]["bias"] for x in means])


def freeze(method):
    assert all(digest(path) == v for path, v in BASE.items())
    sites, codes, channel = geometry()
    graph = pairs(sites)
    if method == 'through':
        from alternatives import through
        routes = through(graph, GRAPH)
        save('through-paths', routes)
    data = fetch(RAW)
    assert set(data) == set(DATES[:-1])
    result = {}
    for i, case in enumerate(DATES):
        past = DATES[max(0, i-2):i]
        assert all(STAMP[h] + 360 * 3600 <= STAMP[case] for h in past)
        # Build inputs only from completed periods, stripped to authorized donors.
        estim = {}
        for target in sites:
            donors = [x["site"] for x in graph[target]]
            history = {p: {b: {codes[s]: r for s, r in data[p][b].items() if codes[s] in donors}
                           for b in BANDS[:5]} for p in past}
            assert not ({target} | HELD).intersection(donors)
            estim[target] = estimate(method, history, donors)
            if method == 'through' and not routes[target]['supported']:
                estim[target] = dict(shift=0., why=routes[target]['routing'])
        result[case] = dict(past=list(past), stamps={h: STAMP[h] + 336*3600 for h in past},
                            cutoff=STAMP[case], adjustments=estim)
    hashes = {str(path.relative_to(VAL)): digest(path) for path in
              [*BASE, GRAPH / "aligned-edges.csv", GRAPH / "aligned-locations.csv",
               GRAPH / "meter-ec-receipts.json"]}
    save(method + "-frozen", dict(hashes=hashes, channels=channel, station=codes, pairs=graph,
                                   method=method, windows=result))


def error(x, shift):
    # Identity for constant corrections on the unchanged support.
    var = x["rmse"]**2 - x["bias"]**2
    assert var >= -1e-5
    return sqrt(max(0., var)+(x["bias"]-shift)**2) if shift else x["rmse"]


def describe(rows):
    changed = [v for v in rows if v["shift"]]
    loss = [v for v in rows if v["after"] > 1.05 * v["prior"]]
    paired = [v for v in rows if v["ref"] is not None]
    values = {k: [v[k] for v in rows] for k in ("prior", "after")}
    metrics = {k: dict(mean=mean(v), median=median(v),
                       beats=sum(r[k] < r["ref"] for r in paired)) for k, v in values.items()} if rows else {}
    return dict(periods=len(rows), applied=len(changed), veto=len(loss),
                gains=sum(v["after"] < v["prior"] for v in changed),
                paired=len(paired), reference=mean(r["ref"] for r in paired) if paired else None, **metrics)


def row(case, band, site, x, shifts, name):
    shift = shifts[case]["adjustments"][site]["shift"]
    return dict(case=case, band=band, site=site, n=x["n"], shift=shift, prior=x["prior"]["rmse"],
                after=error(x["prior"], shift), ref=x[name]["rmse"] if x[name] else None)


def assess(method):
    path = HERE / (method + "-frozen.json")
    frozen = fetch(path)
    assert frozen["method"] == method
    assert all(digest(VAL / p) == v for p, v in frozen["hashes"].items())
    codes, windows = frozen["station"], frozen["windows"]
    all_stations = set(codes.values())
    sets = dict(all=all_stations, outside=all_stations-LOCAL, held=HELD,
                primary=HELD-LOCAL, local=LOCAL, local_held=LOCAL & HELD)
    data = fetch(RAW)
    rows = []
    omitted = []
    for case in DATES[:-1]:
        for band in BANDS:
            for label, obs in data[case][band].items():
                s = codes[label]
                assert (s in HELD) == obs["withheld"]
                if not obs["eligible"]:
                    omitted.append([case, band, s, obs["n"]])
                    continue
                rows.append(row(case, band, s, obs, windows, "hold"))
    tables = {k: {b: describe([r for r in rows if r["site"] in names and r["band"] == b])
                  for b in BANDS} for k, names in sets.items()}
    wh = tables["all"]["whole"]
    assert (wh["periods"], wh["paired"], wh["prior"]["beats"]) == (233, 231, 96)
    assert abs(wh["prior"]["mean"]-433.9251806554) < 1e-6
    other = fetch(QUAL)
    qrows = [row(c, b, codes[s], v, windows, "qual") for c, bands in other["pairs"].items()
             for b, obs in bands.items() for s, v in obs.items() if v["aligned"]]
    qt = {b: describe([r for r in qrows if r["band"] == b]) for b in other["stats"]}
    assert qt["whole"]["periods"] == 21
    for b, q in qt.items():
        assert q["prior"]["beats"] == other["stats"][b]["prior"]["wins"]
        assert abs(q["prior"]["mean"] - other["stats"][b]["prior"]["mean_rmse"]["prior"]) < 1e-6
    losses = sorted([r | {"panel": group, "ratio": r["after"]/r["prior"]}
                     for group, panel in (("EC", rows), ("QUAL", qrows)) for r in panel
                     if r["after"] > 1.05*r["prior"]], key=lambda v: -v["ratio"])
    checks = dict(adverse=len(losses)==0, changed=tables["primary"]["whole"]["applied"]>0,
                  hold=all(tables[k]["whole"]["after"]["beats"]>=tables[k]["whole"]["prior"]["beats"]
                           for k in ("primary","all")),
                  regional=all(tables[k]["whole"]["after"][v]<tables[k]["whole"]["prior"][v]
                               for k in ("primary","all") for v in ("mean","median")),
                  aligned=all(q["after"]["beats"] >= q["prior"]["beats"] and
                              q["after"]["mean"] <= q["prior"]["mean"] for q in qt.values()))
    why = Counter(x["why"] for d in DATES[:-1] for x in windows[d]["adjustments"].values())
    save(method+"-pairs", dict(frozen=digest(path), regional=rows, missing=omitted, qual=qrows))
    save(method+"-summary", dict(model=method, reasons=why, panels=tables, competitor=qt,
                                 losses=losses, checks=checks, passed=all(checks.values())))
    print(method, "regional", wh, "primary", tables["primary"]["whole"], "qual", qt["whole"],
          "vetoes",len(losses),losses[:1],checks)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze(sys.argv[2] if len(sys.argv)>2 else "neighbors")
    else:
        assess(sys.argv[1])
