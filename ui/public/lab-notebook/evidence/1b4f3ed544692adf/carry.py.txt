"""Match the fixed inland station records and account for changing flood import."""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np
import sea

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_seasons_20261227"))
import paired
PREV = HERE.parent/"bay_november_20261227"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def boundary(origin, trace):
    t = trace["t"]
    old,new = trace["old"],trace["new"]
    assert (np.diff(t)==300).all()
    future = t>origin
    with np.load(sea.MRZ,allow_pickle=False) as arc:
        tt,obs = arc["mrz"].T
        index = np.searchsorted(t,tt)
        assert np.array_equal(t[index],tt)
        assert np.array_equal(old[np.searchsorted(t,arc["t"])],arc["node361"])
    q = trace["qin"][future]
    qout = trace["qout"][future]
    assert np.all(q>=0) and np.all(qout>=0) and np.all(q*qout==0)
    def stats(series,mask):
        err = series[index[mask]]-obs[mask]
        return dict(n=len(err), rmse=float(np.mean(err**2)**.5), bias=float(err.mean()),
                    mae=float(np.mean(abs(err))))
    bands = {"all":(0,337),"first":(0,72),"middle":(72,168),"late":(168,337)}
    report = {}
    for k,v in (("old",old),("new",new),("last",np.full(len(t),old[~future][-1]))):
        x = v[future]
        report[k] = dict(mean=float(x.mean()),flood_mean=float(np.average(x,weights=q)),
                         in_ec_volume=float(np.sum(x*q)*300),
                         bands={n:stats(v,((tt-origin)>lo*3600)&((tt-origin)<=hi*3600))
                                for n,(lo,hi) in bands.items()})
    report.update(entering_m3=float(300*q.sum()),leaving_m3=float(300*qout.sum()),
                  gap_h=float(np.max(np.diff(np.r_[origin,tt,t[-1]]))/3600),
                  first_h=float((tt[0]-origin)/3600),clock_count=int(future.sum()),
                  change=float(np.sum(((new-old)[future])*q)*300),
                  old_unique=int(len(np.unique(old[future]))),
                  source_change_offsets=sorted(set(int(z%3600) for z in t[1:][np.diff(old)!=0])))
    return report


def evaluate():
    original = paired.read(paired.STORM)
    hold = {k:v["hold"] for k,v in paired.read(PREV/"gauges.json")["stations"].items()}
    origin = original["origin"]
    out = {}
    paths = [Path(__file__),paired.STORM,Path(paired.__file__),PREV/"gauges.json",sea.MRZ]
    saved = {}
    for label in sea.MODES:
        result = HERE/(label+".json")
        raw = HERE/(label+".npz")
        trial = paired.read(result)
        paths.extend([result,raw])
        for p in [raw,sea.MRZ,Path(sea.__file__),Path(sea.engine.__file__),Path(sea.boundary.__file__),paired.STORM]:
            assert digest(p)==trial["sha256"][p.name],p
        for k in ("origin","end","analysis","held_out","own_water_sha256"):
            assert original[k]==trial[k],k
        assert trial["pairing"]["identical_before_analysis"]
        for k in ("initial_state_sha256","branch_state_sha256","analysis_observation_cutoff"):
            assert trial["pairing"][k]==original["pairing"][k]
        with np.load(raw,allow_pickle=False) as data:
            trace = dict(data)
        for key in ("t","old","qin","qout"):
            assert np.array_equal(saved.setdefault(key,trace[key]),trace[key])
        t = trace["t"]
        before = t<=origin
        old,new = trace["old"],trace["new"]
        assert np.array_equal(old[before],new[before])
        model = (sea.observed(t[~before],old[~before]) if label=="observed" else
                 sea.forecast(t[before],old[before],t[~before],label))
        assert np.allclose(model,new[~before],atol=1e-7,rtol=0)
        coast = boundary(origin,trace)
        rows = paired.common(original["rows"],trial["rows"],hold,origin,same_flow=False)
        assert len(rows)==58 and all("hold" in r for r in rows)
        summary = paired.summary(rows,["free","assimilated","changed_free","candidate","hold"],original["held_out"])
        group = {**summary["sites"],**summary["leads"]}
        changes = {k:v["candidate"]["mae"]/v["assimilated"]["mae"]-1 for k,v in group.items() if v["n"]}
        budget = paired.balance(trial)
        loads = {k:trial[k+"_mass_check"]["in"]-original[k+"_mass_check"]["in"] for k in ("free","analysis")}
        summary.update(coast=coast,inventory=budget,counter_changes=loads,
                       worst_regression=max(changes.values()),regressions={k:v for k,v in changes.items() if v>.05})
        out[label] = summary
    return dict(cases=out,sha256=paired.hashes(paths))


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
