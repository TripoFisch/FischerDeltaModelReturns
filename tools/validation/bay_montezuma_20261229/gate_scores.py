"""Score against independent gauges, legacy conductivity and broad regional safeguards."""
from pathlib import Path as Path
from unittest.mock import patch
import json
import sys

import numpy as np

import paired_review as pair
import score_slough as old
import tidal_scores as ts
import common_screen as common_screen
import qual
from replay_tide import PRIOR, EMM
from marsh import CASES, MC, TR, HERE, RADIAL as RADIAL, log_states, save, sha, clock, schedule
from gate_audit import topology
from gate_direction import CFS

CSE = "Sacramento R at Collinsville"
SSI = "Sacramento R near Sherman Island"
MSL = "Montezuma Slough at Roaring River"
NSL = "Montezuma Slough at National Steel"
BDL = "Montezuma Slough at Beldon Landing"
HUN = "Hunter Cut at Montezuma Slough"
CORE = [MSL,NSL,HUN,BDL]
FILTER = ["Port Chicago","Prisoners Point"]
ARMS = ["count","countpac","mode","modepac","physical","physicalpac","issuegate"]
ALIASES = {}


def identity():
    """Use a previously run arm only if all three complete input vectors match."""
    aliases = {}
    for c in CASES:
        t = np.arange(*clock(c), 300) + 300
        _, baseline = topology(c, t)
        signatures = {}
        aliases[c] = {}
        for a in ["base",*ARMS]:
            key = "hold" if a == "issuegate" else a
            _, x = schedule(c, key, t, baseline)
            name = signatures.setdefault(x.tobytes(), key)
            aliases[c][a] = name
        # Reserve 'hold' in aggregate scores for persistence of each sensor reading.
        aliases[c]["hold"] = aliases[c]["issuegate"]
    return aliases


def actual(c,a):
    return ALIASES.get(c,{}).get(a,a)


def get(c,a):
    if a == "prior":
        return np.load(TR / (c + "-margin.npz"))
    return np.load(MC / (c + "-" + actual(c,a) + ".npz"))


def stats(m, o, mask):
    ok = mask & np.isfinite(o)
    n = ok.sum()
    if n < 2:
        return dict(n=n)
    a, b = m[ok], o[ok]
    assert np.isfinite(a).all()
    e = a-b
    return dict(n=n, modeled=a.mean(), observed=b.mean(), **ts.measure(e),
                minus_peak_rmse=np.sqrt(np.mean(np.delete(e,np.argmax(abs(e)))**2)))


def bstats(y,obs,mask):
    ok = np.isfinite(obs) & mask
    if ok.sum() < 2:
        return dict(n=ok.sum())
    dy = y - y[ok].mean()
    do = obs - obs[ok].mean()
    both = ok[1:] & ok[:-1]
    return dict(demeaned=stats(dy,do,ok), increments=stats(np.diff(y),np.diff(obs),both))


def measures(c,a):
    # Positive flow to the marsh was determined before calculating model errors.
    sign = json.loads((HERE / "orientation.json").read_text())
    assert all(r["sign"] == 1 for item in [sign["published_period"]["intervention"],
                                           sign["newer_periods"]["comparisons"]] for r in item.values())
    key = c+"-"+actual(c,a)
    trace = json.loads((HERE / (key+"-trace.json")).read_text())
    monitor = MC/c/(key+"-monitor.npz")
    assert sha(monitor) == trace["monitor_sha256"]
    receipt = json.loads((MC/(key+".json")).read_bytes())
    assert receipt["residual"] < 1e-6 and receipt["minimum"] >= 0
    with np.load(monitor) as m, np.load(MC/(c+"-cdec.npz")) as w, get(c,a) as sim, np.load(PRIOR/(c+"-observed.npz")) as o:
        labels = o["names"].tolist()
        assert labels == m["labels"].tolist()
        t = o["t"]
        x = m["stages"][2::3]
        np.testing.assert_array_equal(t,w["t"][1:])
        np.testing.assert_array_equal(t,x[:,0])
        np.testing.assert_array_equal(t,sim["t"])
        np.testing.assert_array_equal(m["msl"],sim["y"][:,labels.index(MSL)])
        flow = x[:,6]*CFS
        measured = w["NSL20"][1:]*CFS
        h = w["MSL1"][1:]
        obs = o["actual"][:,labels.index(MSL)]
        allpts = np.ones(len(t),bool)
        closed = x[:,7] == 0
        item = dict(run=key, trace=trace, gate_m3=trace["gross_to_marsh_m3"]-trace["gross_to_river_m3"],
                    salt_fraction_lost=receipt["residual"], continuity=receipt["water_continuity"],
                    nsl_q=stats(flow,measured,allpts),
                    nsl_stage=bstats(x[:,3],w["NSL1"][1:],allpts),
                    sides={})
        for n,mask in (("whole",allpts),("closed",closed)):
            item["sides"][n] = {
                "original_stage":bstats(x[:,1],h,mask),
                "other_stage":bstats(x[:,2],h,mask),
                "original_ec":stats(m["msl"], obs,mask),
                "other_ec":stats(m["other"], obs,mask)}
        if c == "aug19":
            zone = "Pacific" if a.endswith("pac") else "PST"
            _,n = log_states(t,zone)
            masks = {"first":(n==2)&(t<t[0]+7*86400),
                     "second":(n==2)&(t>=t[0]+7*86400),
                     "late":t>=t[0]-900+11*86400}
            item["events"] = {}
            for k,mask in masks.items():
                s = item["events"][k] = {"q":stats(flow,measured,mask)}
                for name in CORE+[CSE]:
                    j=labels.index(name)
                    s[name]=stats(sim["y"][:,j],o["actual"][:,j],mask)
        return item


