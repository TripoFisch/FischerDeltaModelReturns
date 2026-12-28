"""Compare the later publication on its own time support."""
import csv
import io
import json
import sys
import zipfile
from pathlib import Path
import numpy as np
from recover import HERE, ARCHIVE, KEY, CHANNELS, sha

sys.path.insert(0,str(HERE.parent/"bay_fork_stage_20261227"))
import fork
F = HERE/"sloughs.npz"
CLOCK = HERE.parent/"scorecard_20261225"
SITES = ["SUT","SSS"]
PER = str(fork.PERIODS[0])


def restore():
    info = json.loads(F.with_suffix(".json").read_bytes())
    assert info["columns"]==CHANNELS and info["source"]==json.loads(ARCHIVE.read_bytes())[KEY]["sha256"]
    assert info["reader"]==sha(HERE/"recover.py") and info["sha256"]==sha(F)
    with np.load(F,allow_pickle=False) as f:
        return {k:v.astype(float) for k,v in f.items()}


def trials(archive):
    d = {}
    with zipfile.ZipFile(archive) as z:
        for record in csv.DictReader(io.TextIOWrapper(z.open("dec20.csv"))):
            s = record["site"]
            if s in SITES and record["field"]=="flow":
                assert int(record["channel"])==CHANNELS[SITES.index(s)]
                key = (s,int(record["time"]))
                assert key not in d
                d[key] = [float(record[k]) for k in ("observation","base","dsm2")]
    return d


def one(t,z,q,u,water):
    levels = {"measured":z}
    result = {}
    for b,(y,a,p,r) in water.items():
        levels[b] = y
        m = (p+r)/2
        velocity = m/a
        stage, flow, vel = (fork.harmonic(t,v) for v in (y,m,velocity))
        result[b] = dict(stage_cycle=stage, flow_cycle=flow,
                 stage=fork.compare(stage,fork.harmonic(t,z)),flow=fork.compare(flow,fork.harmonic(t,q)),
                 velocity=fork.compare(vel,fork.harmonic(t,u)),discharge_per_m=fork.compare(flow,stage),
                 stage_rms=float(np.std(y-z)), flow_rms=float(np.mean((m-q)**2)**.5),
                 flow_bias=float(np.mean(m-q)), velocity_rms=float(np.mean((velocity-u)**2)**.5),
                 negative=int((m<0).sum()), both_positive=int(((m<0)&(u>0)&(q>0)).sum()),
                 observed_negative=int((q<0).sum()), velocity_negative=int((u<0).sum()),
                 up_rms=float(np.mean((p-q)**2)**.5),down_rms=float(np.mean((r-q)**2)**.5),
                 endpoint_difference_rms=float(np.mean((r-p)**2)**.5),
                 endpoint_sign_disagreement=int(((r<0)!=(p<0)).sum()))
    result["observations"] = dict(stage=fork.harmonic(t,z),flow=fork.harmonic(t,q),
                             velocity=fork.harmonic(t,u),discharge_per_m=fork.compare(fork.harmonic(t,q),fork.harmonic(t,z)))
    return result,levels


def evaluate():
    series = restore()
    paths = [CLOCK/k/"water-trials.zip" for k in ("thirtieth","thirtyfirst")]
    readings = fork.FIELD/"indicators.csv"
    original = trials(paths[0])
    assert original == trials(paths[1])
    sensors = {}
    with readings.open() as file:
        for r in csv.DictReader(file):
            key = (r["site"],int(r["sensor"]),int(r["time"]))
            assert key not in sensors
            sensors[key] = float(r["value_si"])
    overlap = np.intersect1d(series["own_time"],series["ref_time"])
    t = np.array([v for v in overlap if all((s,k,v) in sensors for s in SITES for k in (1,20,21))])
    assert len(t)>=288 and (t[-1]-t[0])>=72*3600
    inventory, matches, sites, stages = {},{},{},{}
    for b,index in (("own",1),("ref",2)):
        ts = series[b+"_time"]
        q = (series[b+"_flow_up"]+series[b+"_flow_down"])/2
        inventory[b] = dict(n=len(ts),first=int(ts[0]),last=int(ts[-1]),missing=1056-len(ts))
        for j,s in enumerate(SITES):
            delta = np.abs(q[:,j]-np.array([original[s,i][index] for i in ts]))
            matches[b+"_"+s] = dict(n=len(ts),max=float(delta.max()),over=int((delta>1e-5).sum()))
    for j,s in enumerate(SITES):
        z,q,u = [np.array([sensors[s,k,v] for v in t]) for k in (1,20,21)]
        np.testing.assert_allclose(q,[original[s,i][0] for i in t],atol=1e-5,rtol=0)
        water = {}
        for b in ("own","ref"):
            ix = np.searchsorted(series[b+"_time"],t)
            assert np.array_equal(series[b+"_time"][ix],t)
            water[b] = [series[b+"_"+key][ix,j] for key in ("level","area","flow_up","flow_down")]
        sites[s],stages[s] = one(t,z,q,u,water)
    delta = {b:stages["SUT"][b]-stages["SSS"][b] for b in stages["SUT"]}
    diff = {b:dict(stage=fork.harmonic(t,x-x.mean()),rms=float(np.std(x-delta["measured"]))) for b,x in delta.items()}
    sources = [*paths,readings,ARCHIVE,F,F.with_suffix(".json"),Path(__file__),HERE/"recover.py",
               Path(fork.__file__),HERE.parents[2]/"python/fdmr_plugins/dsm2/fields.py",
               HERE.parents[2]/"python/fdmr_runner/ledger.py"]
    return dict(n=len(t),first=int(t[0]),last=int(t[-1]),common=len(overlap),coverage=inventory,matches=matches,
                levels=diff,sites=sites,inputs={p.relative_to(HERE.parents[2]).as_posix():sha(p) for p in sources})
