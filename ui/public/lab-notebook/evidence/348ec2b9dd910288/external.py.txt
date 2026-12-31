"""Check the unchanged failed-fit matrix on an independent, fixed exterior grid."""
from pathlib import Path
import json
import sys
import numpy as np

from fit_plates import FIT, CHECK, planes, point


def independent(folder):
    fig,photo = planes(folder)
    prior = json.loads((folder/"locations.json").read_bytes())
    assert not prior["passed"]
    matrix = np.array(prior["matrix"])
    records = []
    for x in (330,430,1130):
        for y in range(90,1491,100):
            if x>1040 and y>=1190:
                continue
            if min(max(abs(x-u),abs(y-v)) for u,v in (*FIT.values(),*CHECK.values())) <= 92:
                continue
            outcome,score = point(fig,photo,(x,y))
            residual = float(np.linalg.norm(outcome-[x,y,1.]@matrix)*5.)
            records.append(dict(x=x,y=y,matched=outcome,correlation=score,supported=score>=.6,
                                error_m=residual))
    supported = [r for r in records if r["supported"]]
    if not supported:
        return dict(records=records,passed=False)
    both = {r["x"]>1040 for r in supported}
    span = {r["y"]>1006 for r in supported}
    quantiles = np.quantile([r["error_m"] for r in supported],[.5,.9])
    ok = len(supported)>=6 and len(both)==len(span)==2 and quantiles[0]<=10 and quantiles[1]<=25
    return dict(records=records,passed=bool(ok),n=len(supported),both=len(both)==2,
                sides=len(span)==2,median_m=float(quantiles[0]),p90_m=float(quantiles[1]))


if __name__=="__main__":
    result = independent(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