def summary(rows, arms):
    if not rows:
        return dict(pairs=0)
    return dict(pairs=len(rows), **{a:dict(
        rmse=np.mean([r[a]["rmse"] for r in rows]),
        mae=np.mean([r[a]["mae"] for r in rows]),
        wins=sum(r[a]["rmse"] < r["prior"]["rmse"]-1e-8 for r in rows),
        ties=sum(abs(r[a]["rmse"]-r["prior"]["rmse"]) <= 1e-8 for r in rows))
        for a in ["prior",*arms]})


def summarize(arms,group):
    paired = pair.truth(arms)
    save(group+"-competitor.json",paired)
    scores, checks = pair.broad(arms)
    save(group+"-regional.json",scores)
    out={}
    for a in arms:
        water=old.hydraulics(a)
        checks[a]["hydraulics"] = water
        checks[a]["safe_water"] = all(q["safe"] for q in water.values())
    save(group+"-checks.json",checks)
    for tag, sites in [("marsh",CORE),("all",None),*((s,[s]) for s in CORE+[CSE,SSI])]:
        rows=[r for c,s,r in ts.pairs(scores,"whole") if sites is None or s in sites]
        out[tag] = summary(rows,arms)
    for band in qual.BANDS:
        rows=[r for data in paired["pairs"].values() for site,r in data[band].items()
              if site != EMM and not any(k in site for k in FILTER)]
        assert len(rows)==15
        out["qual15-"+band] = summary(rows,["qual","hold",*arms])
        for a in ["prior",*arms]:
            out["qual15-"+band][a]["vs_qual"] = sum(r[a]["rmse"] < r["qual"]["rmse"] for r in rows)
    return out, checks, paired["stats"]


def report(arms,group):
    with (patch.object(pair,"get",get),patch.object(ts,"get",get),
          patch.object(ts,"TARGET",pair.TARGET),patch.object(old,"save",save),
          patch.object(old,"HERE",HERE)):
        out, checks, stats = summarize(arms,group)
    tests = {a:{c:measures(c,a) for c in CASES} for a in ["base",*arms]}
    save(group+"-water.json",tests)
    out["nsl_discharge"] = {a: np.mean([r["nsl_q"]["rmse"] for r in data.values()]) for a,data in tests.items()}
    verdicts={}
    for a in arms:
        check = checks[a]
        sites = out["marsh"]
        comp = all(stats[b][a]["wins"] >= stats[b]["prior"]["wins"] for b in ("whole","five"))
        ok = verdicts[a] = dict(salt=check["safe"], regional_hydraulics=check["safe_water"],
                            marsh=sites[a]["wins"] > sites["pairs"]/2 and sites[a]["rmse"]<sites["prior"]["rmse"],
                            regional=out["all"][a]["rmse"]<out["all"]["prior"]["rmse"],
                            local_flow=out["nsl_discharge"][a]<=out["nsl_discharge"]["base"],
                            competitor=comp and stats["whole"][a]["mean_rmse"][a]<stats["whole"]["prior"]["mean_rmse"]["prior"])
        ok["passed"]=all(ok.values())
    out.update(checks=verdicts, dsm2=stats, aliases=ALIASES)
    save(group+"-summary.json",out)
    print(group, verdicts)


if __name__ == "__main__":
    ALIASES.update(identity())
    if sys.argv[1]=="identical":
        print(ALIASES)
    else:
        report(sys.argv[2:] or ARMS,sys.argv[1])
