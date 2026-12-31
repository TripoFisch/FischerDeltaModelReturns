"""Seal the registered Yolo experiment using the original numerical release receipt only."""
from collections import defaultdict
from contextlib import closing
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import time
import zlib

HERE = Path(__file__).resolve().parent
V = HERE.parent
ROOT = V.parents[1]
for label in ("cache_issues","cache_forecast","cache_signal","cache_choice"):
    sys.path.insert(0, str(V/(label+"_20261231")))

from choose import estimate, exact, matched
from issued import DAY, point, sha, strict, unpack
from prospective import CACHE, forecast
from signal_test import alternatives

EARLIEST = 1798697700
FIRST = 1798698000
LAST = 1798702800
STOP = 1798704000
TEST_ISSUE = 1798661700
TEST_PUB = 1798667352
LEDGER = "store/ledger/sf-bay-delta.sqlite"
TRACKS = "663a3aaa7f67a57523b7ec0c8a0ee3da192b819eb027f7389041a7e3b12e7407"
SOURCES = {
    "cache_forward": ("plan.md", "seal.py", "score_cache.py"),
    "cache_issues": ("inventory.json", "issued.py"),
    "cache_forecast": ("prospective.py",),
    "cache_signal": ("signal_test.py", "freeze.json"),
    "cache_choice": ("choose.py",),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source():
    return {str(p.relative_to(ROOT)): sha(p) for k, files in SOURCES.items() for name in files
            for p in [V/(k+"_20261231")/name]}


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def read(path):
    return json.loads(path.read_bytes())


def digest(doc):
    return hashlib.sha256(encode(doc)).hexdigest()


def earlier(path):
    report = read(V/"cache_signal_20261231/freeze.json")
    require(sha(path) == TRACKS == report["estimateSHA256"], "Historical forecast receipt changed")
    tracks = defaultdict(list)
    with path.open() as f:
        for line in f:
            item = json.loads(line)
            require(item["issue"] <= TEST_ISSUE and item["pub"] <= TEST_PUB, "New issue among history")
            tracks[item["pair"]].append(item)
    require({k:len(v) for k,v in tracks.items()} == report["counts"], "Incomplete history")
    return tracks


def public_packet(folder):
    report = read(folder/"receipt.json")
    file = folder/LEDGER
    require(file.is_file() and not file.is_symlink() and not any(file.parent.glob(file.name+"-*")),
            "Not an immutable database")
    require(report["bytes"] == file.stat().st_size and digest({LEDGER:sha(file)}) == report["digest"],
            "Ledger receipt mismatch")
    require(FIRST <= report["request"]["published"] < LAST, "Publication missed the study window")
    return file, report


def decode(raw):
    try:
        return json.loads(zlib.decompress(bytes.fromhex(raw)))
    except (ValueError, zlib.error):
        return json.loads(raw)


def identify(db, req, rehearsal):
    issue, pub = req["issue"], req["published"]
    low, high = (TEST_PUB, TEST_PUB+1) if rehearsal else (FIRST, LAST)
    row = db.execute("SELECT cycle,published FROM publication_receipts WHERE kind IN ('live','live:ours') "
                     "AND published>=? AND published<? GROUP BY cycle,published HAVING count(DISTINCT kind)=2 "
                     "ORDER BY published,cycle LIMIT 1", (low,high)).fetchone()
    require((issue,pub) == row and issue <= pub, "Wrong launch")
    if rehearsal:
        require((issue,pub) == (TEST_ISSUE,TEST_PUB), "Unknown historical rehearsal")
    else:
        require(EARLIEST <= issue and FIRST <= pub < LAST, "Issue outside registration")
    token, release, recorded = None, None, None
    for kind, version in (("live","dsm2"),("live:ours","ours")):
        stamp, raw = db.execute("SELECT recorded,made FROM cycles WHERE cycle=? AND kind=?",
                                (issue,kind)).fetchone()
        made = decode(raw)
        when = datetime.fromisoformat(made["now"])
        require(when.tzinfo is not None and when.timestamp()==issue and issue<=stamp<=pub,
                "Inconsistent issue clocks")
        require(made["version"]==version and made.get("release") and made.get("publication_token"),
                "Unexpected release")
        if kind == "live":
            token, release, recorded = made["publication_token"], made["release"], stamp
        else:
            require(token==made["publication_token"] and release==made["release"], "Release pair mismatch")
    return dict(issue=issue, pub=pub, recorded=recorded, release=release)


def station(db, run, site, reach):
    provider = "cdec" if reach == "feather" else "usgs"
    current = db.execute(
        "SELECT point,state FROM baseline_snapshots b JOIN points p ON p.id=b.point "
        "WHERE kind='live' AND cycle=? AND p.site=? AND p.reach=? AND p.source=? "
        "AND p.parameter='discharge' AND p.field='flow'",
        (run["issue"],site,reach,provider)).fetchall()
    require(len(current)==1, "Missing or ambiguous station")
    pid, raw = current[0]
    rows, frozen = unpack(raw, run["issue"], run["recorded"])
    require(rows, "No station history")
    old = db.execute(
        "SELECT cycle,recorded,published,state FROM baseline_snapshots b JOIN cycles USING(cycle,kind) "
        "JOIN publication_receipts USING(cycle,kind) JOIN points p ON p.id=b.point "
        "WHERE kind='live' AND cycle<? AND published<=? AND recorded>=? AND p.site=? AND p.reach=? "
        "AND p.source=? AND p.parameter='discharge' AND p.field='flow' ORDER BY cycle DESC LIMIT 4",
        (run["issue"],run["issue"],run["issue"]-3*DAY,site,reach,provider)).fetchall()
    histories, previous = [rows], []
    for cycle, stored, released, state in old:
        require(cycle<=stored<=released<=run["issue"], "Late historical packet")
        history, identity = unpack(state, cycle, stored)
        histories.append(history)
        previous.append(identity)
    x, _ = strict(run["issue"], provider, histories)
    track = point(db, run["issue"], pid)
    require(x is not None and track is not None, "Insufficient strict station coverage")
    require(0 < x["acquired"] <= run["issue"] and x["last"]<=run["issue"], "Wrong vintage")
    details = dict(pid=pid, frozen=frozen, previous=previous, acquired=x["acquired"], last=x["last"])
    return (dict(**x, **track, source=provider, publishedHold=rows[-1][1]),
            exact(histories, run["issue"], provider), details)


def forecasts(file, req, archive, tracks, rehearsal=False):
    gauges = read(V/"cache_issues_20261231/inventory.json")["map"]
    distance = gauges[CACHE]["metres"]
    results, missing, support = {}, {}, {}
    with closing(sqlite3.connect(file.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        run = identify(db, req, rehearsal)
        for key, previous in tracks.items():
            link = gauges[key]
            try:
                u, d = key.split("-")
                upstream, _, a = station(db, run, u, link["reach"])
                downstream, observed, b = station(db, run, d, link["reach"])
                launch = dict(**run, points={u:upstream,d:downstream})
                body = forecast(launch, link, distance)
                ratio = link["metres"]/distance
                extra, info = alternatives(launch, link, body, ratio)
                body["forecast"].update(extra)
                body["weights"] = info
                errors = matched(previous, run["issue"], observed)
                select = estimate(body, upstream_array(upstream), ratio, errors)
                require(body["targets"] and min(body["targets"]) > run["pub"] and
                        max(body["targets"]) == run["issue"]+14*DAY, "Forecast horizon")
                support[key] = dict(upstream=a, downstream=b, selection=select)
                results[key] = body
            except ValueError as exc:
                if key == CACHE:
                    raise
                missing[key] = str(exc)
    require(CACHE in results, "No primary case")
    report = dict(type="cache-rehearsal" if rehearsal else "prospective-cache", issue=run["issue"],
                  published=run["pub"], recorded=run["recorded"], release=run["release"], archive=archive,
                  source=source(), prior=TRACKS, stations=support, missing=missing)
    return results, report


def upstream_array(site):
    import numpy as np
    return np.array(site["history"])


def seal(data, report, target):
    require(not target.exists() and not target.is_symlink(), "Already sealed")
    payload = encode(data)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        stage = Path(folder)/"pending"
        stage.mkdir(mode=0o700)
        with (stage/"predictions.json").open("xb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        stamp = math.ceil(time.time())
        if report["type"] == "prospective-cache":
            require(report["published"] <= stamp < STOP and target.name=="cache-0620", "Expired or wrong name")
        else:
            require(report["type"]=="cache-rehearsal" and target.name=="cache-rehearsal", "Unknown type")
        receipt = dict(report, locked=stamp, sha256=hashlib.sha256(payload).hexdigest())
        with (stage/"receipt.json").open("xb") as f:
            f.write(encode(receipt)+b"\n")
            f.flush()
            os.fsync(f.fileno())
        for p in stage.iterdir():
            p.chmod(0o400)
        require(not target.exists() and not target.is_symlink(), "Concurrent lock")
        stage.rename(target)
    print(receipt["type"], stamp, receipt["sha256"], len(receipt["stations"]))


def main():
    os.umask(0o077)
    require(len(sys.argv) == 4, "Usage: seal.py packet historical-estimates destination")
    folder, old, dest = (Path(x) for x in sys.argv[1:])
    require(FIRST <= time.time() < STOP and dest.name=="cache-0620", "Outside forward window")
    require(not dest.exists(), "Output exists")
    registration = read(HERE/"registered.json")
    require(registration["source"] == source() and registration["prior"] == TRACKS, "Unregistered source")
    file, report = public_packet(folder)
    body, record = forecasts(file, report["request"], report["digest"], earlier(old))
    require(record["published"] <= time.time() and record["source"] == registration["source"], "Lock mismatch")
    seal(body, record, dest)


if __name__ == "__main__":
    main()
