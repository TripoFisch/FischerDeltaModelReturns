"""Read-only MSL sampling alternatives on an already verified conservative baseline."""
from contextlib import chdir
import numpy as np

from gate_scores import MSL, stats
from local_trials import start, rt
from marsh import CASES, MC, HIST, HERE, TR, save, sha
from tidal_scores import BANDS

NAMES = ("legacy","opposite","first_cell","mixed","passage","train")
VIRTUAL_LENGTH = 100 * .3048


def move(cells, displacement, donor):
    """Exact overlap on an equal-volume train in either direction for one step.

    The train is normalized to unit channel volume at each step. Excess
    throughflow bypasses a completely replaced train. Return the inventory
    residual excluding that equal incoming and outgoing excess.
    """
    n = len(cells)
    d = min(n, abs(displacement) * n)
    a = cells if displacement >= 0 else cells[::-1]
    k, r = int(d), d - int(d)
    old = float(a.sum())
    escaped = a[n-k:].sum() + (r * a[n-k-1] if r else 0.0)
    s = np.r_[np.full(n+1,donor), a]
    j = n+1-k
    a[:] = (1-r) * s[j:j+n] + r * s[j-1:j+n-1]
    return abs(a.sum()-old + escaped-d*donor)/max(1.0, old, d*donor)


def checks():
    for f in (0.0, .02, .1, .85, .96, 1., 1.4):
        a = np.arange(1.,11.)
        b = a[::-1].copy()
        entry = a.copy()
        x = move(a, f, 35.)
        y = move(b, -f, 35.)
        np.testing.assert_array_equal(a, b[::-1])
        if f == 0.:
            np.testing.assert_array_equal(a, entry)
        if f>=1.:
            assert np.all(a==35.)
        assert max(x,y)<1e-12


