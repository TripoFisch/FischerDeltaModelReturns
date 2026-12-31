"""Freeze one new lower Feather research forecast using only the documented input receipts."""
import argparse
import base64
from contextlib import closing
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import time

import numpy as np

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
ROOT = VAL.parents[1]
for name in ("feather_arrival", "river_offset", "river_guidance", "river_response",
             "river_route", "river_memory", "salt_vintage", "salt_provenance"):
    sys.path.insert(0, str(VAL / (name + "_20261231")))
sys.path.insert(0, str(HERE))

from arrival import simulate
from fdmr_adapters import cnrfc
from fdmr_runner import ledger
from pairs import match, series
from replay import CODES, DAY, geometry
from response import strict_snapshot
from collections import Counter

DB = "store/ledger/sf-bay-delta.sqlite"
CAPTURE = 1798697580  # 06:13 UTC
CUT = CAPTURE + 120
FIRST = CUT + 300
LAST = FIRST + 80 * 60
STOP = FIRST + 100 * 60
REHEARSAL = 1798593300
SENSORS = {"GRL": ("feather", "cdec"), "FSB": ("feather", "cdec"), "11421000": ("yuba", "usgs")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def source_hashes():
    names = [HERE / f for f in ("plan.md", "freeze.py", "verify_forward.py")]
    names += [VAL / "feather_arrival_20261231" / f for f in ("arrival.py", "plan.md")]
    names += [VAL / (key + "_20261231") / f for key, f in (
        ("river_route", "replay.py"), ("river_guidance", "pairs.py"), ("river_response", "response.py"),
        ("river_memory", "predict.py"), ("salt_vintage", "vintage.py"))]
    names += [ROOT / f for f in (
        "python/fdmr_plugins/river_routing/model.py", "python/fdmr_plugins/river_routing/channel.py",
        "python/fdmr_runner/ledger.py", "python/fdmr_runner/forecast.py", "python/fdmr_adapters/cnrfc.py",
        "regions/sf-bay-delta/feather.json", "tools/validation/river_budget/inputs/tributary_measurements.json")]
    return {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in names}


def validate_input(folder, rehearsal):
    receipt = read(folder/"receipt.json")
    req = receipt["request"]
    kind = "rehearsal" if rehearsal else "preissue"
    require(receipt["type"] == kind, "Incorrect input class")
    begin = REHEARSAL-120 if rehearsal else CAPTURE
    require(begin <= req["captured"] <= receipt["sealed"] < begin + 120, "Invalid capture time")
    zipped = (folder/"FeatherYuba.zip").read_bytes()
    readings = (folder/"THA.json").read_bytes()
    require(sha(zipped) == req["zip_sha256"] and sha(readings) == req["series_sha256"], "Input changed")
    require((folder/"FeatherYuba.zip").stat().st_mtime_ns == req["mtime_ns"]
            and req["mtime_ns"] <= req["captured"] * 1_000_000_000, "Unverified archive time")
    body = dict(request=req, zip=base64.b64encode(zipped).decode(), series=base64.b64encode(readings).decode())
    require(receipt["sha256"] == sha(encode(body)), "Unverified input packet")
    stamp = cnrfc.issue_time(req["tag"])
    require(0 <= req["captured"] - stamp < 48 * 3600, "Invalid guidance release")
    guidance = series(zipped, req["tag"], "FeatherYuba", CODES.values())
    require(set(guidance) == set(CODES.values()), "Unavailable forecast series")
    rows = np.asarray(json.loads(readings), dtype=float)
    require(rows.shape == (req["series_count"], 3) and np.isfinite(rows).all() and len(rows) >= 20,
            "Missing release data")
    t, y, fetched = rows.T
    require(np.all(np.diff(t) > 0) and np.all(fetched > 0) and
            max(t[-1], fetched.max()) <= req["captured"] and t[0] >= req["captured"] - 4 * DAY,
            "Release observation after input lock")
    return receipt, guidance, (t.astype(int), y)


def verify_publication(folder, rehearsal):
    report = read(folder/"receipt.json")
    db = folder / DB
    require(db.is_file() and not any(db.parent.glob(db.name + "-*")), "Not a sealed ledger")
    with db.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    require(report["bytes"] == db.stat().st_size and report["digest"] == sha(encode({DB: digest})),
            "Ledger receipt mismatch")
    if rehearsal:
        require(report["request"]["issue"] == REHEARSAL and report["request"]["revision"] == "rehearsal",
                "Unregistered historical rehearsal")
    else:
        require(FIRST <= report["request"]["published"] < LAST, "Issue outside study")
    return db, report


def load_issue(db, req, guidance, after, rehearsal):
    issue, pub = req["issue"], req["published"]
    begin = pub if rehearsal else FIRST
    stop = pub+1 if rehearsal else LAST
    actual = db.execute(
        "SELECT cycle,published FROM publication_receipts WHERE kind IN ('live','live:ours') "
        "AND published>=? AND published<? GROUP BY cycle,published HAVING count(DISTINCT kind)=2 "
        "ORDER BY published,cycle LIMIT 1", (begin,stop)).fetchone()
    require(actual == (issue, pub) and after <= issue <= pub, "Missing the first verified issue")
    raw, recorded = db.execute("SELECT made,recorded FROM cycles WHERE kind='live' AND cycle=?", (issue,)).fetchone()
    made = ledger._made(raw)
    require(ledger.stamp(made["now"]) == issue and issue <= recorded <= pub, "Inconsistent issue clocks")
    logs = {}
    records = {}
    published_values = {}
    for site, (reach, source) in SENSORS.items():
        candidates = db.execute(
            "SELECT p.id,state FROM points p JOIN baseline_snapshots b ON p.id=b.point "
            "WHERE b.kind='live' AND b.cycle=? AND p.site=? AND p.source=? "
            "AND p.reach=? AND p.parameter='discharge' AND p.field='flow'",
            (issue, site, source, reach)).fetchall()
        require(len(candidates) == 1, "Ambiguous flow station")
        pid, state = candidates[0]
        history = json.loads(state)["history_sha256"]
        lookup = dict(issue=issue, pub=pub, kind="live", reach=reach, site=site, source=source,
                      param="discharge", field="flow", frozen=history)
        table = strict_snapshot(db, lookup, Counter())
        require(table is not None, "Inadequate pre-start observations")
        t, y = table
        use = t >= issue - 4 * DAY
        records[site] = t[use], y[use]
        logs[site] = dict(snapshot=history, used=sha(encode([t[use].tolist(), y[use].tolist()])),
                          last=int(t[-1]), count=int(use.sum()))
        if site in CODES:
            point = CODES[site]
            meta = next(r for r in made["reaches"] if r["id"] == reach)
            desc = [r for r in meta["assumptions"] if r.get("input") == f"{source} {site} discharge (main)"]
            require(len(desc) == 1 and match(desc[0], issue, point, *guidance[point]) == "bothAnchors",
                    "Provider does not match the published handoff")
        if site in ("GRL","FSB"):
            items = list(db.execute(
                "SELECT t,value FROM predictions WHERE cycle=? AND kind='live' AND point=? "
                "AND t>? AND t<=? AND value IS NOT NULL ORDER BY t", (issue, pid, pub, issue+14*DAY)))
            require(items and len(items) == len(dict(items)), "Missing public forecast")
            published_values[site] = items
    return records, logs, published_values, made["release"]


def build(product, preissue, rehearsal=False):
    ledger_path, report = verify_publication(product, rehearsal)
    meta, guidance, release = validate_input(preissue, rehearsal)
    req = report["request"]
    issue, pub = req["issue"], req["published"]
    with closing(sqlite3.connect(ledger_path.resolve().as_uri()+"?mode=ro&immutable=1",
                                 uri=True, timeout=.5)) as db:
        records, history, official, version = load_issue(db, req, guidance, meta["sealed"], rehearsal)
    records["THA"] = release
    simulation, stats = simulate(issue, records, geometry(), guidance)
    values = {key: data.tolist() for key,data in simulation.items() if key != "GRL_provider"}
    require(len(values["times"]) == 1344, "Incorrect lead axis")
    for site, items in official.items():
        require(set(dict(items)).issubset(values["times"]), "Public clock differs from the solver")
    provider = [[t,float(v)] for t,v in zip(values["times"], simulation["GRL_provider"])
                if t <= guidance[CODES["GRL"]][0][-1]]
    # The provider timeline is intentionally shorter. No held tail counts as guidance.
    body = dict(issue=issue, published=pub, forecast=values, official=official, provider=provider)
    receipt = dict(type="rehearsal" if rehearsal else "prospective", issue=issue, published=pub,
                   release=version, archive=report["digest"], preissue=meta, stations=history,
                   diagnostics=stats, source=source_hashes())
    return body, receipt


def seal(body, receipt, target):
    require(not target.exists(), "Forecast has already been sealed")
    payload = encode(body)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        stage = Path(scratch)/"pending"
        stage.mkdir(mode=0o700)
        with (stage/"predictions.json").open("xb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        stamp = math.ceil(time.time())
        if receipt["type"] != "rehearsal":
            require(receipt["published"] <= stamp < STOP, "Private lock deadline exceeded")
        receipt = dict(receipt, locked=stamp, sha256=sha(payload))
        with (stage/"receipt.json").open("xb") as f:
            f.write(encode(receipt)+b"\n")
            f.flush()
            os.fsync(f.fileno())
        for file in stage.iterdir():
            file.chmod(0o400)
        require(not target.exists(), "Concurrent seal")
        stage.rename(target)
    print(receipt["type"], receipt["locked"], receipt["sha256"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("issue", type=Path)
    p.add_argument("preissue", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--rehearse", action="store_true")
    args = p.parse_args()
    os.umask(0o077)
    if not args.rehearse:
        require(FIRST <= time.time() < STOP and args.output.name == "locked-0620",
                "Wrong time or destination")
    else:
        require(args.output.name.startswith("rehearsal-"), "Use a separate rehearsal path")
    require(not args.output.exists(), "Duplicate forecast")
    body, receipt = build(args.issue, args.preissue, args.rehearse)
    seal(body, receipt, args.output)


if __name__ == "__main__":
    main()
