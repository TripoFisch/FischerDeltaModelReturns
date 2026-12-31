"""Extend only a falling hydrograph after its archived provider horizon."""
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np

from fdmr_runner import contest
from grade import measured, station_table
from pairs import digest
from river_guidance_20261231.verify import save

LOCK = "73844be747e6bd7e2d601562d6397df0552133800b57daacc03683a46205862f"
METHODS = ("linear", "power", "base")


def drain(last, base, rate, days, power):
    """Integrate dQ/dt = -a Q^b with the same initial fractional decline."""
    ratio = 1./(1.+.5*rate*days)**2 if power else np.exp(-rate*days)
    return base + (last-base)*ratio


def extend(q, held, size):
    assert len(q) >= 54 and min(q) >= 0 and held >= 0
    last = q[-1]
    y = {k: np.full(size, last, float) for k in METHODS}
    a, b, c = (np.mean(q[len(q)-j-6:len(q)-j]) for j in (48, 24, 0))
    if not (a > b > c > 0 and 0 < last < b):
        return y
    day = np.arange(1, size+1)/24.
    rate = .5*np.log(a/c)
    y["linear"] = drain(last, 0., rate, day, False)
    y["power"] = drain(last, 0., rate, day, True)
    y["base"] = drain(last, min(held, last), min(np.log(a/b), np.log(b/c)), day, True)
    return y


def forecast(source, output):
    assert digest(source) == LOCK
    output.mkdir()
    path = output/"recession.jsonl"
    counts = Counter()
    with source.open() as f, path.open("x") as out:
        for line in f:
            row = json.loads(line)
            if "missing" in row:
                continue
            v = row.pop("values")
            n = len(v["cnrfc"])
            x = np.array(v["daily"])
            assert len(x) == 336 and np.all(x[n:] == x[n-1])
            tracks = {k:v[k] for k in ("daily", "hold", "change", "join")}
            for key, curve in extend(x[:n], v["hold"][0], 336-n).items():
                full = np.r_[x[:n], curve]
                assert full[:n].tobytes() == x[:n].tobytes()
                assert np.isfinite(full).all() and min(full) >= 0 and np.all(np.diff(full[n-1:]) <= 1.e-12)
                counts[row["cohort"]+"_"+key] += int(np.any(curve != x[n:]))
                tracks[key] = full.tolist()
            out.write(json.dumps(dict(row, end=n, tracks=tracks), allow_nan=False)+"\n")
    receipt = dict(archive=LOCK, forecasts=digest(path), extensions=counts)
    (output/"receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(receipt)


def rollup(stations):
    """There is no provider forecast after the reference stops."""
    for cohort, block, name in sorted({(r["cohort"],r["block"],r["model"]) for r in stations}):
        subset = [r for r in stations if (r["cohort"],r["block"],r["model"]) == (cohort,block,name)]
        n = sum(r["pairs"] for r in subset)
        yield dict(cohort=cohort, block=block, model=name, stations=len(subset), pairs=n,
                   rmse=float(np.median([r["rmse"] for r in subset])),
                   mae=sum(r["pairs"]*r["mae"] for r in subset)/n)


def verify(output, dbfile, control):
    from collections import defaultdict
    import csv
    path = output/"recession.jsonl"
    assert digest(path) == json.loads((output/"receipt.json").read_bytes())["forecasts"]
    groups = defaultdict(list)
    exposures = Counter()
    launches = []
    with closing(contest._read_only(dbfile.resolve())) as db:
        for line in path.read_text().splitlines():
            r = json.loads(line)
            reading = measured(db, r)
            use = np.isfinite(reading)
            if use.reshape(14, 24).sum(axis=1).min() < 18:
                continue
            cohort, site = r["cohort"], r["site"]
            start = datetime.fromtimestamp(r["start"], timezone.utc)
            season = ("DJF", "MAM", "JJA", "SON")[(start.month % 12)//3]
            for name, values in r["tracks"].items():
                y = np.array(values)
                errors = y - reading
                late = np.arange(336) >= r["end"]
                exposed = bool(np.any((y != r["tracks"]["daily"])[use]))
                exposures[cohort, site, name] += int(exposed)
                for block, valid in (("full14", use), ("beyond", use & late)):
                    groups[cohort, block, site, name].append(errors[valid])
                if cohort == "monthly":
                    groups[cohort, season, site, name].append(errors[use & late])
                tail = errors[use & late]
                launches.append(dict(cohort=cohort, start=start.date().isoformat(), site=site,
                                     method=name, changed=exposed, n=len(tail),
                                     error=float(np.sqrt(np.mean(tail**2))), bias=float(tail.mean()),
                                     largest=float(max(abs(tail)))))
    stations = list(station_table(groups))
    report = list(rollup(stations))
    index = {(s["cohort"], s["block"], s["site"], s["model"]):s for s in stations}
    with control.open() as f:
        controls = [s for s in csv.DictReader(f) if s["block"] in ("full14","beyond")
                    and s["model"] in ("daily","hold","change","join")]
    for s in controls:
        r = index[s["cohort"], s["block"], s["site"], s["model"]]
        assert r["pairs"] == int(s["pairs"]) and abs(r["rmse"]-float(s["rmse"])) < 1.e-10
    assert len(controls) == 208
    lookup = {(s["block"], s["model"]): s for s in report if s["cohort"] == "monthly"}
    decisions = {}
    for name in METHODS:
        failed = []
        for block in ("beyond", "full14"):
            for key in ("rmse","mae"):
                if lookup[block, name][key] >= lookup[block, "daily"][key]:
                    failed.append([block, key])
        if lookup["full14",name]["rmse"] >= lookup["full14","hold"]["rmse"]:
            failed.append(["full14","held gauge"])
        active = [s for c, s, key in exposures if c == "monthly" and key == name and exposures[c,s,key]]
        wins = []
        for site in active:
            def error(k):
                return index["monthly", "full14", site, k]["rmse"]
            if error(name) < error("daily"):
                wins.append(site)
            if error(name) > 1.10*error("daily"):
                failed.append([site,"protection"])
        if len(wins)*2 <= len(active):
            failed.append(["stations", "broad gain"])
        decisions[name] = dict(gates=failed, exposed=sorted(active), improved=sorted(wins))
    save(output/"stations.csv", stations)
    save(output/"summary.csv", report)
    save(output/"cases.csv", launches)
    (output/"checks.json").write_text(json.dumps(decisions, indent=2)+"\n")
    print({k: (len(v["exposed"]),len(v["improved"]),v["gates"]) for k, v in decisions.items()})


if __name__ == "__main__":
    if sys.argv[1] == "seal":
        forecast(*map(Path, sys.argv[2:]))
    elif sys.argv[1] == "verify":
        verify(*map(Path, sys.argv[2:]))
    else:
        raise ValueError("expected seal or verify")
