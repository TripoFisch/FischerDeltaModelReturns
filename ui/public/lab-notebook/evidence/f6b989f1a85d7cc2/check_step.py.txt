"""Separate completion from a failed nonlinear step without scoring partial periods."""
import json
from pathlib import Path
import sys
from generate_heads import BRANCHES, SHAPES, PIN, water, get, DATES, digest, SITES
from heads import advance, angles, OPTIONS
import numpy as np


def check():
    assert digest(SHAPES)==PIN
    geometry = json.loads(SHAPES.read_bytes())
    results = {}
    for day,label in DATES.items():
        net, _, _ = get(day)
        branches,q,area = water(day, net)
        picks = np.array([list(net["codes"]).index(c) for c in SITES.values()])
        results[label] = {}
        for mode in OPTIONS:
            direction = angles(geometry,BRANCHES,mode)
            try:
                _,checks = advance(net,q,picks,branches,area,direction,mode)
                info = dict(status="solved", max_iteration=checks["max_iteration"])
            except RuntimeError as exc:
                i,m,err = exc.args[0]
                assert m==mode
                info = dict(status="stopped", step=i, residual_m=float(err))
            print(label,mode,info,flush=True)
            results[label][mode]=info
    return results


if __name__=="__main__":
    with Path(sys.argv[1]).open("x") as stream:
        json.dump(check(),stream,indent=2,allow_nan=False)
        stream.write("\n")
