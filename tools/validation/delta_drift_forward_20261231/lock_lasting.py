"""Make an additional prediction while retaining every number in the earlier archive."""

import argparse
import json
import os
import time
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
import seal_outlook
from early_context import lasting
from fdmr_runner import contest
from lock_drift import GEOMETRY, build
from seal_outlook import NOON, ORIGIN, PUB, SHA, STOP, H, blob, need, sha
from trust_delta import adapt

PRIOR = "eee759570d1a7a86b6bd7e863f5c9a0adc68c680ba10478712fa6e91a280da96"
HERE = Path(__file__).resolve().parent


def validate(rows, original):
    rebuilt = blob(
        {
            "issue": ORIGIN,
            "published": PUB,
            "after": NOON,
            "through": STOP,
            "rows": rows,
        }
    )
    need(
        sha(original) == PRIOR and original.read_bytes() == rebuilt,
        "earlier controls changed",
    )


def extend(db, geom, original):
    captures = []

    def collect(t, x, issue, h, model):
        # Preserve the entire pre-noon part of the issued trajectory internally
        # when evaluating the trajectory's persistence. Never score that part.
        result = adapt(t, x, issue, h, model)
        _, control, variants, diag = result
        if variants:
            curve = {"issued": model, **control, **variants}
            captures.append((h, curve, diag["combined"]))
        return result

    with patch.object(seal_outlook, "adapt", collect):
        rows, _, edition = seal_outlook.construct(db)
    validate(rows, original)
    need(len(rows) == len(captures) == 25, "lost control")
    offers = defaultdict(dict)
    elements = {}
    work = {}
    for row, (hours, curves, confidence) in zip(rows, captures, strict=True):
        site = row["site"]
        need(site not in work, "duplicate station")
        axis = np.rint(hours * H).astype(int) + ORIGIN
        need(row["targets"] == axis[axis > NOON].tolist(), "control times")
        need(
            all(
                np.array_equal(curves[k][axis > NOON], v)
                for k, v in row["forecasts"].items()
                if k != "DSM2"
            ),
            "capture order",
        )
        elements[ORIGIN, site] = geom["elements"][row["element"]]["id"]
        r = {"combined": confidence, "forecast": curves}
        work[site] = hours, r
        offers[ORIGIN, PUB, edition, row["param"], tuple(axis)][site] = r
    build(offers, elements, geom)
    report = []
    for row in rows:
        site = row["site"]
        hours, record = work[site]
        f = record["forecast"]
        series = row["forecasts"]
        future = ORIGIN + hours * H > NOON
        joint = np.asarray(f["joint"])
        full = lasting(hours, f["issued"], f["combined"], joint)
        need(np.isfinite(full).all() and np.min(full) >= 0, "invalid concentration")
        if row["param"] == "salinity" or len(record["donors"]) < 2:
            need(np.array_equal(full, f["combined"]), "changed unsupported station")
        series["lasting"] = full[future].tolist()
        series["joint"] = joint[future].tolist()
        report.append(
            {
                "site": site,
                "parameter": row["param"],
                "targets": len(series["lasting"]),
                "donors": len(record["donors"]),
                "changedFromJoint": int(
                    np.sum(np.abs(full[future] - joint[future]) > 1e-8)
                ),
                "changedFromCombined": int(
                    np.sum(np.abs(full[future] - f["combined"][future]) > 1e-8)
                ),
            }
        )
    return rows, report


def prepare(ledger, geometry, original, dest):
    need(PUB < int(time.time()) < NOON, "outside registration window")
    need(
        sha(ledger) == SHA and sha(geometry) == GEOMETRY and sha(original) == PRIOR,
        "incorrect inputs",
    )
    receipt = json.loads((seal_outlook.HERE / "lock.json").read_bytes())
    need(
        receipt["forecast"] == PRIOR and PUB < receipt["locked"] < NOON,
        "incorrect original lock",
    )
    with closing(contest._read_only(ledger)) as db:
        rows, report = extend(db, json.loads(geometry.read_bytes()), original)
    need(sha(ledger) == SHA and sha(original) == PRIOR, "inputs changed")
    dest.mkdir(mode=0o700)
    final = dest / "predictions.json"
    with final.open("xb") as f:
        f.write(
            blob(
                {
                    "issue": ORIGIN,
                    "published": PUB,
                    "after": NOON,
                    "through": STOP,
                    "rows": rows,
                }
            )
        )
        f.flush()
        os.fsync(f.fileno())
    final.chmod(0o400)
    stamp = int(time.time())
    need(receipt["locked"] < stamp < NOON, "missed deadline")
    seal = {
        "forecast": sha(final),
        "previous": PRIOR,
        "ledger": SHA,
        "geometry": GEOMETRY,
        "issue": ORIGIN,
        "published": PUB,
        "after": NOON,
        "through": STOP,
        "locked": stamp,
        "stations": report,
        "sources": {
            name: sha(HERE / name)
            for name in ("plan.md", "lock_lasting.py", "score_lasting.py")
        },
    }
    with (dest / "supplement.json").open("x", encoding="utf8") as f:
        json.dump(seal, f, sort_keys=True, indent=2)
        f.write("\n")
    print(seal["forecast"], stamp)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("ledger", "geometry", "original", "dest"):
        p.add_argument(arg, type=Path)
    opt = p.parse_args()
    prepare(opt.ledger, opt.geometry, opt.original, opt.dest)
