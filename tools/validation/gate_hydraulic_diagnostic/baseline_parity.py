"""Same fixed short run under an unmodified baseline or diagnostic binary."""
import argparse
import json
from pathlib import Path
import numpy as np
from run import prior

p = argparse.ArgumentParser()
p.add_argument("declaration", type=Path)
p.add_argument("output", type=Path)
p.add_argument("--compare", type=Path)
args = p.parse_args()
case = json.loads(args.declaration.read_text())
coupled = prior.make(case)
trace = [prior.state(coupled, case["cell_lengths_m"])]
reports = []
while coupled.time_s < 600:
    dt = 30.
    reports.append(coupled.step(dt, prior.external_amounts(coupled, case, dt), start_s=coupled.time_s))
    trace.append(prior.state(coupled, case["cell_lengths_m"]))
arrays = {k: np.asarray([s[k] for s in trace]) for k in trace[0]}
for k in ("port_amounts", "external_amounts", "coupling_residual", "iterations", "substeps"):
    arrays[k] = np.asarray([s[k] for s in reports])
np.savez_compressed(args.output, **arrays)
if args.compare:
    old = np.load(args.compare)
    verdict = {k: bool(np.array_equal(v, old[k])) for k, v in arrays.items()}
    args.output.with_suffix(".json").write_text(json.dumps(verdict, indent=2) + "\n")
    if not all(verdict.values()):
        raise RuntimeError("unmodified/default diagnostic binary parity failed")
