"""Calculate the response to boundary observations without running the solver."""

import sys
from unittest.mock import patch

import rhine
from support import save

from transition import OLD, response, run


class Complete(Exception):
    pass


def scan(p, methods):
    original = rhine.forcing
    out = {}

    def observe(p, t):
        h, *_ = original(p, t)
        out["spin"] = float(h[4][:288].mean())
        for m in methods:
            s, l = response(h, m)
            out[m] = [
                round(float(s.min()), 3),
                round(float(l.min()), 2),
                round(float(l.mean()), 2),
                int((l < 440).sum()),
            ]
        raise Complete()

    with patch.object(rhine, "forcing", observe):
        try:
            run(p, "current")
        except Complete:
            return out
    raise AssertionError(p)


if __name__ == "__main__":
    data = {p: scan(p, sys.argv[1:]) for p in OLD["nl"]}
    save("exposure", data)
