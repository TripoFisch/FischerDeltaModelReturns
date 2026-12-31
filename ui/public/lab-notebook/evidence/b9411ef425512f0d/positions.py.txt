"""Freeze only numerical positions from an existing paired issue and check subsequent complete days."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import time

from fdmr_runner import contest, ledger, overlays

HOUR = 3600
DAY = HOUR * 24
OFFSET = 8 * HOUR
KINDS = ("live", "live:ours")
KEYS = {"x2": ("delta", "ec", 2640.0), "x2_bed": ("bay", "salinity", 2.0)}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()


def prove(db, issue):
    receipts = {}
    for kind, packed, pub, recorded in db.execute(
            "SELECT kind,made,published,recorded FROM cycles JOIN publication_receipts USING(cycle,kind) "
            "WHERE cycle=? AND kind IN ('live','live:ours')", (issue,)):
        metadata = ledger._made(packed)
        require(issue <= pub and 0 < recorded <= pub, "invalid clock")
        require(metadata["version"] == ("ours" if kind == "live:ours" else "dsm2"), "incorrect variant")
        delta, = [r for r in metadata["reaches"] if r["id"] == "delta"]
        token = metadata["publication_token"]
        require(token and delta["now"] and delta["flow_source"], "unknown lineage")
        receipts[kind] = (pub, token, delta["now"], delta["flow_source"].split()[-1],
                          metadata["model_version"])
    require(set(receipts) == set(KINDS) and receipts["live"] == receipts["live:ours"], "unpaired issue")
    stamp = receipts["live"][0]
    require(issue == 1798679700 or (1798698000 <= stamp < 1798702800 and
            stamp == db.execute("SELECT MIN(published) FROM publication_receipts "
                                "WHERE published>=? AND kind='live'", (1798698000,)).fetchone()[0]), "other issue")
    return receipts["live"]


def numbers(row, pub, stop):
    key = row["id"]
    require((row["reach"], row["field"], row["threshold"]) == KEYS[key], "different definition")
    require(key != "x2_bed" or row["layer"] == "bed", "unknown depth")
    require(row["step_s"] == HOUR and len(row["km"]) == len(row["outside"]), "wrong clock")
    series = []
    for i, (v, reason) in enumerate(zip(row["km"], row["outside"])):
        t = row["t0"] + HOUR*i
        if pub < t <= stop:
            require(reason in {"", "landward", "seaward", "missing"}, "unknown category")
            require((bool(reason) and v is None) or (not reason and v is not None and math.isfinite(v)),
                    "invalid position")
            series.append([t, v, reason])
    require(series, "no post-publication forecast")
    return series


def freeze(db, root):
    read = lambda p: json.loads(p.read_bytes())
    issue = ledger.stamp(read(root / "index.json")["now"])
    pub, token, now, run, version = prove(db, issue)
    output = dict(issue=issue, published=pub, proof=digest(token), reference=[now, run], version=version, rows={})
    for kind in KINDS:
        folder = root if kind == "live" else root / "versions/ours"
        index = read(folder / "index.json")
        require(index["publication_token"] == token and ledger.stamp(index["now"]) == issue and
                index["model_version"] == version and index["overlays"] == "overlays.json" and
                index["version"] == ("ours" if kind == "live:ours" else "dsm2"), "file identity")
        doc = read(folder / "overlays.json")
        require(doc["generated"] <= pub, "post-publication artifact")
        output["rows"][kind] = {}
        for key in KEYS:
            row, = [r for r in doc["isohalines"] if r["id"] == key]
            output["rows"][kind][key] = numbers(row, pub, issue + 14*DAY)
            if key == "x2":
                chk = row["check"]
                require(chk["source"] == "cdec" and chk["parameter"] == "specific_conductance", "proxy")
                require(output.setdefault("sites", chk["sites"]) == chk["sites"], "axis mismatch")
    return output


def common(a, b, start):
    left = {t: v for t, v, _ in a if start <= t < start+DAY and v is not None}
    right = {t: v for t, v, _ in b if start <= t < start+DAY and v is not None}
    hours = sorted(left.keys() & right.keys())
    result = {"shared": len(hours)}
    if len(hours) >= 18:
        result.update(dsm2=sum(left[h] for h in hours)/len(hours), sturgeon=sum(right[h] for h in hours)/len(hours))
    return result


def score(db, obs, frozen, sha, now):
    require(digest(frozen) == sha, "different lock")
    issue = frozen["issue"]
    pub, token, stamp, run, version = prove(db, issue)
    require((frozen["published"], frozen["proof"], frozen["reference"], frozen["version"]) ==
            (pub, digest(token), [stamp, run], version), "wrong proof")
    require(pub <= now <= time.time(), "unobserved cutoff")
    end = min(now, issue + 14*DAY)
    first = ((pub-OFFSET)//DAY+1)*DAY + OFFSET
    rows = []
    for d in range(first, end-DAY+1, DAY):
        obs_day, = overlays.measured_crossings(obs, "cdec", frozen["sites"], "specific_conductance",
                                               2640., d-DAY, d+DAY)
        day = datetime.fromtimestamp(d-OFFSET, timezone.utc).date().isoformat()
        require(obs_day["day"] == day, "date mismatch")
        stats = common(*(frozen["rows"][k]["x2"] for k in KINDS), d)
        stats.update(date=day, position=obs_day["km"], outside=obs_day.get("outside"))
        if obs_day["km"] is not None and stats["shared"] >= 18:
            for name in ("sturgeon", "dsm2"):
                stats[name + "AbsoluteErrorKm"] = abs(stats[name]-obs_day["km"])
        rows.append(stats)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("lock", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--existing-issue", type=Path)
    action.add_argument("--verify", type=str)
    parser.add_argument("--cutoff", type=int)
    args = parser.parse_args()
    with closing(contest._read_only(args.store/"ledger/sf-bay-delta.sqlite")) as db:
        if args.existing_issue:
            private = freeze(db, args.existing_issue)
            os.umask(0o077)
            with args.lock.open("xb") as out:
                out.write(encode(private))
            counts = {k: {key: {"hours": len(v), "available": sum(x is not None for _, x, _ in v)}
                          for key, v in variant.items()} for k, variant in private["rows"].items()}
            print(json.dumps(dict(issue=private["issue"], published=private["published"],
                                  sha256=digest(private), counts=counts), indent=2))
        else:
            with closing(contest._read_only(args.store/"fdmr.sqlite")) as obs:
                print(json.dumps(score(db, contest._Observations(obs), json.loads(args.lock.read_bytes()),
                                       args.verify, args.cutoff), indent=2))
