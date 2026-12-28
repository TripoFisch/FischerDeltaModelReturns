"""Paired stage and flow probes across the Sacramento fork."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
NOV=BASE/"bay_november_20261227"
sys.path[:0]=[str(BASE/"bay_sutter_levels_20261227"),str(BASE/"bay_fork_stage_20261227")]
import support as fields
import fork
from support import hydro,sha

SITES = {"SUT":379,"SSS":383,"FPT":414,"SDC":421}
WATER = {"original":NOV/"water.npz","american":BASE/"bay_inlet_20261227/inlet-american.npz",
         "relay":BASE/"bay_finite_wave_20261227/finite-relay.npz"}
P = str(fork.PERIODS[0])


def digest(v):
    h=hashlib.sha256(str(v.shape).encode())
    h.update(v.astype("<f8").tobytes())
    return h.hexdigest()


def source():
    t,x,_ = fields.load()
    primary,_ = hydro.inputs()
    holds = HERE/"forkholds.json"
    hold = json.loads(holds.read_bytes())
    assert hold["database"]==json.loads(fields.RECORDS.read_bytes())["database"]
    assert hold["script"]==sha(HERE/"holds.py") and hold["issue"]==primary["origin"]
    paths = [Path(__file__),Path(fork.__file__),Path(fields.__file__),HERE/"holds.py",holds,
             fields.RECORDS,Path(hydro.__file__)]
    controls, budget = {},{}
    before = primary["t"]<=primary["origin"]
    sel = (~before)&(primary["t"]%900==0)
    assert np.array_equal(primary["t"][sel],t)
    for label,w in WATER.items():
        p = HERE/("forkcase-"+label+".npz")
        meta = json.loads(p.with_suffix(".json").read_bytes())
        materials = [p,w,NOV/"hydro.json" if label=="original" else w.with_suffix(".json"),
                     HERE/"levels.py",NOV/"capture.py",BASE/"assimilation/forecast_origin.py"]
        assert meta["hashes"]=={a.name:sha(a) for a in materials}
        paths.extend([p.with_suffix(".json"),*materials])
        with np.load(p,allow_pickle=False) as f:
            arr = dict(f)
        with np.load(w,allow_pickle=False) as f:
            data = {k:(v.astype(float) if v.dtype.kind=="f" else v) for k,v in f.items()}
        assert list(arr["ids"])==list(SITES.values())
        assert np.array_equal(data["ids"],primary["ids"])
        assert np.array_equal(arr["t"],primary["t"]) and np.array_equal(data["t"],arr["t"])
        for k in ("q","v","step"):
            assert meta[k]==digest(data[k]) and np.array_equal(data[k][before],primary[k][before])
        for k in ("level","area"):
            if label=="original":
                controls[k]=arr[k][before]
            assert np.array_equal(arr[k][before],controls[k])
        data["origin"]=primary["origin"]
        for branch in ([label,"DSM2"] if label=="original" else [label]):
            ref=branch=="DSM2"
            ledger=hydro.storage(data,ref)
            assert ledger["unclosed"]["rms"]<.01 and ledger["unclosed"]["peak"]<1
            budget[branch]=ledger
            q=data["ref" if ref else "q"]
            z=arr["ref" if ref else "level"]
            area=arr["ref_area" if ref else "area"]
            for j,(s,ch) in enumerate(SITES.items()):
                flow=q[sel,list(data["ids"]).index(ch)].mean(axis=1)
                x[branch,s]=(flow,z[sel,j].astype(float),area[sel,j].astype(float))
    return t,x,budget,hold["records"],{p.relative_to(BASE).as_posix():sha(p) for p in paths}


def cycle(t,q,y):
    fit, observed = fork.harmonic(t,q),fork.harmonic(t,y)
    return dict(pred=fit[P],observed=observed[P],response=fork.compare(fit,observed),
                bias=float((q-y).mean()),centered_rms=float((q-y).std()),
                rms=float(np.mean((q-y)**2)**.5),mae=float(np.mean(abs(q-y))))


def levels(t,x,s,label,hold):
    y=x[s,"gage_height"]
    keep=np.isfinite(y)
    z=x[label,s][1][keep]
    h=t[keep]
    obs=y[keep]
    out={"n":len(h),"mean":cycle(h,z.mean(axis=1),obs),
         "up":cycle(h,z[:,0],obs),"down":cycle(h,z[:,1],obs)}
    if hold:
        assert t[0]-900-21600<=hold[0]<=t[0]-900
        out.update(hold_demeaned_rms=float(obs.std()),hold_age_s=int(t[0]-900-hold[0]),
                   hold_rms=float(np.mean((obs-hold[1])**2)**.5))
    return out


def velocity(t,q,z,a):
    assert np.min(a)>0
    u=q/a
    assert np.isfinite(u).all()
    uq,aq=u-u.mean(),a-a.mean()
    product=uq*aq
    parts=dict(velocity_component=uq*a.mean(),area_component=aq*u.mean(),
               product=product-product.mean())
    err=sum(parts.values())+q.mean()-q
    assert np.max(abs(err))<1.e-6
    out={k:fork.harmonic(t,v)[P] for k,v in dict(**parts,flow=q,velocity=u,
            area=a,level=z.mean(axis=1),up=z[:,0],down=z[:,1]).items()}
    def vector(d):
        return d["amplitude"]*np.exp(2j*np.pi*d["peak_hour"]/float(P))
    residual=abs(sum(vector(out[k]) for k in parts)-vector(out["flow"]))
    assert residual<1.e-6
    return dict(events=out,area_min=float(a.min()),max_error=float(np.max(abs(err))),
                coefficient_error=float(residual))


def distribution(error,mask):
    n=int(mask.sum())
    if not n:
        return dict(n=n)
    return dict(n=n,mean=float(error[mask].mean()),rms=float(np.mean(error[mask]**2)**.5))


def joint(t,x,label):
    y = x["SDC","gage_height"]
    dz = np.roll(y,-1)-np.roll(y,1)
    dz[[0,-1]]=np.nan
    mask = np.all(np.isfinite([x[s,"discharge"] for s in SITES]+[y,x["FPT","gage_height"]]),axis=0)
    obs = x["FPT","gage_height"][mask]-y[mask]
    estimate = x[label,"FPT"][1][mask].mean(axis=1)-x[label,"SDC"][1][mask].mean(axis=1)
    error = (estimate-estimate.mean())-(obs-obs.mean())
    result = dict(n=int(mask.sum()),head=cycle(t[mask],estimate-estimate.mean(),obs-obs.mean()))
    result["branches"]={}
    sites=["SUT","SSS","SDC"]
    for site in sites+["sum","FPT"]:
        terms=sites if site=="sum" else [site]
        actual=sum(x[s,"discharge"][mask] for s in terms)
        q=sum(x[label,s][0][mask] for s in terms)
        result["branches"][site] = dict(**cycle(t[mask],q,actual),
            negative=int((q<0).sum()),observed_negative=int((actual<0).sum()),
            false_negative=int(((q<0)&(actual>=0)).sum()),wrong_sign=int(((q<0)!=(actual<0)).sum()))
    predicted=x[label,"SUT"][0][mask]<0
    measured=x["SUT","discharge"][mask]<0
    slope=dz[mask]
    result["head_error"]={}
    for k,subset in {"all":np.ones_like(predicted),"false":predicted&~measured,
                     "both_negative":predicted&measured,"missed":~predicted&measured,
                     "both_positive":~predicted&~measured}.items():
        result["head_error"][k]={b:distribution(error,subset&m) for b,m in
                 {"any":np.ones_like(measured),"rising":slope>0,"falling":slope<0,
                 "unchanged":slope==0,"missing":~np.isfinite(slope)}.items()}
    return result,mask


def evaluate():
    t,x,budget,hold,source_hashes=source()
    outputs={}
    for label in budget:
        info,mask = joint(t,x,label)
        info["levels"] = {s:levels(t,x,s,label,hold[s]) for s in ("FPT","SDC")}
        info["velocity"] = {s:velocity(t[mask],*[a[mask] for a in x[label,s]]) for s in ("SUT","SSS")}
        outputs[label]=info
    return dict(results=outputs,budget=budget,hashes=source_hashes)
