"""Verify paired river guidance against only measured discharge."""
from collections import defaultdict
from contextlib import closing
import argparse
import csv
import json
from math import sqrt
from pathlib import Path
from statistics import median

import numpy as np
from fdmr_runner import contest, ledger
from predict import START, END, DAY
from pairs import digest

MODES = ("exact", "nearest", "agency_hour")


def match(samples, times, values, published, mode):
    paired = {}
    for slot in samples:
        t = slot[0]
        if not published < t <= END:
            continue
        ix = ledger._nearest(times, t)
        if ix is None:
            continue
        when = int(times[ix])
        if not published < when <= END or (mode != "nearest" and when != t):
            continue
        item = (abs(when - t), t, float(values[ix]), tuple(slot[1:]))
        if when not in paired or item < paired[when]:
            paired[when] = item
    return paired


def calculate(path, db):
    readings = contest._Observations(db)
    cache = {}
    combined = defaultdict(list)
    coverage = []
    for line in path.read_text().splitlines():
        item = json.loads(line)
        address = item["source"], item["site"], "discharge"
        if address not in cache:
            assert readings.unit(*address) == "m3/s"
            _, times, values = ledger._readings(readings, *address, None, START, END)
            keep = (times <= END) & np.isfinite(values)
            cache[address] = times[keep], values[keep]
        issued, pub = item["issue"], item["pub"]
        assert max(item["issued"], item["written"]) <= issued <= pub
        start = 1 + (issued - START) // DAY
        for mode in (*MODES, "long"):
            key = "inverse" if mode == "agency_hour" else "long" if mode == "long" else "grid"
            samples = item[key]
            pairs = match(samples, *cache[address], pub, mode)
            days = {(t - pub - 1) // DAY for _, t, _, _ in pairs.values()}
            long = mode == "long"
            finish = pub + 14 * DAY if long else samples[-1][0]
            expected = 14 if long else (finish - pub) // DAY
            complete = (finish <= END and expected >= 1 and all(d in days for d in range(expected))
                        and (long or len(pairs) >= .75 * len(samples)))
            coverage.append(dict(site=item["site"], point=item["point"], mode=mode,
                                 release=item["release"], day=start, issue=issued, published=pub,
                                 provider_issue=item["issued"], provider_received_by=item["written"],
                                 provider_sensor_check=item["check"], provider_end=item["last"],
                                 first_lead_h=(samples[0][0] - pub) / 3600,
                                 last_lead_h=(samples[-1][0] - pub) / 3600, scheduled=len(samples),
                                 measured=len(pairs), eligible=complete))
            for when, (_, t, actual, predictions) in pairs.items():
                if long:
                    if not complete:
                        continue
                    blocks = ["full14"]
                    if t > item["last"]:
                        blocks.append("beyond_provider")
                else:
                    lead = (t - pub - 1) // DAY + 1
                    blocks = ["elapsed", "day1" if lead == 1 else "days2_3" if lead < 4
                              else "days4_7" if lead <= 7 else "later"]
                    if complete:
                        blocks.append("shared")
                    if item["check"] == "bothAnchors":
                        blocks.append("anchors")
                    if 28 <= start <= 30 and pub + DAY <= END and lead == 1:
                        blocks.append("newest_day1")
                errors = dict(sturgeon=predictions[0]-actual, hold=item["held"]-actual,
                              published_hold=item["published_hold"]-actual)
                if not long:
                    errors["cnrfc"] = predictions[1]-actual
                for block in blocks:
                    combined[mode, block, item["site"], item["point"]].append(
                        (when, issued, (t - pub) / 3600., errors))
    return combined, coverage


def station_table(groups):
    for (mode, block, site, point), rows in sorted(groups.items()):
        lead = [r[2] for r in rows]
        pairs = len(rows)
        # Remove one common pair, selected solely by Sturgeon's squared miss.
        worst = max(range(pairs), key=lambda i: abs(rows[i][3]["sturgeon"]))
        for model in rows[0][3]:
            error = np.array([r[3][model] for r in rows])
            assert np.isfinite(error).all()
            reduced = sqrt(float(np.delete(error, worst).dot(np.delete(error, worst))) / (pairs-1)) if pairs > 1 else None
            yield dict(mode=mode, block=block, site=site, point=point, model=model, pairs=pairs,
                       unique_readings=len({r[0] for r in rows}), starts=len({r[1] for r in rows}),
                       min_lead_h=min(lead), max_lead_h=max(lead), rmse=sqrt(float(error @ error) / pairs),
                       bias=float(error.mean()), mae=float(abs(error).mean()), without_worst=reduced)


def summarize(table):
    groups = defaultdict(dict)
    for r in table:
        index = r["mode"], r["block"], r["site"]
        groups[index][r["model"]] = r
    for mode, block in sorted({index[:2] for index in groups}):
        entries = [v for k, v in groups.items() if k[:2] == (mode, block)]
        for model in entries[0]:
            rows = [entry[model] for entry in entries]
            pairs = sum(r["pairs"] for r in rows)
            record = dict(mode=mode, block=block, model=model, stations=len(rows), pairs=pairs,
                          unique_readings=sum(r["unique_readings"] for r in rows),
                          starts=sum(r["starts"] for r in rows),
                          rmse=median(r["rmse"] for r in rows),
                          mae=sum(r["pairs"] * r["mae"] for r in rows) / pairs,
                          min_h=min(r["min_lead_h"] for r in rows), max_h=max(r["max_lead_h"] for r in rows))
            for other in ("cnrfc", "sturgeon", "hold"):
                ref = [entry[other] for entry in entries if other in entry]
                assert not ref or [(r["site"], r["pairs"]) for r in ref] == [(r["site"], r["pairs"]) for r in rows]
                for measure in ("rmse", "without_worst"):
                    col = other + "_" + measure
                    tests = [r[measure] - base[measure] for r, base in zip(rows, ref)
                             if r[measure] is not None and base[measure] is not None]
                    record["wins_" + col] = sum(v < -1.e-9 for v in tests) if tests else None
                    record["ties_" + col] = sum(abs(v) <= 1.e-9 for v in tests) if tests else None
            yield record


def save(path, rows):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("observations", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    path = args.source / "paired.jsonl"
    assert digest(path) == json.loads((args.source / "receipt.json").read_text())["paired"]
    with closing(contest._read_only(args.observations.resolve())) as db:
        groups, coverage = calculate(path, db)
    stations = list(station_table(groups))
    report = list(summarize(stations))
    args.destination.mkdir()
    for name, rows in (("stations", stations), ("coverage", coverage), ("summary", report)):
        save(args.destination / (name + ".csv"), rows)
        print(name, len(rows))


if __name__ == "__main__":
    main()
