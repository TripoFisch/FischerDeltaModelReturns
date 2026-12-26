"""Log channel sections and velocities through the returning front."""

import sys
from unittest.mock import patch

import numpy as np
import rhine
from support import save

import returning


def sample(p, m):
    native = rhine.NATIVE
    rows = []
    pick = [0, 5, 13, 19, 22, 23, 25, 27, 29, 31, 33, 35, 44, 55, 58, 59, 70, 84]

    def build(cells, faces, *a, **kw):
        b = native(cells, faces, *a, **kw)
        ff = [next(i for i, f in enumerate(faces) if f[1] == k) for k in pick]

        class Record:
            def __getattr__(self, k):
                return getattr(b, k)

            def advance(self, *args):
                r = b.advance(*args)
                z = np.array(b.levels())[pick]
                sal = np.array(b.salinities())[pick] * 554
                q = np.array(b.flows())[ff]
                rows.append(np.column_stack((z[:, :3], sal, q)))
                return r

        return Record()

    with patch.object(rhine, "NATIVE", build):
        r = returning.run(p, m)
    vals = np.stack(rows)[288:]
    assert vals.shape == (1152, len(pick), 9)
    save(
        f"path_{m}_{p}",
        {
            "first": r["start"],
            "cells": pick,
            "fields": "surface z1 z2 chloride0 chloride1 chloride2 inflow0 inflow1 inflow2",
            "data": vals.round(4),
        },
    )


if __name__ == "__main__":
    sample(*sys.argv[1:])
