"""Branched passive concentration replay on trusted Sturgeon histories."""
from dataclasses import replace
from pathlib import Path
import hashlib, json, os, sys, time
import numpy as np

import replay_tide as rt
from coupled import history
from warm import qd
import csv

HERE = Path.cwd()
CASES="nov02 oct03 nov19 sep03 oct18 aug19".split()
NAMES="sac vernalis drains incoming ocean remainder".split()
BANDS=dict(whole=(0,336),day1=(0,24),early=(0,120),late=(168,336),day14=(312,336))


def sha(x):
    return hashlib.sha256(x).hexdigest()


def group(name):
    if name in ("sac","vernalis"):return name
    if name.startswith("dicu_drain_"):return "drains"
    return "remainder"


def direct(case):
    assert case in CASES
    st,_=history(case)
    w,src,g,i,last,_,clock,given,held=st[:9]
    with open(Path(os.environ["BAY"])/"station-clocks.csv") as f:
        meters=[x for x in csv.DictReader(f) if x["case"]==case]
    assert len(meters)==43
    obs=[rt.sample_in_arm(g,(given+held)[int(x["slot"])]) for x in meters]
    codes=[x["site"] for x in meters]
    assert g.channel_ids[obs[codes.index("OBI")][1]]==106
    assert g.channel_ids[obs[codes.index("MDM")][1]]==144
    assert g.channel_ids[obs[codes.index("SRH")][1]]==417
    return st, obs, codes


def tag(c, names):
    st,obs,codes=direct(c)
    w,src,g,i,last,_,clock=st[:7]
    for name in names:
        before=time.monotonic()
        one=np.ones(last+1)
        zero=np.zeros_like(one)
        bc={k:one if name in ("ocean","incoming") else zero for k in src.boundary}
        dye={k:one if name=="incoming" or group(k)==name else zero for k in g.qext_names}
        source=replace(src,conc=dye,boundary=bc)
        rr,y,tr,bud=qd.run(w,source,g,i,last,obs,every=3)
        h=(clock[rr]-clock[i])/3600
        assert np.isfinite(y).all() and max(h)<=336 and min(h)>=0
        residual=abs(bud["unaccounted"])/max(1.,bud["in"])
        record=dict(case=c,tag=name,minimum=y.min(),maximum=y.max(),rows=len(rr),budget=bud,
                    relative=residual,issue=clock[i],end=clock[last],times=sha(clock[rr].tobytes()),
                    output=sha(y.tobytes()),channels=[g.channel_ids[o[1]] for o in obs],
                    columns=codes,registered=sum(v is one for v in dye.values()),scores={})
        for band,(a,d) in BANDS.items():
            mask=(h>a)&(h<=d)
            record["scores"][band]=dict(readings=int(mask.sum()),mean=y[mask].mean(0).tolist())
        print(c,name,round(time.monotonic()-before,2),round(residual,10),y.min(),y.max(),flush=True)
        (HERE/(c+"-"+name+".json")).write_text(json.dumps(record,allow_nan=False,default=lambda x:x.item(),separators=(",",":"))+"\n")
        np.savez_compressed(HERE/(c+"-"+name+".npz"),y=y,h=h)


if __name__=="__main__":
    for c in sys.argv[2:]:
        tag(c,sys.argv[1].split(","))
