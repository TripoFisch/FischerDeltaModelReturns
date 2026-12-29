"""Resumable guest-only steps for the two 200 m surfaces and the mesh check."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from accelerated import run
from harness import ROOT, development, save
from qualification import STEPS, candidates, order, refinement
from trials import CASES_DEV, evaluate, retain

SPECS = {"coast": (200, 3), "depth": (200, 4), "tight": (100, 3)}
GATES = ("current", "geometry", "effective")
TARGET = ROOT / "snapshots"
DIGEST = sha256(
    b"".join(
        Path(f).read_bytes()
        for f in [
            "pressure.py",
            "timed.py",
            "accelerated.py",
            "coastmesh.py",
            "chunks.py",
        ]
    )
).hexdigest()


def unit(name, gate, period, step):
    assert name in SPECS and gate in GATES and step in STEPS and period in CASES_DEV
    key = f"{name}-{period}-{step}-{gate}"
    file = TARGET / f"{key}.json"
    label = "coast" if name == "tight" else name
    if file.exists():
        previous = json.loads(file.read_bytes())
        assert previous["digest"] == DIGEST
        return previous["row"]
    series = development(period)
    try:
        sim = run(period, series, step, gate, SPECS[name])
        row = evaluate(period, series, sim, step, gate)
        retain(f"{key}-{label}", sim)
    except (RuntimeError, ValueError, AssertionError) as err:
        row = {"failure": str(err), "error_type": type(err).__name__}
    doc = {"digest": DIGEST, "key": key, "row": row}
    file.write_text(json.dumps(doc, allow_nan=False, default=lambda x: x.item()) + "\n")
    if "decision" in row:
        print(
            key,
            round(row["mean_rmse"]["paired"], 4),
            row["decision"]["passes"],
            row["hydraulics"]["largest_volume_iteration_count"],
            flush=True,
        )
    else:
        print(key, row, flush=True)
    return row


def combine(name, gates):
    assert name in SPECS and gates
    root = name if name != "tight" else "tight" + gates[0]
    label = name if name != "tight" else "coast"
    checks = {}
    for period in CASES_DEV:
        for step in STEPS:
            report = {}
            for gate in gates:
                key = f"{name}-{period}-{step}-{gate}"
                path = TARGET / f"{key}.json"
                doc = json.loads(path.read_bytes())
                assert doc["digest"] == DIGEST and doc["key"] == key
                report[f"{label}_{gate}"] = doc["row"]
            out = f"{root}-{period}-{step}"
            save(out, report)
            checks[out] = {k: row.get("decision", row) for k, row in report.items()}
    save(root + "-ranking", checks)
    if name != "tight":
        print("eligible", [r["name"] for r in order(candidates((root,)))])
    else:
        [chosen] = [
            r for r in order(candidates(("coast",))) if r["name"] == "coast_" + gates[0]
        ]
        test = refinement(chosen, root, chosen["name"])
        print("confirmation", test["full_series_pass"], test["failures"])


if __name__ == "__main__":
    TARGET.mkdir(exist_ok=True)
    procedure = sys.argv[1]
    name = sys.argv[2]
    if procedure == "join":
        combine(name, tuple(sys.argv[3:]) or GATES)
    elif procedure == "run":
        gate = sys.argv[3]
        periods = tuple(sys.argv[4:]) or CASES_DEV
        for period in periods:
            for step in STEPS:
                unit(name, gate, period, step)
    else:
        raise ValueError(procedure)
