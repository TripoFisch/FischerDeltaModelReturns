"""Check the signed convention on observations alone before any error score."""
import json
from pathlib import Path
import sys
import numpy as np
import get_inflow
from get_downstream import SITES, parse
from meter_audit import times
from get_meter import sha, DATES
from gate_check import write


def coverage(mask):
    return bool(mask.sum()>=1008 and mask[:672].sum()>=504 and mask[672:].sum()>=504)


def power(folder):
    for label in DATES:
        t = times(label)
        obs,info = parse(json.loads((folder/(label+".json")).read_bytes()),t)
        for s in SITES:
            upstream = "MIR" if s=="RYF" else s
            z = obs[upstream,1]-obs["RYF",1]
            q,v = obs[s,20],obs[s,21]
            valid = np.isfinite(z+q+v)
            strong = valid & (abs(q)>5.) & (abs(v)>.05)
            disagree = int((strong & (q*v<0)).sum())
            m = np.mean((q[valid]-q[valid].mean())*(z[valid]-z[valid].mean()))
            yield dict(start=label,station=s,n=int(valid.sum()),enough=coverage(valid),strong=int(strong.sum()),
                       contradictions=disagree,mean_product=float(m),consistent=bool(m>0 and not disagree and strong.any()))


def main(folder,out):
    previous = get_inflow.STATIONS
    try:
        get_inflow.STATIONS = SITES
        files = {f:dict(url=url,sha256=sha(folder/f)) for f,url in get_inflow.sources()}
    finally:
        get_inflow.STATIONS = previous
    rows = list(power(folder))
    allowed = {}
    for s in SITES:
        cases = [r["consistent"] for r in rows if r["station"]==s and r["enough"]]
        allowed[s] = len(cases)>=2 and all(cases)
    write(out/"signs.csv",rows)
    (out/"signs.json").write_text(json.dumps(dict(pages=files,signed_comparison=allowed),indent=2)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
