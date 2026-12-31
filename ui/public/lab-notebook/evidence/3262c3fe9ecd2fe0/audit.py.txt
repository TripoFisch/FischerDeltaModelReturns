"""Read-only private verification of forecasts, sources and scores."""
import gzip
import json
from pathlib import Path
import sys

import numpy as np

import analog
import depth
import second
import shape
import verify
from grid import HOUR, check, digest


def normalized(x):
    return json.loads(json.dumps(x, allow_nan=False))


def guardrails():
    check(analog.center(np.array([3., -2., 7.]), np.array([0., 0., 1.])) == 3.,
          "undefined freshwater scale")
    t = np.array([0, HOUR, 3*HOUR])
    y = np.arange(3, dtype=float)
    test = analog.bracket(t, y, np.array([-1, 1800, 2*HOUR, 3*HOUR, 4*HOUR]), HOUR)
    check(np.allclose(test, [np.nan, .5, np.nan, 2., np.nan], equal_nan=True), "time bounds")
    # A constant concentration has no tidal variation to curve.
    earlier = np.arange(-14*24, 0)*HOUR
    regular, _, curved, fallback = shape.response(earlier, np.ones(len(earlier)), 0, t)
    check(fallback and np.allclose(regular, 1.) and np.array_equal(regular, curved), "flat tide")


def audit(base, dest):
    guardrails()
    for header, name, create in (("issued", "analog", analog.forecasts),
                                 ("shape", "shaped", lambda root, data: shape.rows(root, dest, data))):
        path = dest/(name+".jsonl.gz")
        info = json.loads((dest/(header+".json")).read_bytes())
        check(info.pop("digest") == digest(path), "hash")
        del info["sealed"]
        report = {}
        count = 0
        with gzip.open(path) as stream:
            for original, expected in zip(create(base, report), stream, strict=True):
                check(normalized(original) == json.loads(expected), name+" reconstruction")
                count += 1
        check(normalized(report) == info, "history or geometry mismatch")
        print(name, count, "station series verified")
    for filename, rule in (("comparison", verify.verify), ("support", depth.study),
                           ("second", second.assess)):
        result = normalized(rule(base, dest))
        check(result == json.loads((dest/(filename+".json")).read_bytes()), filename)
        print(filename, "reproduced")


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:3]))
