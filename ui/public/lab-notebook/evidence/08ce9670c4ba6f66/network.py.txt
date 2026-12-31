"""Validate four fixed submissions for one issue and report matched station outcomes."""

import argparse
import hashlib
import json
import time
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import score_flood
import score_lasting
import score_outlook
import score_transfer
from fdmr_runner import contest
from seal_outlook import GROUPS, NOON, ORIGIN, PUB, STOP, blob, need, sha

ROOT = Path(__file__).resolve().parent
FILES = (
    "delta_tide_outlook/lock",
    "delta_drift_forward/supplement",
    "delta_flow_forward/flood",
    "delta_river_forward/transfer",
)
PEERS = ("issued", "DSM2", "hold", "lasting")
Q = "specific_conductance"


def merged(rows):
    original, prior, flood, river = ({r["site"]: r for r in table} for table in rows)
    need(
        Counter(r["param"] for r in prior.values()) == GROUPS
        and set(original) == set(prior),
        "changed coverage",
    )
    need(
        set(flood) == {"FPT", "SDC", "GSS", "SRH"} and set(river) == {"MSD", "FPT"},
        "different corridor",
    )
    need(
        flood["FPT"]["forecasts"]["envelope_steady"]
        == prior["FPT"]["forecasts"]["lasting"],
        "different Freeport baseline",
    )
    result = []
    for site, row in prior.items():
        meta = {k: v for k, v in row.items() if k != "forecasts"}
        f = row["forecasts"]
        for other in (original, flood, river):
            if site not in other:
                continue
            need(
                all(other[site][k] == v for k, v in meta.items()),
                "wrong location or time",
            )
            other_f = other[site]["forecasts"]
            need(
                all(f[k] == other_f[k] for k in f.keys() & other_f.keys()),
                "changed controls",
            )
        selected = f["lasting"]
        if site in flood:
            selected = flood[site]["forecasts"]["envelope_steady"]
        if site in river:
            selected = river[site]["forecasts"]["excess"]
        axis = row["targets"]
        curves = {name: f[name] for name in PEERS}
        curves["network"] = selected
        need(
            axis == sorted(set(axis)) and NOON < axis[0] <= axis[-1] <= STOP,
            "time range",
        )
        need(all(len(v) == len(axis) for v in curves.values()), "missing values")
        result.append({**meta, "forecasts": curves})
    return result


def identity(paths):
    docs = []
    hashes = []
    for file, p in zip(FILES, paths, strict=True):
        folder, name = file.split("/")
        rec = json.loads(
            (ROOT.parent / (folder + "_20261231") / (name + ".json")).read_bytes()
        )
        h = sha(p)
        need(h == rec["forecast"] and PUB < rec["locked"] < NOON, "wrong registration")
        doc = json.loads(p.read_bytes())
        need(
            all(
                doc[k] == v
                for k, v in {
                    "issue": ORIGIN,
                    "published": PUB,
                    "through": STOP,
                    "after": NOON,
                }.items()
            ),
            "wrong launch",
        )
        docs.append(doc["rows"])
        hashes.append(h)
    rows = merged(docs)
    return {
        "issue": ORIGIN,
        "published": PUB,
        "sources": hashes,
        "through": STOP,
        "after": NOON,
        "selection": hashlib.sha256(blob(rows)).hexdigest(),
        "code": {p: sha(ROOT / p) for p in ("network.py", "plan.md")},
        "targets": sum(len(r["targets"]) for r in rows),
        "changed": {
            r["site"]: sum(
                x != y
                for x, y in zip(
                    r["forecasts"]["lasting"], r["forecasts"]["network"], strict=True
                )
            )
            for r in rows
        },
    }


def freeze(paths, destination):
    need(PUB < time.time() < NOON, "late registration")
    info = identity(paths)
    info["locked"] = int(time.time())
    need(info["locked"] < NOON, "late registration")
    with destination.open("xb") as f:
        f.write(blob(info))
    destination.chmod(0o400)
    need(time.time() < NOON, "late write")
    print(info)


