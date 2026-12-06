"""Bind independent optimizer/physical-field verification to the actual free map."""

import argparse
import json
from pathlib import Path

from scipy import sparse

from tools.validation.coastal_join_cubic.method import Constrained
from tools.validation.coastal_join_cubic.model import Inputs
from tools.validation.coastal_join_cubic.probe import sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    target = args.output / "free-map.npz"
    if target.exists():
        raise FileExistsError(target)
    inputs = Inputs(args.root)
    controller = Constrained(inputs, json.loads(args.plan.read_text()))
    sparse.save_npz(target, controller.free)
    write(
        args.output / "free-map-receipt.json",
        {
            "path": target.name,
            "sha256": sha(target),
            "shape": list(controller.free.shape),
            "nonzeros": controller.free.nnz,
            "input_sha256": sha(inputs.path),
            "plan_sha256": sha(args.plan),
            "source_sha256": sha(__file__),
            "interpretation": "The same fixed geometry/reference-depth free map used by the actual archived constrained construction. This is representation metadata, not a new solve.",
        },
    )


if __name__ == "__main__":
    main()
