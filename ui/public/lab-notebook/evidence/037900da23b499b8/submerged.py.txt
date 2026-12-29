"""Lower only the permanently wet cutoff using the exact archived volume algorithm."""

from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

import numpy as np

import peaks
from decisions import evaluate, guard
from original import BASE, GRIDS, PERIODS, WORK, H, accelerated, digest, frozen, mesh
from paths import surveyed_bed

LEVEL = 2.5
TRIAL = "submerged"
FAILED = (AssertionError, ValueError, RuntimeError, ArithmeticError)


def scenario(dx):
    with patch.object(mesh, "ROOT", WORK):
        path = mesh.pathname(dx, LEVEL)
        assert not path.exists() and path.parent == WORK
        z = surveyed_bed()
        with chdir(BASE):
            meta = mesh.prepare(z, mesh.owners(z, LEVEL), dx, LEVEL)
        fld = mesh.load(dx, LEVEL)
        with np.load(path) as arrays:
            core = arrays["core"]
        meta["sha256"] = digest(path)
    meta["equal_storage"] = guard(fld)
    H.save(f"{TRIAL}-setup-{dx}", meta)
    return fld, core


def main():
    identity = frozen("submerged")
    for dx in GRIDS:
        try:
            fields, core = scenario(dx)
            method = accelerated.Iteration(fields, 300)
            setup = None
        except FAILED as error:
            setup = {
                "failure": type(error).__name__,
                "context": "preparation",
                "reason": str(error)[:300],
            }
        for period in PERIODS:
            key = f"{TRIAL}-{period}-{dx}"
            assert not Path(key + ".json").exists()
            if setup is not None:
                result = dict(setup)
            else:
                try:
                    with (
                        patch.object(peaks, "old_profile", return_value=core),
                        patch.object(peaks, "THRESHOLD", LEVEL),
                    ):
                        _, result = peaks.solve(method, key, period, 300)
                    assert result["hydraulics"]["cut"] == LEVEL
                except FAILED as error:
                    result = {
                        "failure": type(error).__name__,
                        "reason": str(error)[:300],
                        "context": "time integration",
                    }
            H.save(key, {"identity": identity, **result})
            panel = result.get("probes", {}).get("scored", {})
            print(
                key,
                result.get("mean_rmse", result.get("reason")),
                panel.get("peak_ms"),
                panel.get("max_reference_froude"),
                flush=True,
            )
    evaluate(TRIAL)


if __name__ == "__main__":
    main()
