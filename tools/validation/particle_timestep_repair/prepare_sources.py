"""Separate approved shoreline/storage interventions from the frozen baseline."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil

from run import sha, tree, write

FILES = {"geometry.rs": "crates/fdmr-compute/src/mesh/geometry.rs",
         "mod.rs": "crates/fdmr-compute/src/mesh/mod.rs",
         "parcel.rs": "crates/fdmr-math/src/parcel.rs",
         "tidal_storage.rs": "crates/fdmr-math/src/tidal_storage.rs"}
BRANCHES = {"repair": tuple(FILES), "shoreline_only": ("geometry.rs", "mod.rs"),
            "storage_only": ("parcel.rs", "tidal_storage.rs")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--patches", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    before = tree(args.baseline)
    args.out.mkdir(parents=True, exist_ok=False)
    receipt = {"baseline": str(args.baseline.resolve()), "baseline_source_sha256": before,
               "patches": {k: sha(args.patches/k) for k in FILES}, "sources": {}}
    for branch, names in BRANCHES.items():
        destination = args.out/branch
        shutil.copytree(args.baseline, destination)
        for name in names:
            shutil.copy2(args.patches/name, destination/FILES[name])
        after = tree(destination)
        changes = [key for key in after if after[key] != before[key]]
        if set(changes) != {FILES[name] for name in names}:
            raise ValueError("Declared native source changes differ")
        receipt["sources"][branch] = {"source": str(destination.resolve()), "changed_files": changes, "files_sha256": after}
    write(args.out/"receipt.json", receipt)
    print(json.dumps({"sources": list(BRANCHES), "receipt_sha256": sha(args.out/"receipt.json")}), flush=True)


if __name__ == "__main__":
    main()
