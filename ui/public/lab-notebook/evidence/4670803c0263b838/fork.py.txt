"""Water level, index velocity and discharge on the same observation clock."""
from pathlib import Path
import csv
from datetime import datetime, timezone
import io
import zipfile
import hashlib
import numpy as np

BASE = Path(__file__).resolve().parent.parent
ARCHIVE = BASE/"scorecard_20261225/thirtyfirst/water-trials.zip"
FIELD = BASE/"watershed_flow_20261227"
SITES = {"SUT":379,"SSS":383}
PERIODS = (12.4206,23.9345)


def harmonic(t,y):
    h = (t-t[0])/3600.
    x = np.column_stack([np.ones_like(h),h/h[-1]-.5,
                        *(fn(2*np.pi*h/p) for p in PERIODS for fn in (np.sin,np.cos))])
    coeff,_,rank,_ = np.linalg.lstsq(x,y,rcond=None)
    assert rank==6 and h[-1]>=72 and len(t)>=288
    out = dict(mean=float(y.mean()),sd=float(y.std()),residual=float(np.mean((y-x@coeff)**2)**.5))
    for i,period in enumerate(PERIODS):
        s,c = coeff[2+2*i:4+2*i]
        out[str(period)] = dict(amplitude=float(np.hypot(c,s)),
                              peak_hour=float((np.arctan2(s,c)/(2*np.pi)%1)*period))
    return out


def compare(x,y):
    period = PERIODS[0]
    a,b = x[str(period)],y[str(period)]
    if min(a["amplitude"],b["amplitude"])<=0:
        return None
    return dict(ratio=a["amplitude"]/b["amplitude"],
                hours=(a["peak_hour"]-b["peak_hour"]+period/2)%period-period/2)


def site(t,z,q,u,paired):
    tide = {k:harmonic(t,x) for k,x in (("stage",z),("discharge",q),("velocity",u))}
    moving = abs(u)>=.05
    out = dict(components=tide,discharge_stage=compare(tide["discharge"],tide["stage"]),
               velocity_stage=compare(tide["velocity"],tide["stage"]),
               discharge_velocity=compare(tide["discharge"],tide["velocity"]),
               sign_disagreements=int((np.sign(q)!=np.sign(u)).sum()),
               negative_velocity=int((u<0).sum()),negative_discharge=int((q<0).sum()),
               correlation=float(np.corrcoef(q,u)[0,1]),ratio_n=int(moving.sum()),
               absolute_q_over_u=np.quantile(abs(q[moving]/u[moving]),[.1,.5,.9]).tolist() if moving.any() else None)
    complete = np.r_[False, (np.diff(t)[:-1]==900)&(np.diff(t)[1:]==900), False]
    dz = np.roll(z,-1)-np.roll(z,1)
    for source,sim in paired.items():
        fit = harmonic(t,sim)
        reversed_flow = sim<0
        joint = reversed_flow & (q>0) & (u>0)
        valid = complete & joint
        n = int(reversed_flow.sum())
        out[source] = dict(harmonic=fit, response=compare(fit,tide["discharge"]),
                   rms=float(np.mean((sim-q)**2)**.5),mae=float(np.mean(abs(sim-q))),bias=float((sim-q).mean()),
                   reversed=n,both_positive=int(joint.sum()),joint_complete=int(valid.sum()),
                   rising=int((valid&(dz>0)).sum()),falling=int((valid&(dz<0)).sum()),
                   level=int((valid&(dz==0)).sum()),disagreement_share=float(joint.sum()/n) if n else None)
    return out


def evaluate():
    lookup = {}
    with (FIELD/"indicators.csv").open() as f:
        for r in csv.DictReader(f):
            k = (r["site"],int(r["sensor"]),int(r["time"]))
            assert k not in lookup and k[1] in (1,20,21) and k[2]%900==0
            lookup[k] = float(r["value_si"])
    out = {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for member,start,end in (("dec02.csv",5,10),("dec20.csv",15,25)):
            low = int(datetime(2026,12,start,tzinfo=timezone.utc).timestamp())
            grid = low+900*np.arange(96*(end-start+1))
            series = {}
            with archive.open(member) as f:
                for r in csv.DictReader(io.TextIOWrapper(f)):
                    s = r["site"]
                    if s not in SITES:
                        continue
                    k = (s,r["field"],int(r["time"]))
                    assert int(r["channel"])==SITES[s] and k not in series and k[2] in grid
                    series[k] = [float(r[x]) for x in ("observation","base","dsm2")]
            assert {key[1] for key in series}=={"flow"}, "review additional fields"
            t = np.array([j for j in grid if all((s,"flow",j) in series and all(
                (s,sensor,j) in lookup for sensor in (1,20,21)) for s in SITES)])
            window = dict(n=len(t),missing=len(grid)-len(t),first=int(t[0]),last=int(t[-1]),
                          step_s=900,model_stage=None)
            stages = {}
            for s in SITES:
                z,q,u = (np.array([lookup[s,c,j] for j in t]) for c in (1,20,21))
                reference,own,dsm2 = np.array([series[s,"flow",j] for j in t]).T
                assert np.isfinite([z,q,u,own,dsm2]).all()
                np.testing.assert_allclose(q,reference,rtol=0,atol=1.e-5)
                stages[s] = z-z.mean()
                window[s] = site(t,z,q,u,dict(sturgeon=own,DSM2=dsm2))
            window["stage_anomaly_difference"] = harmonic(t,stages["SUT"]-stages["SSS"])
            out[member] = window
    files = [Path(__file__),FIELD/"indicators.csv",FIELD/"sources.json",FIELD/"extract.py",ARCHIVE]
    return dict(periods=out,digests={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
