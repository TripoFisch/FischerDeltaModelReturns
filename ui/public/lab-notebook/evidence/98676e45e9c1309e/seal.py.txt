"""Prepare the forecasts using the issued ledger, without opening the observations store."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from spread import channels, harmonic, storage, transfer
from strict import infer

FROZEN = "fb8268e857c1c1b5a2a8d10ca6042b35ed9e69ae899fb348a1b170dc0afffa02"
VINTAGE = "65a71fe81a4c52c461549ce91969cb8fee65e0af97d7883300679405ce12a9b4"
GEOMETRY = "c65808ddd88b848187f08294397b2fad94711f778a9eaede0eb8460f140e3eb4"
FOCUS = {"HOL": 117, "OBI": 106, "DSJ": 274}
PARAM = "specific_conductance"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(row):
    return row["issue"], row["pid"], row["selection"]


def dump(path, obj):
    with path.open("x") as f:
        f.write(
            json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))
            + "\n"
        )


def read_rows(ledger, source, vintage):
    assert digest(source) == FROZEN and digest(vintage) == VINTAGE
    rows = [json.loads(line) for line in source.open()]
    controls = {
        key(r): r
        for line in vintage.open()
        if (r := json.loads(line))["param"] == PARAM
    }
    assert len(controls) == 531
    links = {}
    group = defaultdict(dict)
    with closing(contest._read_only(ledger)) as db:
        for row in rows:
            if row["param"] != PARAM:
                continue
            site = row["site"]
            rebuilt = infer(db, controls.pop(key(row)), Counter())
            assert rebuilt is not None and rebuilt == row
            assert (
                row["reach"] == "delta"
                and row["issue"] <= row["pub"] < row["targets"][0]
            )
            assert all(x == row["forecast"]["hold"][0] for x in row["forecast"]["hold"])
            place = db.execute(
                "SELECT element FROM points WHERE id=? AND site=? AND parameter=?",
                (row["pid"], site, PARAM),
            ).fetchone()
            assert place is not None
            links[key(row)] = place[0]
            slot = (
                row["issue"],
                row["pub"],
                row["selection"],
                row["release"],
                tuple(row["targets"]),
            )
            assert site not in group[slot]
            group[slot][site] = row
    assert not controls
    return rows, links, group


def predict(group, links, geometry):
    cache = {}
    counters = Counter()
    log = []
    graphs = {}
    active = []
    for mixed in (False, True):
        graph, openings = channels(geometry, mixed)
        graphs[mixed] = graph
        active.append({"pools": openings, "channels": len(graph) // 2})
    for slot, subset in group.items():
        issue, pub, selection, release, targets = slot
        offers = {
            site: geometry["elements"][links[key(row)]]["id"]
            for site, row in subset.items()
        }
        for s, cid in FOCUS.items():
            if s in offers:
                assert offers[s] == cid
        sig = tuple(sorted(offers.items()))
        if sig not in cache:
            cache[sig] = [harmonic(graph, offers) for graph in graphs.values()]
        main, mixed = cache[sig]
        h = (np.asarray(targets) - issue) / 3600
        base = {s: np.array(r["forecast"]["tide"]) for s, r in subset.items()}
        trends = {
            s: np.array(r["forecast"]["strictTrend"]) - base[s]
            for s, r in subset.items()
        }
        levels = {s: r["forecast"]["hold"][0] for s, r in subset.items()}
        assert all(v > 0 for v in levels.values())
        ratios = {s: trends[s] / v for s, v in levels.items()}
        for site, row in subset.items():
            weights = main[site]
            absolute = transfer(weights, trends)
            pool = transfer(mixed[site], trends)
            fractional = transfer(weights, ratios)
            candidates = {
                "open": absolute,
                "pool": pool,
                "ratio": None if fractional is None else fractional * levels[site],
                "store": None if absolute is None else storage(h, absolute),
            }
            audit = {
                "issue": issue,
                "published": pub,
                "release": release,
                "selection": selection,
                "site": site,
                "channel": offers[site],
                "open": weights,
                "pool": mixed[site],
                "used": [],
            }
            for model, change in candidates.items():
                forecast = row["forecast"]
                fallback = forecast["strictTrend"]
                if change is None:
                    counters[model + "_unsupported"] += 1
                    forecast[model] = fallback
                else:
                    x = base[site] + change
                    if not np.all(np.isfinite(x)) or np.min(x) < 0:
                        counters[model + "_refused"] += 1
                        forecast[model] = fallback
                    else:
                        audit["used"].append(model)
                        forecast[model] = x.tolist()
                        counters[model + "_eligible"] += 1
            log.append(audit)
    return log, active, dict(counters)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("ledger", "source", "vintage", "geometry", "dest"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    assert digest(args.geometry) == GEOMETRY
    geometry = json.loads(args.geometry.read_bytes())
    rows, links, group = read_rows(args.ledger, args.source, args.vintage)
    log, active, counts = predict(group, links, geometry)
    assert len(log) == 531
    args.dest.mkdir()
    forecasts = args.dest / "forecast.jsonl"
    with forecasts.open("x") as f:
        for row in rows:
            if row["param"] == PARAM:
                f.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")
    audit = args.dest / "weights.json"
    dump(audit, log)
    seal = {
        "forecasts": digest(forecasts),
        "weights": digest(audit),
        "geometry": GEOMETRY,
        "strict": FROZEN,
        "vintage": VINTAGE,
        "support": counts,
        "graphs": active,
        "launchGroups": len(group),
    }
    dump(args.dest / "receipt.json", seal)
    print(json.dumps(seal, indent=2))


if __name__ == "__main__":
    main()
