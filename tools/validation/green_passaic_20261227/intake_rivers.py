"""Match original NWPS and archived HML discharges to the registered sites and clocks."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
FIELD = HERE.parent / "field_outlook_20261227"
SITES = {
    "CAMN4": ("01379500", "ny-harbor", "input"),
    "PINN4": ("01381900", "ny-harbor", "target"),
    "LTFN4": ("01389500", "ny-harbor", "target"),
    "GPUW1": ("12106700", "puget-sound", "input"),
    "AUBW1": ("12113000", "puget-sound", "target"),
    "HAHW1": ("12105900", "puget-sound", "different upstream site"),
}
H = 3600
STEP = 6 * H
DAY = 24 * H
QCLOCKS = {
    "ny-harbor": [
        [1796882400, 1796885080, 1796885082],
        [1796960700, 1796962400, 1796962401],
        [1797043500, 1797045209, 1797045210],
        [1797137100, 1797138752, 1797138753],
    ],
    "puget-sound": [[1796968800, 1796972893, 1796972894], [1797039900, 1797042506, 1797042507]],
}


def read_origins(store):
    """The only production query for this inventory. Recheck against the saved receipt."""
    import sqlite3
    from contextlib import closing

    results = {}
    for region, clocks in QCLOCKS.items():
        results[region] = []
        with closing(
            sqlite3.connect(
                (store / "ledger" / (region + ".sqlite")).resolve().as_uri() + "?mode=ro", uri=True
            )
        ) as db:
            for issue, _, _ in clocks:
                ((t, c, p),) = db.execute(
                    "SELECT c.cycle,c.recorded,r.published FROM cycles c JOIN publication_receipts r USING(cycle,kind) WHERE c.kind='live' AND c.cycle=?",
                    (issue,),
                ).fetchall()
                results[region].append([t, c, p])
    assert results == QCLOCKS


def stamp(value, fmt="%Y-%m-%d %H:%M"):
    return int(datetime.strptime(value, fmt).replace(tzinfo=timezone.utc).timestamp())


def utc(value):
    return stamp(value, "%Y-%m-%dT%H:%M:%SZ")


def column(name1, unit1, name2, unit2):
    """The Auburn issuance puts discharge first. Other sites put it second."""
    fields = [
        k
        for k, name, units in [("primary", name1, unit1), ("secondary", name2, unit2)]
        if name in {"Flow", "River Discharge"} and units == "kcfs"
    ]
    if len(fields) != 1:
        raise ValueError("need one explicitly labelled discharge in kcfs")
    return fields[0]


def valid(points, issue):
    return bool(
        points
        and points[0][0] > issue
        and points[0][0] % STEP == 0
        and all(
            t == points[0][0] + i * STEP and v >= 0 and math.isfinite(v) for i, (t, v) in enumerate(points)
        )
    )


def recent(archive, origin, delay):
    """Select by timestamp only. An invalid newest issue does not allow backfilling."""
    eligible = [k for k in archive if delay * H <= origin - k <= DAY]
    if not eligible:
        return None
    issue = max(eligible)
    curve = archive[issue]
    if not valid(curve, issue):
        return dict(issued=issue, valid=False)
    ahead = [t for t, _ in curve if t > origin]
    spans = curve[0][0] <= origin and curve[-1][0] >= origin + 48 * H
    return dict(
        issued=issue,
        valid=True,
        n=len(curve),
        first=curve[0][0],
        last=curve[-1][0],
        future=len(ahead),
        hours=(curve[-1][0] - origin) / H,
        brackets_48h=spans,
    )


def load_hml(raw):
    archive = {lid: defaultdict(list) for lid in SITES}
    for file in ("hml-nj.csv", "hml-wa.csv"):
        for r in csv.DictReader(io.StringIO(raw[file].decode("utf8"))):
            i = r["station"]
            k = column(r["primaryname"], r["primaryunits"], r["secondaryname"], r["secondaryunits"])
            when = stamp(r["issued[UTC]"])
            val = r[k + "_value"]
            archive[i][when].append([stamp(r["forecast_valid[UTC]"]), float(val) if val else math.nan])
    for rows in archive.values():
        for curve in rows.values():
            curve.sort()
    return archive


def parse(lid, site, region, metadata, fc, receipt):
    assert metadata["lid"] == lid and metadata["usgsId"] == site
    assert metadata["rfc"]["abbreviation"] == ("NWRFC" if region == "puget-sound" else "MARFC")
    data = fc["data"]
    if not data:
        return dict(points=0)
    assert fc["wfo"] == metadata["wfo"]["abbreviation"]
    key = column(fc["primaryName"], fc["primaryUnits"], fc["secondaryName"], fc["secondaryUnits"])
    at = utc(fc["issuedTime"])
    generated = {utc(x["generatedTime"]) for x in data}
    assert len(generated) == 1 and at <= min(generated) <= receipt
    pts = [[utc(x["validTime"]), x[key]] for x in data]
    assert valid(pts, at)
    return dict(
        points=len(pts),
        field=key,
        issue=at,
        created=min(generated),
        first=pts[0][0],
        last=pts[-1][0],
        after_capture=sum(t > receipt for t, _ in pts),
        hours_after_capture=(pts[-1][0] - receipt) / H,
    )


def compute(raw, receipts):
    archive = load_hml(raw)
    trials = json.loads((FIELD / "trials.json").read_bytes())
    result = dict(clocks=QCLOCKS, sites={}, xml_counts={}, bulletins={}, receipts=receipts)
    drivers = {}
    for lid, (site, region, role) in SITES.items():
        clocks = QCLOCKS[region]
        for dates in trials["regions"][region]["sites"].values():
            assert [(d["issue"], d["published"]) for d in dates] == [(t, p) for t, c, p in clocks]
        name, fc = lid + ".json", lid + "-fc.json"
        url = "https://api.water.noaa.gov/nwps/v1/gauges/" + lid
        assert receipts[name]["url"] == url and receipts[fc]["url"] == url + "/stageflow/forecast"
        capture = max(receipts[name]["retrieved"], receipts[fc]["retrieved"])
        now = parse(lid, site, region, json.loads(raw[name]), json.loads(raw[fc]), capture)
        rows = archive[lid]
        starts = []
        chosen = set()
        for t, c, p in clocks:
            assert 0 < c <= p
            origin = min(t, c)
            days = {str(age): recent(rows, origin, age) for age in (1, 6)}
            for item in days.values():
                if item and item["valid"]:
                    chosen.add(item["issued"])
            starts.append(
                dict(
                    issue=t,
                    origin=origin,
                    published=p,
                    exact_issue=t in rows,
                    age_checks=days,
                    supported=all(item and item.get("brackets_48h") for item in days.values()),
                )
            )
        n = sum(s["supported"] for s in starts)
        result["sites"][lid] = dict(
            usgs=site,
            region=region,
            role=role,
            latest=now,
            archive_issues=len(rows),
            starts=starts,
            supported=n,
            input_candidate=role == "input" and n >= 2,
        )
        drivers[lid] = [dict(issued=k, kcfs=rows[k]) for k in sorted(chosen)]
    for name, lid in [("hanson", "HAHW1"), ("palmer", "GPUW1")]:
        root = ET.fromstring(raw[name + "-qr.xml"])
        assert root.find("{*}SiteData").attrib["id"] == lid
        result["xml_counts"][lid] = len(root.findall(".//{*}forecastValue"))
    for office in ("PHI", "SEW"):
        failure = raw[f"bulletin-{office}.txt"].decode().strip()
        assert failure == "ERROR: Could not Find: HML" + office
        result["bulletins"][office] = failure
    return result, drivers


def save(path, obj):
    if path.exists():
        assert json.loads(path.read_bytes()) == obj
    else:
        with path.open("xb") as f:
            f.write((json.dumps(obj, indent=2, allow_nan=False) + "\n").encode())


def run(path):
    raw, meta = {}, {}
    for line in (path / "fetch.jsonl").read_bytes().splitlines():
        row = json.loads(line)
        name = row["name"]
        assert name not in raw and Path(name).name == name
        raw[name] = (path / name).read_bytes()
        assert hashlib.sha256(raw[name]).hexdigest() == row["sha256"]
        meta[name] = {k: row[k] for k in ["url", "retrieved", "sha256"]}
    summary, drivers = compute(raw, meta)
    save(HERE / "inventory.json", summary)
    save(HERE / "forecasts.json", drivers)
    for i, s in summary["sites"].items():
        print(
            i,
            s["archive_issues"],
            s["supported"],
            s["latest"].get("after_capture"),
            [
                [r["hours"] if r and r["valid"] else None for r in x["age_checks"].values()]
                for x in s["starts"]
            ],
        )
    print(summary["xml_counts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--store", type=Path)
    args = parser.parse_args()
    if args.store:
        read_origins(args.store)
    run(args.folder)
