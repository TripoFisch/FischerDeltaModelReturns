"""Preserve the failing negative extrapolation and enforce zero below all saddles."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

import overspill
import saddles
from original import GRIDS, THRESHOLD, H, frozen, mesh, physical, read

Original = saddles.Overfall


class DryLimit(Original):
    def evaluate(self, z):
        return super().evaluate(np.maximum(z, mesh.LEV[0]))


def audit():
    lock = frozen("drylimit")
    assert frozen("spill")
    assert not Path("below.json").exists()
    bed = saddles.paths.surveyed_bed()
    assigned = mesh.owners(bed, THRESHOLD)
    summary = {}
    for dx in GRIDS:
        pairs, counts, _report = saddles.gather(
            bed, saddles.paths.label_owners(dx, assigned), assigned[1]
        )
        n = len(physical(dx).grid.storage)
        a = Original(pairs, counts, n)
        b = DryLimit(pairs, counts, n)
        base = mesh.LEV[np.argmax(counts > 0, axis=1)]
        q = abs(a.evaluate(base - 0.0001))
        error = q >= 1.0e-10
        assert np.any(error) and np.all(base[error] == -3)
        assert abs(b.evaluate(base - 0.0001)).max() < 1.0e-10
        for h in mesh.LEV:
            x = np.full_like(q, h)
            assert np.array_equal(a.evaluate(x), b.evaluate(x))
        summary[dx] = {
            "input": "0.1 mm below contact saddle",
            "pairs": len(q),
            "failed": int(error.sum()),
            "maximum_before_m3s": q.max(),
            "saddles_m": np.unique(base[error]).tolist(),
            "maximum_after_m3s": max(abs(b.evaluate(base - 0.0001))),
            "in_range_points": 61 * len(q),
        }
    H.save("below", {"lock": lock, "grids": summary})
    print(summary, flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        assert arg in ("prepare", "run")
        lock = frozen("drylimit")
        if arg == "prepare":
            audit()
            with patch.object(saddles, "Overfall", DryLimit):
                saddles.prepare()
        else:
            assert read("below.json")["lock"] == lock
            with patch.object(saddles, "Overfall", DryLimit):
                overspill.run()
