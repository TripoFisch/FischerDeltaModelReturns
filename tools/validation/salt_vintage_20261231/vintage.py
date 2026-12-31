"""Bound availability at nominal issue by using only recorded evidence of earlier acquisition."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import argparse
import zlib

import numpy as np

from ablate import cases, fresh, location
from predict import DAY, BAY


def capture(db, row, raw, audit):
    """Ablation in the larger as-published cohort, without a nominal deadline."""
    return np.asarray([r[0] for r in raw]), np.asarray([r[1] for r in raw])


def vintage(db, row, raw, audit):
    issue = row["issue"]
    values = {}

    def ingest(history, recorded):
        for t, value, _, acquired in history:
            if (issue - 30 * DAY <= t <= issue and acquired <= issue and acquired <= recorded
                    and (t not in values or acquired > values[t][0])):
                values[t] = (acquired, value)

    # Current capture may prove availability of some time stamps. The rest
    # require actual observations in a prior archived snapshot.
    ingest(raw, issue)
    n = len(values)
    for encoded, recorded in db.execute(
            "SELECT state,recorded FROM baseline_snapshots b JOIN cycles USING(cycle,kind) "
            "JOIN points p ON b.point=p.id WHERE kind=? AND source=? AND site=? AND parameter=? "
            "AND recorded BETWEEN ? AND ? AND cycle<? ORDER BY recorded DESC LIMIT 4",
            (row["kind"], row["source"], row["site"], row["param"], issue - 3 * DAY, issue, issue)):
        state = json.loads(encoded)
        payload = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
        if (state["captured_at"] != recorded or state["origin"] > recorded
                or state["history_sha256"] != hashlib.sha256(payload).hexdigest()):
            raise ValueError("Bad earlier capture")
        ingest(json.loads(payload)["rows"], recorded)
    times = np.array(sorted(values), dtype=np.int64)
    measurements = np.array([values[t][1] for t in times])
    audit["rowsRecoveredFromEarlierSnapshots"] += len(values) - n
    audit["startsWithRecovery"] += int(len(values) > n)
    if len(times):
        audit["maxAgeRecoveredSeconds"] = max(audit["maxAgeRecoveredSeconds"], int(issue - times[-1]))
        assert times[-1] <= issue and all(values[t][0] <= issue for t in times)
    return times, measurements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bay_ledger", type=Path)
    parser.add_argument("first_predictions", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    frozen = {}
    for line in args.first_predictions.read_text().splitlines():
        row = json.loads(line)
        if row["param"] != "discharge" and row["region"] == BAY:
            frozen[location(row)] = row
    extra = fresh(args.bay_ledger)
    for mode, reference in (("capture", capture), ("vintage", vintage)):
        audit = Counter()
        p = args.destination / (mode + ".jsonl")
        with p.open("x") as f:
            for k, data in (("daily", frozen.copy()), ("all", extra.copy())):
                for row in cases(args.bay_ledger, data, audit, k == "all", reference):
                    # The capture control has no stricter nominal data columns.
                    if mode == "capture":
                        del row["forecast"]["nominal"]
                        del row["forecast"]["nominalHold"]
                    f.write(json.dumps(dict(row, selection=k), separators=(",", ":"), allow_nan=False)+"\n")
        print(mode, dict(audit), hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
