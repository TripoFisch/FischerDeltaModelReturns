"""Exercise invalid-first/valid-retry loading through an actual Python binding."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--expect-recovery", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location("fdmr_py", args.library)
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    for n in (3, 4):
        native.write_field_file(str(args.output / f"nodes{n}.fdf"), "test", 2, n, 1, 2, 0, 60,
                                [(name, "test", False, [0.0] * (2 * n)) for name in ("u", "v", "level")])
    tracer = native.MeshParcels([0.0, 100.0, 0.0], [0.0, 0.0, 100.0], [10.0] * 3, [0, 1, 2], [], [], [], 0.0, 1, 0.0)
    errors = []
    try:
        tracer.load_day(str(args.output / "nodes4.fdf"))
    except ValueError as error:
        errors.append(str(error))
    else:
        raise AssertionError("malformed first day was accepted")
    recovered = True
    try:
        tracer.load_day(str(args.output / "nodes3.fdf"))
    except ValueError as error:
        recovered = False
        errors.append(str(error))
    result = {"malformed_day_rejected": True, "valid_retry_succeeds": recovered, "errors": errors,
              "library_sha256": hashlib.sha256(args.library.read_bytes()).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (args.output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
    assert recovered == args.expect_recovery


if __name__ == "__main__":
    main()
