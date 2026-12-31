"""Independent observation-side test for captured salt predictors and time integrity."""
from collections import Counter, defaultdict
from contextlib import closing
import argparse
import json
from pathlib import Path
import zlib

import numpy as np
from fdmr_runner import contest
from assess import paired, save, scope, tables
from predict import DAY, START, END, UNITS


def scores(frozen, ledger, observation):
    db = contest._Observations(observation)
    stats, data, audits = {}, {}, defaultdict(Counter)
    for line in frozen.read_text().splitlines():
        row = json.loads(line)
        loc = row["source"], row["site"], row["param"]
        if loc not in data:
            assert db.unit(*loc) == UNITS[row["param"]]
            current = dict(observation.execute(
                "SELECT t,value FROM obs JOIN series ON series_id=id WHERE source=? AND site=? AND parameter=? "
                "AND t BETWEEN ? AND ? AND value IS NOT NULL ORDER BY t", (*loc, START - 31*DAY, END)))
            values = [(t, v) for t, v in current.items() if np.isfinite(v)]
            data[loc] = np.array([t for t, _ in values]), np.array([v for _, v in values]), current
        times, values, current = data[loc]
        group = scope(row)
        audit = audits[group + "-" + row["param"] + "-" + row["selection"]]
        state = json.loads(ledger.execute(
            "SELECT state FROM baseline_snapshots WHERE cycle=? AND kind=? AND point=?",
            (row["issue"], row["kind"], row["pid"])).fetchone()[0])
        assert row["frozen"] == state["history_sha256"]
        raw = json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))["rows"]
        audit["starts"] += 1
        audit["history_rows"] += len(raw)
        audit["after_nominal"] += row["delayed"]
        audit["history_missing_now"] += sum(t not in current for t, *_ in raw)
        audit["history_changed"] += sum(t in current and abs(current[t] - v) > 1e-8 for t, v, *_ in raw)
        audit["max_age_seconds"] = max(row["age"], audit["max_age_seconds"])
        audit["max_publication_delay_seconds"] = max(row["delay"], audit["max_publication_delay_seconds"])
        day = (row["issue"] - START) // DAY + 1
        if row["selection"] == "all":
            if day < 28:
                continue
            block, n = "newestAll", 1
        elif 28 <= day <= 30:
            block, n = "newest", 1
        elif 24 <= day <= 27:
            block, n = "late", 3
        elif 4 <= day <= 16:
            block, n = "full", 14
        else:
            continue
        if row["pub"] + DAY * n > END:
            audit["not_yet_mature"] += 1
            continue
        checks = {t: v for t, v in paired(row, times, values).items() if v[1] <= row["pub"] + n * DAY}
        if len({(v[1] - row["pub"] - 1) // DAY for v in checks.values()}) != n:
            audit["incomplete"] += 1
            continue
        lo, hi = row["limits"]
        for measured, (distance, target, i, actual) in checks.items():
            assert abs(target - measured) == distance <= 1800
            audit["pairs"] += 1
            audit["exact"] += int(distance == 0)
            audit["max_offset_seconds"] = max(audit["max_offset_seconds"], int(distance))
            audit["reading_later_than_target"] += int(measured > target)
            windows = [block, block + "/" + row["release"],
                       block + ("/ageLE1h" if row["age"] <= 3600 else "/ageGT1h")]
            if actual <= lo:
                windows.append(block + "/low")
            if actual >= hi:
                windows.append(block + "/high")
            if not distance:
                windows.append(block + "/exact")
            if n == 14 and target > row["pub"] + 13*DAY:
                windows.append("day14")
            for window in windows:
                key = group, row["param"], window, row["source"], row["site"]
                bucket = stats.setdefault(key, dict(times=set(), starts=set(), pairs=0, errors=defaultdict(list)))
                bucket["times"].add(measured)
                bucket["starts"].add(row["issue"])
                bucket["pairs"] += 1
                for model, sequence in row["forecast"].items():
                    bucket["errors"][model].append(sequence[i] - actual)
    return tables(stats), audits


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(contest._read_only(args.store / "ledger/sf-bay-delta.sqlite")) as ledger, \
            closing(contest._read_only(args.store / "fdmr.sqlite")) as obs:
        (stations, summary), audits = scores(args.frozen, ledger, obs)
    args.output.mkdir()
    # Release all station rows for principal windows and all grouped sensitivities.
    save(args.output / "stations.csv", [r for r in stations if "/" not in r["block"]])
    save(args.output / "summary.csv", summary)
    (args.output / "support.json").write_text(json.dumps(audits, indent=2, sort_keys=True)+"\n")
    print(len(stations), "detail rows checked,",len(summary), "summary rows")
