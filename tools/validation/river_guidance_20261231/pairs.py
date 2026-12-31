"""Freeze the measured-time comparison grids using only the issued records."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path
import re
import tomllib
from zipfile import ZipFile

from fdmr_adapters import cnrfc
from fdmr_runner import contest, ledger

DAY = 86400
FORECASTS = "6f42297e6e0cb59a268a7d9a6a856b4d9a5247f72f368ed7c007d3df9150f3a4"
ARCHIVE = "521bbe21dced0514bc8179b33d5c9a6f49fdfce012a53a5f4c77cd0bb781f85c"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def series(data, tag, group, points):
    with ZipFile(io.BytesIO(data)) as archive:
        if archive.namelist() != [f"{tag}_{group}_csv_export.csv"]:
            raise ValueError("Archive identity mismatch")
        with archive.open(archive.namelist()[0]) as f:
            rows = csv.reader(io.TextIOWrapper(f, encoding="utf8", errors="replace"))
            fields, types = next(rows), next(rows)
        # Reject ambiguous columns locally. An unrelated duplicate at Vernalis
        # must not reject all stations in the San Joaquin archive.
        unique = [p for p in points if list(zip(fields, types)).count((p, "QINE")) == 1]
    stamp, contents = cnrfc.parse(data, unique)
    assert tag == stamp
    result = {}
    for key, items in contents.items():
        if not items:
            continue
        times = [v.t for v in items]
        values = [v.value for v in items]
        assert times == sorted(set(times)) and all(t % 3600 == 0 for t in times)
        assert all(math.isfinite(v) for v in values)
        result[key] = (times, values)
    return result


def interpolate(times, values, target, after):
    """No extrapolation or interpolation over gaps. Both samples must follow issue."""
    i = bisect_left(times, target)
    if i == len(times) or times[i] <= after:
        return None
    if times[i] == target:
        return values[i]
    if i == 0 or times[i-1] <= after or times[i] - times[i-1] != 3600:
        return None
    f = (target - times[i-1]) / 3600.
    return (1 - f) * values[i-1] + f * values[i]


def releases(root, specs):
    manifest = root / "files.json"
    assert digest(manifest) == ARCHIVE
    files = json.loads(manifest.read_text())
    wanted = defaultdict(set)
    for group, point in specs.values():
        wanted[group].add(point)
    by_group = defaultdict(list)
    for name, info in sorted(files.items()):
        path = root / name
        group, tag = path.parent.name, path.stem
        raw = path.read_bytes()
        assert path.stat().st_mtime_ns == info["mtime_ns"]
        assert len(raw) == info["bytes"] and hashlib.sha256(raw).hexdigest() == info["sha256"]
        issued = cnrfc.issue_time(tag)
        received = (info["mtime_ns"] + 999999999) // 1000000000
        fields = series(raw, tag, group, wanted[group])
        by_group[group].append((issued, received, fields, info["sha256"]))
    assert sum(map(len, by_group.values())) == 353
    return by_group


def match(receipt, issue, point, times, values):
    text = receipt.get("how", "")
    if f"River Forecast Center {point}," not in text:
        return "inputMissing"
    final = re.search(r"to (\d{4}-\d\d-\d\dT\d\d:\d\dZ), then held", text)
    if not final:
        return "missingEnd"
    if int(datetime.fromisoformat(final.group(1)).timestamp()) != times[-1]:
        return "endMismatch"
    details = receipt.get("discharge_join")
    if not details:
        return "sameEnd"
    for name, lead in (("forecast_anchor_m3_s", "anchor_lead_s"), ("forecast_at_check_m3_s", "check_lead_s")):
        actual = details.get(name)
        guess = interpolate(times, values, issue + details[lead], -1)
        if actual is None or guess is None or not math.isclose(guess, actual, rel_tol=1e-8, abs_tol=1e-7):
            return "anchorMismatch"
    return "bothAnchors"


def paired(row, stamp, times, values):
    pub = row["pub"]
    predicted = row["forecast"]["issued"]
    grid = []
    inverse = []
    for i, t in enumerate(row["targets"]):
        if t <= pub:
            raise ValueError("Unpublished target")
        value = interpolate(times, values, t, stamp)
        if value is not None:
            grid.append((t, predicted[i], value))
    for t, value in zip(times, values):
        if t > pub and t > stamp:
            modeled = interpolate(row["targets"], predicted, t, pub)
            if modeled is not None:
                inverse.append((t, modeled, value))
    return grid, inverse


def generate(rows, root, db, config, audit):
    settings = tomllib.loads(config.read_text())
    reference = {}
    for gauge in settings["gauges"]:
        source = gauge.get("forecast", {})
        if source.get("source") != "cnrfc" or gauge["role"] != "main":
            continue
        addr = gauge["reach"], gauge.get("source", "usgs"), gauge["site"]
        assert addr not in reference
        reference[addr] = source["group"], source["point"]
    groups = releases(root, reference)
    clocks = {}
    for line in rows.read_text().splitlines():
        row = json.loads(line)
        if row["region"] != "sf-bay-delta" or row["reach"] == "delta":
            continue
        assert row["param"] == "discharge" and row["field"] == "flow"
        issue, pub = row["issue"], row["pub"]
        assert row["last"] <= issue <= pub
        site = row["site"]
        tally = audit[site]
        tally["available"] += 1
        addr = row["reach"], row["source"], site
        if addr not in reference:
            tally["noProvider"] += 1
            continue
        group, point = reference[addr]
        eligible = [release for release in groups[group]
                    if 0 <= issue - release[0] < 2 * DAY and release[1] <= issue]
        if not eligible:
            tally["unavailableAtIssue"] += 1
            continue
        issued, acquired, fields, sha = max(eligible, key=lambda x: x[0])
        if point not in fields:
            tally["noFlowColumn"] += 1
            continue
        if issue not in clocks:
            record = db.execute("SELECT made,published FROM cycles JOIN publication_receipts USING(cycle,kind) "
                                "WHERE cycle=? AND kind='live'", (issue,)).fetchone()
            assert record and record[1] == pub
            clocks[issue] = ledger._made(record[0])
        made = clocks[issue]
        assert made.get("release") == row["release"]
        reach = next(r for r in made["reaches"] if r["id"] == row["reach"])
        records = [a for a in reach["assumptions"]
                   if a.get("input") == f"{row['source']} {site} discharge (main)"]
        if len(records) != 1:
            tally["ambiguousReceipt"] += 1
            continue
        times, values = fields[point]
        status = match(records[0], issue, point, times, values)
        tally[status] += 1
        if status not in ("sameEnd", "bothAnchors"):
            continue
        grid, inverse = paired(row, issued, times, values)
        if not grid or not inverse:
            tally["noCommonGrid"] += 1
            continue
        assert all(len(set(row["forecast"][k])) == 1 for k in ("hold", "strict"))
        base = {k: row[k] for k in ("reach", "source", "site", "issue", "pub", "release")}
        yield dict(base, group=group, point=point, issued=issued, written=acquired, sha=sha,
                   check=status, last=times[-1], grid=grid, inverse=inverse,
                   published_hold=row["forecast"]["hold"][0], held=row["forecast"]["strict"][0],
                   long=list(zip(row["targets"], row["forecast"]["issued"])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("tracks", "archive", "ledger", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    config = Path("regions/sf-bay-delta/region.toml")
    assert digest(args.tracks) == FORECASTS
    audit = defaultdict(Counter)
    args.output.mkdir()
    destination = args.output / "paired.jsonl"
    with closing(contest._read_only(args.ledger.resolve())) as db, destination.open("x") as dst:
        for row in generate(args.tracks, args.archive, db, config, audit):
            dst.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
    info = dict(source=FORECASTS, manifest=ARCHIVE, paired=digest(destination),
                mapping=digest(config), support=audit)
    (args.output / "receipt.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info["paired"], sum((Counter(v) for v in audit.values()), Counter()))


if __name__ == "__main__":
    main()
