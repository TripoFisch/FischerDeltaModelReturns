"""Supplement. Keep a bank trace separate from an open water edge profile."""

import argparse
from pathlib import Path

import cell_trial

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for arg in ("source", "changed", "output"):
        ap.add_argument(arg, type=Path)
    opts = ap.parse_args()
    cell_trial.save(
        opts.output, cell_trial.main(opts.source, opts.changed, 336, cases=("delivered", "hybrid"))
    )
