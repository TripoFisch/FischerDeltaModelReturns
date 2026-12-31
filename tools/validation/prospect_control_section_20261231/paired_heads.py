"""Record the predeclared paired heads during the corrected numerical check."""
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np

from control import DAYS, CASES
import precision


def simulate(base,ver,out,d,mode):
    if mode not in ("crest","fine","very_fine"):
        return precision.simulate(base,ver,out,d,mode)
    assert d in DAYS
    path = out/(d+"-"+mode+"-heads.npz")
    assert not path.exists()
    original = precision.inspect
    saved = {}

    def inspect(net,run,p,e,z,sizes,w,ticks,day,geometry):
        details = original(net,run,p,e,z,sizes,w,ticks,day,geometry)
        assert d==day and geometry=="crest"
        span = ticks[1:]>CASES[day]["issue"]
        assert ticks[-1]==CASES[day]["last"] and span.sum()==details["overflow"]["steps"]
        pos = sum(t+1 for t in sizes[:-2])
        saved.update(t=ticks[1:][span],river=z[span,net.node_ids.index(307)],wetland=e[span,pos])
        return details

    with patch.object(precision,"inspect",inspect):
        precision.simulate(base,ver,out,d,mode)
    if saved:
        with path.open("xb") as f:
            np.savez(f,**saved)
        stamp = hashlib.sha256(path.read_bytes()).hexdigest()
        with path.with_suffix(".sha256").open("x") as f:
            f.write(stamp+"\n")
    else:
        record = json.loads((out/(d+"-"+mode+".json")).read_bytes())
        assert not record["solver"]


if __name__=="__main__":
    for k in sys.argv[4:]:
        simulate(*(Path(p) for p in sys.argv[1:4]),*k.split(":"))
