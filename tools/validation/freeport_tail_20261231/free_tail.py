"""Decompose week-two error at the final unchanging input in a development replay."""
from pathlib import Path
import json
import sys

import numpy as np

from common_grade import obs
from common_water import STATIONS
from grade_free import rms
from grade_projection import load
from grade_sections import rows
from gate_check import write
from risk_flow import saved
from route_replay import CASES,DAYS,INPUT,OPTIONS,RISK,read,digest

HERE = Path(__file__).resolve().parent
TAIL = HERE.parent/"freeport_origin_20261231"/"tail.json"
ROUTED = HERE.parent/"freeport_routing_20261231"
MAP = HERE.parent/"steamboat_projection_20261231"
SITES = ("FPT","SUT","SSS","SDC")
MEMBERS = ("base","dsm")


def screens():
    known = list(rows(RISK/"starts.csv"))
    fixed = {(r["start"],r["station"],r["method"],r["period"]):r for r in known if
             r["field"]=="discharge" and r["station"] in SITES and r["method"] in MEMBERS and
             r["location"]=="USBR"}
    if read(ROUTED/"receipt.json")["eligible"]:
        for r in rows(ROUTED/"starts.csv"):
            if (r["field"]=="discharge" and r["station"] in SITES and r["method"] in OPTIONS
                    and r["location"]=="USBR"):
                fixed[r["start"],r["station"],r["method"],r["period"]] = r
    return fixed


def load_prior(d,history,historic,trial):
    t,values = load(history,d)
    archived = read(INPUT/"receipt.json")["inputs"][d]
    assert archived["digest"]==digest(historic/(d+".npz"))
    mapped = read(MAP/"receipt.json")["locks"][d]["records"]
    with np.load(historic/(d+".npz"),allow_pickle=False) as raw:
        np.testing.assert_array_equal(t,raw["t"])
        ix = np.searchsorted(raw["clock"],t)
        np.testing.assert_array_equal(t,raw["clock"][ix])
        original = raw["raw"][ix+1]
        source = {m:raw[m+"_boundary"][ix] for m in MEMBERS}
    fields = {}
    for m in MEMBERS:
        assert digest(history/(d+"-"+m+".npz"))==mapped[m]["projection"]
        fields[m] = values[m]["USBR"][:,:,0]
    record = read(ROUTED/"receipt.json")
    if record["eligible"]:
        for m in OPTIONS:
            card,x = saved(trial,d+"-"+m)
            assert card==record["records"][d][m]
            np.testing.assert_array_equal(x["t"],t)
            fields[m] = x["USBR"][:,:,0]
            source[m] = x["weighted"][2::3]
    return t,original,fields,source


def separate(t,issue,cut_hour,trim):
    elapsed = t-issue
    cut = int(cut_hour*3600)
    first = (elapsed>0) & (elapsed<=168*3600)
    second = elapsed>168*3600
    assert np.all(first|second) and len(t[first])==672
    a,b = second & (elapsed<cut), second & (elapsed>=cut)
    assert np.all((a|b)==second) and not np.any(a & b)
    if trim:
        first,a,b = (w & (elapsed<=elapsed[w][-1]-trim*3600) for w in (first,a,b))
    return first,a,b


def cuts():
    times = read(TAIL)["tails"]
    t = times["instant"]["onset_hour"]
    return {"nominal":(t,0),"transport":(times["transport"]["onset_hour"],0),
            "early":(t-1.,0),"late":(t+1.,0),"trim":(t,4)}


def score(z,q,s,mask):
    n = int(mask.sum())
    if not n:
        return dict(n=0,sse=0.,bias=None,rms=None,observed=None,estimated=None,supply=None)
    delta = q[mask]-z[mask]
    return dict(n=n,sse=float(delta@delta),bias=float(delta.mean()),rms=rms(delta),
                observed=float(z[mask].mean()),estimated=float(q[mask].mean()),supply=float(s[mask].mean()))


def analyze(d,private,lab,history,historic,trial,fixed):
    t,original,series,sources = load_prior(d,history,historic,trial)
    origin = CASES[d]["issue"]
    assert t[0]==origin+900 and t[-1]==CASES[d]["last"]
    records,_ = obs(d,t,private,lab)
    indices = {s:list(STATIONS).index(s) for s in SITES}
    reports = {s:records[s][:,0] for s in SITES}
    common = np.isfinite(np.stack(list(reports.values()))).all(axis=0)
    both = common.sum()>=1008 and common[:672].any() and common[672:].any()
    reports["pair"] = np.where(common,reports["SUT"]+reports["SSS"],np.nan)
    for label,(before,trim) in cuts().items():
        first,a,b = separate(t,origin,before,trim)
        for site,z in reports.items():
            ok = np.isfinite(z)
            masks = {"week1":ok & first,"before":ok & a,"after":ok & b,"week2":ok & (a|b)}
            supported = both if site=="pair" else fixed[d,site,"base","all"]["supported"]=="True"
            for model,matrix in series.items():
                if site=="pair":
                    q = matrix[:,indices["SUT"]]+matrix[:,indices["SSS"]]
                else:
                    q = matrix[:,indices[site]]
                result = {name:score(z,q,sources[model],m) for name,m in masks.items()}
                if site!="pair" and label=="nominal":
                    for period in ("week1","week2"):
                        if (d,site,model,period) not in fixed:
                            assert not supported and result[period]["n"]==0
                            continue
                        old = fixed[d,site,model,period]
                        assert int(old["n"])==result[period]["n"]
                        if int(old["n"]):
                            assert abs(float(old["rmse"])-result[period]["rms"])<1.e-8
                x,y,r = result["before"],result["after"],result["week2"]
                identity = x["sse"]+y["sse"]-r["sse"]
                assert abs(identity)<1.e-9*max(1.,r["sse"]) and x["n"]+y["n"]==r["n"]
                part = x["sse"]/r["sse"] if r["sse"] else None
                floor = (x["sse"]/r["n"])**.5 if r["n"] else None
                common_fields = dict(day=d,site=site,method=model,screen=label,start_h=before,
                                     trim_h=trim,original_varies=bool(np.ptp(original[b])>0.),
                                     supported=bool(supported),sse_before_share=part,perfect_tail_floor=floor)
                for period,w in result.items():
                    yield dict(**common_fields,period=period,**w)

def main(private,lab,history,historic,trial,out):
    select = screens()
    data = []
    for d in DAYS:
        data.extend(analyze(d,private,lab,history,historic,trial,select))
    out.mkdir(mode=0o700)
    write(out/"segments.csv",data)
    path = out/"receipt.json"
    links = [INPUT/"receipt.json",RISK/"receipt.json",ROUTED/"receipt.json",TAIL]
    meta = dict(sources={p.parent.name+"/"+p.name:digest(p) for p in links},
                cut=cuts(),models=sorted({r["method"] for r in data}),rows=len(data))
    path.write_text(json.dumps(meta,indent=2,allow_nan=False)+"\n")
    print(meta["rows"],"paired station and section summaries")


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
