"""Retain raw layer interfaces and means at the scored station for diagnosing the gradient."""

import sys
from unittest.mock import patch

import rhine
from gates import read
from support import save

from residual import run


def record(p, m):
    sample = rhine.sample_p1_profile
    rows = []

    def watch(z, s, h, *args, **kw):
        y = sample(z, s, h, *args, **kw)
        if h == -7.0:
            rows.append([*z, *[554 * v for v in s], 554 * y])
        return y

    with patch.object(rhine, "sample_p1_profile", watch):
        run(p, m)
    ref = read("nl_" + m + "_" + p)
    assert [v[-1] for v in rows] == ref["trace"]["lower"]["model"], len(rows)
    save(
        f"column_{m}_{p}",
        {
            "start": ref["start"],
            "fields": "surface z1 z2 bed chloride0 chloride1 chloride2 sensor",
            "rows": rows,
        },
    )


if __name__ == "__main__":
    record(*sys.argv[1:3])