def reproduce(c, *, retain=False):
    with chdir(HIST/c):
        st, proof, obs, _ = start(c)
    w,src,g,i,last,tr,clock,*_ = st
    k, l = [g.channel_ids.index(h) for h in (512,513)]
    j = [s[0] for s in obs].index(MSL)
    assert obs[j][1] == k and np.isclose(obs[j][2],g.net.length[k]-VIRTUAL_LENGTH)
    monitor = MC/c/(c+"-base-monitor.npz")
    import json
    assert sha(monitor) == json.loads((HERE/(c+"-base-trace.json")).read_text())["monitor_sha256"]
    with np.load(monitor) as base:
        settings = base["stages"]
        other = base["other"]
    np.testing.assert_array_equal(settings[:,0],clock[i+1:last+1])
    initial = float(tr.channel_conc(l)[0])
    train = np.full(10,initial)
    mixed = passage = lo = hi = initial
    remainder = 0.
    full = []
    low = np.inf

    def monitor_salt(step, q, *_):
        nonlocal mixed,passage,lo,hi,remainder,low
        if step == i:
            return
        assert step == i+1+len(full)
        for part in (q.c,q.cn,q.cp):
            assert np.isfinite(part).all()
            low = min(low, float(part.min()))
        first = float(q.channel_conc(l)[0])
        flow = float(w.flow[step,k,1])
        downstream = q.at(l, VIRTUAL_LENGTH)
        donor = float(q.channel_conc(k)[-1]) if flow > 0 else first
        lo, hi = min(lo,donor), max(hi,donor)
        volume = float(w.volume[step,l]) * VIRTUAL_LENGTH / g.net.length[l]
        activity = settings[step-i-1,7]
        assert 0<=activity<=1 and volume>0
        d = flow*g.dt/volume
        mixed += -np.expm1(-abs(d))*(donor-mixed)
        passage += -np.expm1(-abs(d)/(.07+.93*activity))*(donor-passage)
        remainder = max(remainder, move(train,d,donor))
        assert min(mixed,passage,train.min())>=lo-1e-7
        assert max(mixed,passage,train.max())<=hi+1e-7
        full.append([downstream,first,mixed,passage,train[-1]])

    rr,y,_,b = rt.qd.run(w,src,g,i,last,obs,every=3,start=tr,tally=monitor_salt)
    check = rt.validate(c,st,proof,rr,y,b,low)
    assert remainder < 1e-12
    full = np.asarray(full)[2::3]
    np.testing.assert_allclose(other,full[:,0],atol=1e-5,rtol=0)
    with np.load(TR/(c+"-margin.npz")) as ref:
        err = float(np.max(abs(ref["y"]-y)))
        assert err <= 1e-5
    result = np.column_stack([y[:,j],full])
    if retain:
        # Supplemental verification only. Do this before reading any observations.
        np.savez_compressed(MC/(c+"-samples.npz"), t=clock[rr],y=result,names=NAMES)
    with np.load(rt.PRIOR/(c+"-observed.npz")) as p:
        np.testing.assert_array_equal(clock[rr],p["t"])
        measured,hold = p["actual"][:,j],p["hold"][j]
    hours=(clock[rr]-clock[i])/3600
    receipt = dict(numerics=check,reference_max=err,train_residual=remainder,bands={})
    for horizon,(low,high) in BANDS.items():
        ok=(hours>low)&(hours<=high)&np.isfinite(measured)
        d=receipt["bands"][horizon]={"n":ok.sum()}
        if ok.sum()<24:
            continue
        for col,name in enumerate(NAMES):
            z = result[ok,col]
            obs0 = measured[ok]
            r = d[name] = stats(result[:,col], measured, ok)
            for ref in (0,1):
                base = result[ok,ref]
                influence = np.argmax(abs((z-obs0)**2-(base-obs0)**2))
                keep = np.arange(len(z))!=influence
                def delta(u,x,y):
                    return np.sqrt(np.mean((x-u)**2))-np.sqrt(np.mean((y-u)**2))
                r[NAMES[ref]+"_stress_delta"] = [delta(obs0*f,z,base) for f in (.97,1.03)] + [
                    delta(obs0[keep], z[keep], base[keep])]
        if np.isfinite(hold):
            d["holding"] = stats(np.full(len(measured),hold),measured,ok)
    return receipt


def main():
    checks()
    rows={}
    for c in CASES:
        rows[c] = reproduce(c)
        print(c, [round(rows[c]["bands"]["whole"][k]["rmse"],1) for k in NAMES],flush=True)
    save("lock-detail.json",rows)
    summary={}
    for n in NAMES:
        whole = [r["bands"]["whole"] for r in rows.values()]
        late = [r["bands"]["week2"] for r in rows.values()]
        bands = [d for r in rows.values() for d in r["bands"].values() if d["n"]>=24]
        report=summary[n]=dict(
            rmse=np.mean([r[n]["rmse"] for r in whole]),
            mae=np.mean([r[n]["mae"] for r in whole]),
            bias=np.mean([r[n]["bias"] for r in whole]),
            week2=np.mean([r[n]["rmse"] for r in late]),
            beats_hold=sum(r[n]["rmse"]<r["holding"]["rmse"] for r in whole if "holding" in r),
            pairs_hold=sum("holding" in r for r in whole))
        for key in NAMES[:2]:
            report["against_"+key]=dict(
                wins=sum(r[n]["rmse"]<r[key]["rmse"] for r in whole),
                robust=sum(max(r[n][key+"_stress_delta"])<0 for r in whole),
                worst_band=max(r[n]["rmse"]/r[key]["rmse"]-1 for r in bands))
        if n not in NAMES[:2]:
            report["passed"]=all(
                report["against_"+k]["wins"] > len(whole)/2 and
                report["against_"+k]["worst_band"] <= .05 and
                all(report[v]<summary[k][v] for v in ("rmse","mae","week2")) and
                report["beats_hold"]>=summary[k]["beats_hold"] for k in NAMES[:2])
    save("lock-summary.json",summary)


if __name__=="__main__":
    main()
