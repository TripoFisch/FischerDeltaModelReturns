"""Retain native clocks only; no new solver outcomes are read or calculated."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    receipt = {"schema": 1, "clocks": {}}
    for folder in sorted(args.source.iterdir()):
        if not (folder / "native-trace.npz").is_file():
            continue
        with np.load(folder / "native-trace.npz") as trace, np.load(folder / "witness.npz") as witness:
            rows = trace["rows"]
            start = witness["time_s"][trace["exchange_index"]] + rows[:, 0]
            windows = [("early", 0., 12000.)]
            if folder.name == "coupled30":
                windows.append(("terminal", 89100., 89424.))
            for label, lower, upper in windows:
                selected = (start >= lower - 1e-7) & (start < upper - 1e-7)
                time, step = start[selected], rows[selected, 1]
                assert np.all(step > 0)
                assert abs(time[0] - lower) < 1e-7
                assert np.max(np.abs(time[1:] - time[:-1] - step[:-1])) < 1e-7
                assert abs(time[-1] + step[-1] - upper) < 1e-7
                name = folder.name + "-" + label
                target = args.output / (name + ".npz")
                np.savez_compressed(target, start_s=time, step_s=step)
                receipt["clocks"][name] = {
                    "file": target.name, "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                    "source_trace_sha256": hashlib.sha256((folder / "native-trace.npz").read_bytes()).hexdigest(),
                    "source_witness_sha256": hashlib.sha256((folder / "witness.npz").read_bytes()).hexdigest(),
                    "window_s": [lower, upper], "steps": len(step),
                    "semantics": "Unchanged accepted native steps; fresh linear state on this segment only.",
                }
    (args.output / "clocks.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