def verify(paths, cutoff):
    now = int(time.time())
    need(
        score_transfer.MATURE <= cutoff <= now and cutoff % 43200 == 0,
        "window not mature",
    )
    rec = json.loads((ROOT / "network.json").read_bytes())
    need(PUB < rec.pop("locked") < NOON and rec == identity(paths), "changed roster")
    a, b, c, d = paths
    rows = merged(
        [
            score_outlook.check(a, cutoff, now),
            score_lasting.verify(a, b, now, cutoff),
            score_flood.verify(a, b, c, cutoff, now)[0],
            score_transfer.verify(a, b, d, cutoff, now)[0],
        ]
    )
    need(
        hashlib.sha256(blob(rows)).hexdigest() == rec["selection"],
        "failed reproduction",
    )
    return rows


def results(coverage, pooled, gauges):
    check = {
        "all_days": sum(
            r["quantity"] == Q and set(range(2, 15)) <= set(r["days"]) for r in coverage
        )
        == GROUPS[Q]
    }
    margins = []
    total = []
    sweep = {}
    for key, sites in sorted(gauges.items()):
        q, w, m = key
        if m != "network":
            continue
        for peer in PEERS:
            other = q, w, peer
            need(sites.keys() == gauges[other].keys(), "unpaired gauges")
            delta = []
            for s, x in sorted(sites.items()):
                y = gauges[other][s]
                need(x["n"] == y["n"], "unpaired samples")
                gain = y["rmse"] - x["rmse"]
                delta.append(gain)
                margins.append(
                    {
                        "quantity": q,
                        "window": w,
                        "gauge": s,
                        "peer": peer,
                        "gain": gain,
                        "percent": 100 * gain / y["rmse"] if y["rmse"] else None,
                    }
                )
            wins = sum(d > 0 for d in delta)
            full = len(delta) == GROUPS[q]
            total.append(
                {
                    "quantity": q,
                    "window": w,
                    "peer": peer,
                    "wins": wins,
                    "ties": delta.count(0),
                    "losses": sum(d < 0 for d in delta),
                    "missing": GROUPS[q] - len(delta),
                    "medianGain": pooled[other]["rmse"] - pooled[key]["rmse"],
                    "absoluteGain": pooled[other]["mae"] - pooled[key]["mae"],
                }
            )
            if q == Q and w in {"later", "d14"}:
                if peer == "lasting":
                    good = all(
                        sites[s]["rmse"] <= 1.1 * gauges[other][s]["rmse"]
                        for s in sites
                    )
                else:
                    good = 2 * wins > GROUPS[q] and all(
                        pooled[key][metric] < pooled[other][metric]
                        for metric in ("rmse", "mae")
                    )
                check[w + "_" + peer] = full and good
                if peer == "DSM2":
                    sweep[w] = wins == GROUPS[q]
    for w in ("later", "d14"):
        sweep.setdefault(w, False)
        for p in PEERS:
            check.setdefault(w + "_" + p, False)
    check["qualified"] = all(check.values())
    return {"checks": check, "allBeatDSM2": sweep, "counts": total, "margins": margins}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", type=Path, nargs=4)
    p.add_argument("observations", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--through", required=True)
    a = p.parse_args()
    end = int(
        datetime.strptime(a.through, "%Y-%m-%dT%H:00:00Z")
        .replace(tzinfo=UTC)
        .timestamp()
    )
    rows = verify(a.files, end)
    before = sha(a.observations)
    with closing(contest._read_only(a.observations)) as db:
        e, c = score_outlook.evaluate(rows, contest._Observations(db), end)
    need(before == sha(a.observations), "changed observations")
    stations, network, pooled, gauges = score_outlook.calculate(e)
    data = {
        "through": end,
        "observationDigest": before,
        "stations": stations,
        "summary": network,
        "coverage": c,
        **results(c, pooled, gauges),
    }
    with a.output.open("x") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
