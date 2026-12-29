"""Measure only the order of elimination on the dynamic pressure block."""

from unittest.mock import patch

import numpy as np
from pcg_step import TrialPressure
from scipy.sparse import linalg

import shoals
from subframe_data import save, write_private

MODES = ("symmetric", "column", "positive")


class Order(TrialPressure):
    def __init__(self, z, sea, kind):
        super().__init__(z, sea)
        self.diagnostics = []
        self.kind = kind

    def solve(self, depth, join, inflow):
        if depth.min() >= 0.1:
            return super().solve(depth, join, inflow)
        direct = linalg.spsolve

        def factor(matrix, rhs):
            record = {
                "minimum": float(depth.min()),
                "it": 0,
                "matrix_nnz": int(matrix.nnz),
            }
            self.diagnostics.append(record)
            mode = "MMD_ATA" if self.kind == "column" else "MMD_AT_PLUS_A"
            threshold = 0.0 if self.kind == "positive" else 1.0
            try:
                # The retained block is a sum of nonnegative element energies
                # anchored at the sea in each active connected component.
                factors = linalg.splu(
                    matrix, permc_spec=mode, diag_pivot_thresh=threshold
                )
                y = factors.solve(rhs)
                record["stored_nnz"] = int(factors.L.nnz + factors.U.nnz)
                residual = float(
                    np.linalg.norm(matrix @ y - rhs) / max(np.linalg.norm(rhs), 1.0e-12)
                )
                if np.isfinite(residual):
                    record["trial_residual"] = residual
                    if residual <= 1.0e-7:
                        self.worst = max(self.worst, residual)
                        return y
                record["fallback"] = "residual"
            except (RuntimeError, ArithmeticError):
                record["fallback"] = "factor"
            return direct(matrix, rhs)

        with patch.object(linalg, "spsolve", factor):
            return super().solve(depth, join, inflow)


def run():
    def store(name, samples):
        return write_private(name.replace("shoals-", "ordering-"), samples)

    # Patch only this process, inside the paired numerical experiment.
    with (
        patch.object(shoals, "TidePatch", Order),
        patch.object(shoals, "PATCHES", MODES),
        patch.object(shoals, "write_private", store),
    ):
        part = shoals.compare("original", ("direct", *MODES), shallow=True)
        answers = {"shallow": part}
        for kind, v in part["details"].items():
            assert len(v) == part["rows"]
            print(
                kind,
                len(v),
                sum(o["matrix_nnz"] for o in v),
                sum(o.get("stored_nnz", 0) for o in v),
                sum("fallback" in o for o in v),
                flush=True,
            )
        if part["best"]:
            methods = ("direct", "wet", part["best"])
            answers["original"] = shoals.compare("original", methods)
            if answers["original"]["pass"]:
                for tag in ("sleeve", "full"):
                    answers[tag] = shoals.compare(tag, methods, 1)
        return answers


if __name__ == "__main__":
    save("ordering", run())
