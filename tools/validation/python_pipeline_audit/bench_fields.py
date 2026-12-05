"""Synthetic published-field reader benchmark; run each source in a fresh process.

This isolates Python assembly after a native decoder returns Python lists. It
does not benchmark FDF I/O, model physics, or the complete production cycle.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import sys
import tempfile
import time
from types import SimpleNamespace

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("reader_benchmark", args.source)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    days, steps, columns = 12, 144, 16_000
    selection = [15_999, 5, 8000]

    def decode(path):
        day = int(Path(path).stem)
        values = (np.arange(steps * columns, dtype=float).reshape(steps, columns) + day * 10).ravel()
        return "r", 1, columns, 1, steps, day * 86_400, 600, [
            ("level", "m", values.tolist()), ("flow", "m3/s", (values + 1).tolist())]

    sys.modules["fdmr_py"] = SimpleNamespace(read_field_file=decode)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "r").mkdir()
        labels = [str(i) for i in range(days)]
        for label in labels:
            (root / "r" / f"{label}.fdf").touch()
        start = time.perf_counter()
        t0, dt, out = reader.read_days(root, "r", labels, ["level", "flow"], columns=selection)
        elapsed = time.perf_counter() - start
    assert (t0, dt) == (0, 600)
    reference = np.vstack([np.arange(steps)[:, None] * columns + np.array(selection)[None] + day * 10
                           for day in range(days)])
    for name, increment in [("level", 0), ("flow", 1)]:
        np.testing.assert_array_equal(out[name], reference + increment)
    print(json.dumps({"source_sha256": hashlib.sha256(args.source.read_bytes()).hexdigest(),
                      "shape": {"days": days, "steps_per_day": steps, "columns": columns,
                                "fields": 2, "selected_columns": selection},
                      "wall_seconds": elapsed, "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      "exact_reference_match": True,
                      "output_sha256": {name: hashlib.sha256(values.tobytes()).hexdigest() for name, values in out.items()}},
                     indent=2))


if __name__ == "__main__":
    main()
