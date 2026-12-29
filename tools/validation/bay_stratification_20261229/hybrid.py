"""Apply the signed rule to individual faces or to a one-way embedded profile."""

import ctypes
import json
import profile as stackmodel
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import ST, save


def run(k, info):
    from overturn import limited

    w = load(k)
    u, g, h, c = conditions(w)
    H = info["pressure_m"][2]
    solutions = {
        "split": local(u, g, h, c, "coupled"),
        "neutral": local(u, g, h, c, "neutral"),
    }
    for mode, label in [(1, "pp"), (2, "scalar"), (3, "faces"), (4, "opposite")]:
        for n in [12, 24]:
            if mode == 4 and n == 24:
                continue
            args = (n, 60, mode, 1)
            v, j, stats = stackmodel.sample(w, k, info, args)
            prefix = label + str(n)
            solutions[prefix] = (v, j, stats)
            speeds, salt, _ = stackmodel.stack(u, g, c, H, *args)
            if n == 12:
                rv, rs, _ = stackmodel.stack(-u, -g, c, H, *args)
                np.testing.assert_allclose(speeds, -rv, atol=1e-10)
                np.testing.assert_allclose(salt, rs, atol=1e-6)
            if mode > 2:
                continue
            half = salt[:, : n // 2].mean(1) - salt[:, n // 2 :].mean(1)
            lag = np.r_[0.0, np.nan_to_num(half[:-1])]
            for geometry, z, field, sign in [
                ("lag", float(w["h"]), lag, 1),
                ("full", H, lag, 1),
                ("now", H, half, 1),
                ("reverse", H, lag, -1),
            ]:
                if n == 24 and geometry in ("now", "reverse"):
                    continue
                x = limited(w["clock"], u, g, z, field, sign)
                solutions[prefix + "_" + geometry] = (x, j, stats)
    return score(w, solutions)


if __name__ == "__main__":
    # The new object implements exactly the previous interface and two new modes.
    lib = ctypes.CDLL(str(ST / "faces.so"))
    lib.column.argtypes = stackmodel.run.argtypes
    lib.column.restype = ctypes.c_int
    stackmodel.run = lib.column
    data = json.loads(Path("section.json").read_text())
    save(
        "hybrid",
        {
            "cases": {
                k: run(k, r)
                for k, r in data["profiles"].items()
                if not r.get("missing")
            }
        },
    )
