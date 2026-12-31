"""Inventory matching opportunities without selecting a model from a partial day."""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique(folder, pattern):
    paths = sorted(folder.glob(pattern))
    if len(paths) != 1:
        raise ValueError(f"{pattern} has {len(paths)} versions, expected one")
    return paths[0]


def support(root, slot):
    if slot not in {"0715", "1215"}:
        raise ValueError("unknown collection")
    early = slot == "0715"
    hashes = {}
    rows = []

    def load(key, f):
        hashes[key] = digest(f)
        return json.loads(f.read_bytes())

    def add(study, key, n, *, elapsed=None, exact=None, provisional=None, hours=None):
        if not isinstance(n, int) or n < 0 or (elapsed is not None and n > elapsed):
            raise ValueError("invalid count")
        if any(z is not None and (z < 0 or z > n) for z in (exact, provisional)):
            raise ValueError("invalid matching subset")
        rows.append(
            {
                "slot": slot,
                "study": study,
                "key": key,
                "pairs": n,
                "elapsed": elapsed,
                "exact": exact,
                "provisional": provisional,
                "hours": hours,
            }
        )

    m = root / ("monitor-" + slot)
    capture = load("monitor", m / "receipt.json")["request"]
    asof = capture["asof"]
    assert capture["label"] == slot and asof == (1798701300 if early else 1798719300)
    hashes["database"] = digest(m / "fdmr.sqlite")
    assert hashes["database"] == capture["sha256"]
    water = load("water", root / "china219" / ("check-" + slot + ".json"))
    assert water["pending"] and water["asOf"] == asof
    for k in ("primary", "supplement"):
        for key, cell in water[k].items():
            x = cell["firstTwo"]
            add(
                "water_" + k,
                key,
                x["observed"],
                elapsed=x["elapsed"],
                exact=x["observed"],
            )
    reports = root / "validation227"
    pair = load(
        "pairs", reports / ("second-check.json" if early else "second-monitor.json")
    )
    for name, band in (("renewal", "firstTwo"), ("revision", "common")):
        v = pair[name]
        assert v["pending"] and v["asOf"] == asof
        for quantity, sites in v["points"].items():
            for row in sites:
                x = row[band]
                key = f"{quantity}/{row['source']}/{row['site']}/{row['point']}"
                add(
                    name,
                    key,
                    x["paired"],
                    elapsed=x["elapsed"],
                    exact=x["exact"],
                    provisional=x["provisional"],
                    hours=x["hours"],
                )
    meters = load(
        "currents", reports / ("current-dry.json" if early else "initial-current.json")
    )
    assert meters["pending"] and len(meters["sites"]) == 4
    for key, v in meters["sites"].items():
        add("currents", key, v["n"])
    stamp = "20261231T0730*Z" if early else "20261231T12*Z"
    wind = load("wind", unique(root, "wind-score-" + stamp) / "result.json")
    pumps = load("pumps", unique(root, "pump-score-" + stamp) / "score.json")
    banks = load("banks", unique(root, "banks-score-" + stamp + ".json"))
    delta = load(
        "delta", unique(root, "delta-independent-score-" + stamp) / "scores.json"
    )
    times = {
        "monitor": asof,
        "currents": meters["asof"],
        "wind": wind["last_capture"],
        "pumps": pumps["latest_capture"],
        "delta": delta["latest"],
        "banks": banks["latest"],
    }
    assert all(asof <= t < asof + 3600 for t in times.values())
    assert banks["parent_score"] == hashes["pumps"] and not any(
        x["horizon_elapsed"] for x in (pumps, banks, delta)
    )
    for site, v in wind["stations"].items():
        for q in ("WSPD", "WSPD10"):
            for part in ("native", "changed"):
                x = v[q]["hourly"][part]
                add(
                    "wind_" + part,
                    site + "/" + q,
                    x["samples"],
                    elapsed=x["elapsed_hours"],
                    hours=x["reporting_hours"],
                )
    for site, segments in pumps["stations"].items():
        for seg in segments:
            for q, values in seg["quantities"].items():
                x = values["comparisons"]["channels_vs_reference"]
                assert 0 <= x["matched"] <= x["observed"]
                add("pump_" + q, site + "/" + str(seg["segment"]), x["matched"])
    for seg, arms in banks["results"].items():
        add("gate", seg, arms["channels"]["matched"])
    for site, v in delta["sites"].items():
        x = v["native"]
        add("delta_native", site, x["readings"], hours=x["hours"])
        if "complete" in v:
            y = v["complete"]
            add("delta_transfer", site, y["readings"], hours=y["hours"])
    return rows, {"slot": slot, "times": times, "hashes": hashes}


def aggregate(rows):
    groups = defaultdict(dict)
    for r in rows:
        g = groups[r["study"], r["key"]]
        if r["slot"] in g:
            raise ValueError("duplicate station and clock")
        g[r["slot"]] = r["pairs"]
    out = defaultdict(list)
    for (study, key), times in sorted(groups.items()):
        if set(times) != {"0715", "1215"}:
            raise ValueError("lost station")
        out[study].append((times["0715"], times["1215"]))
    return [
        {
            "study": s,
            "series": len(v),
            "earlier": sum(a > 0 for a, b in v),
            "later": sum(b > 0 for a, b in v),
            "increased": sum(b > a for a, b in v),
            "decreased": sum(b < a for a, b in v),
            "earlier_min": min(a for a, b in v),
            "earlier_max": max(a for a, b in v),
            "later_min": min(b for a, b in v),
            "later_max": max(b for a, b in v),
        }
        for s, v in sorted(out.items())
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    first, c1 = support(a.root, "0715")
    second, c2 = support(a.root, "1215")
    rows = first + second
    summary = aggregate(rows)
    radar = a.root / "northbay-radar-0620.json"
    raw = json.loads(radar.read_bytes())
    receipt = {
        "collections": [c1, c2],
        "radar": {
            "pairs": raw["paired"],
            "digest": digest(radar),
            "through": raw["source"]["window"][-1],
        },
        "decision": "pending",
    }
    a.out.mkdir(mode=0o700)
    for name, data in (("counts.csv", rows), ("support.csv", summary)):
        with (a.out / name).open("x", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    with (a.out / "audit.json").open("x") as f:
        json.dump(receipt, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    print(len(rows), "rows across", len(summary), "separate comparisons")


if __name__ == "__main__":
    main()
