"""Compact execution records and prediction-array identities, grouped by study."""

from pathlib import Path
import numpy as np
import json, os, sys, hashlib
from sherman import HERE, SCR, save


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def execute(label, arms):
    data = {}
    for c in os.environ["CASES"].split():
        d = data[c] = {}
        for a in arms:
            trial = c + "-" + a
            records = {}
            # Some traces are needed only for local verification.
            for kind in (
                "hydro",
                "checks",
                "law",
                "match",
                "inventory",
                "timing",
                "resolution",
                "runtime",
                "reversal",
                "timed",
                "trial",
            ):
                file = HERE / (trial + "-" + kind + ".json")
                if file.is_file():
                    records[kind] = json.loads(file.read_text())
            pred = SCR / (trial + ".npz")
            assert records and pred.exists(), trial
            with np.load(pred) as view:
                records["arrays"] = {
                    k: dict(
                        shape=view[k].shape,
                        dtype=str(view[k].dtype),
                        sha256=hashlib.sha256(view[k].tobytes()).hexdigest(),
                    )
                    for k in view
                }
            water = SCR / (trial + "-water.npz")
            if water.exists():
                with np.load(water) as view:
                    records["water"] = {
                        k: dict(
                            shape=view[k].shape,
                            dtype=str(view[k].dtype),
                            sha256=hashlib.sha256(view[k].tobytes()).hexdigest(),
                        )
                        for k in view
                    }
            d[a] = records
    save(label + "-receipts.json", data)


if __name__ == "__main__":
    execute(sys.argv[1], sys.argv[2:])
