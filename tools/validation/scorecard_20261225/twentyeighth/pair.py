"""Pair new columns to exactly the same issued times, measurements and DSM2 runs."""
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np

from trials import ARMS
from fdmr_plugins.salinity import from_conductance

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "twentyseventh"
GROUPS = ("first02", "first20", "late02", "late20", "gap", "evening")


def ensemble(arrays, ids, out=ROOT, prefix=""):
    """arrays[(group, arm)] is a day-indexed archive from run_trials."""
    arms = sorted({name for _, name in arrays})
    prior = json.loads((PREVIOUS / "inventory.json").read_bytes())
    history = gzip.decompress((PREVIOUS / "matched.csv.gz").read_bytes())
    assert hashlib.sha256(history).hexdigest() == prior["matched_csv_sha256"]
    inventory = {"previous": prior["matched_csv_sha256"], "cutoff": prior["cutoff"]}
    for group in GROUPS:
        if (group, arms[0]) not in arrays:
            continue
        case = inventory[group] = {"water_sha256": prior[group]["water_sha256"]}
        for arm in arms:
            values = arrays[group, arm]
            case[arm] = json.loads(str(values["audit"]))
            for day, row in case[arm].items():
                baseline = prior[group]["marsh"][day]
                assert row["before"] == baseline["before"]
                assert 23 <= len(values[day]) <= 120
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["start", "station", "channel", "issue", "published", "lead", "reading",
                "observed", "dsm2", "current", *arms, "last"])
    for row in csv.DictReader(history.decode().splitlines()):
        day = datetime.fromtimestamp(int(row["issue"]), timezone.utc).day
        group = row["start"]
        if group in ("first", "late"):
            group += "02" if day < 15 else "20"
        if group not in inventory:
            continue
        i = ids[int(row["channel"])]
        h = int(row["lead"])
        vals = np.array([arrays[group, arm][str(day)][h-1, i] for arm in arms])
        if row["station"] in ("FFFC1", "RYEC1"):
            vals = from_conductance(vals)
        assert np.isfinite(vals).all() and vals.min() > 0
        w.writerow([row[k] for k in ("start", "station", "channel", "issue", "published",
                                     "lead", "reading", "observed", "dsm2", "marsh")] + list(vals) + [row["last"]])
    contents = buf.getvalue().encode()
    inventory["matched_csv_sha256"] = hashlib.sha256(contents).hexdigest()
    (out / (prefix+"matched.csv.gz")).write_bytes(gzip.compress(contents, mtime=0))
    (out / (prefix+"inventory.json")).write_text(json.dumps(inventory, indent=1)+"\n", encoding="utf-8")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dec02", type=Path)
    parser.add_argument("dec20", type=Path)
    args = parser.parse_args()
    with np.load(args.dec02 / "base.npz") as early, np.load(args.dec20 / "base.npz") as late:
        np.testing.assert_equal(early["ids"], late["ids"])
        indices = {int(v): i for i, v in enumerate(early["ids"])}
    fields = {}
    for group in GROUPS:
        work = args.dec02 if group.endswith("02") else args.dec20
        for arm in ARMS:
            with np.load(work / f"{group}{arm}.npz") as trial:
                fields[group, arm] = dict(trial)
    ensemble(fields, indices)
    pulse = {}
    for suffix, work in (("02", args.dec02), ("20", args.dec20)):
        group = "first"+suffix
        with np.load(work / f"{group}pulse.npz") as trial:
            pulse[group, "pulse"] = dict(trial)
    ensemble(pulse, indices, prefix="pulse-")
