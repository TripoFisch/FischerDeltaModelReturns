"""Compute exact FOURPT geometric transfers and independently inspect native water."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np
import fdmr_py

from control import ARCHIVE,CASES,DAYS,origin
from fdmr_plugins.dsm2 import network
from gate_check import write
from mesh_geometry import (CHANNELS,QUERY,SCHEMES,REFERENCE,REFINE,KNOTS,section,cuts,
                           digest,read,surveys,topology,values)
import mesh_geometry as mesh
import section_scan

HERE = Path(__file__).resolve().parent
SOURCE = mesh.HERE
MODES = ("legacy","continuous","block")


def quadrature(size):
    assert size>=3 and size%2==1
    result = np.full(size,2.)
    result[0] = result[-1] = 1.
    return result/result.sum()


def basis(intervals,multiple,method):
    n = intervals*multiple*2+1
    k = intervals*2+1
    if method=="continuous":
        donor = np.linspace(0.,1.,k)
        sample = np.linspace(0.,1.,n)
        matrix = np.maximum(0.,1.-abs(sample[:,None]-donor[None,:])*(k-1))
    elif method=="block":
        # Positive overlap of cumulative quadrature fractions, no pressure fit.
        fine,coarse = quadrature(n),quadrature(k)
        a,b = np.r_[0.,np.cumsum(fine)],np.r_[0.,np.cumsum(coarse)]
        overlap = np.minimum(a[1:,None],b[None,1:])-np.maximum(a[:-1,None],b[None,:-1])
        matrix = np.maximum(0.,overlap)/fine[:,None]
        matrix[0] = matrix[-1] = 0.
        matrix[0,0] = matrix[-1,-1] = 1.
    else:
        raise ValueError(method)
    assert (matrix>=0.).all()
    np.testing.assert_allclose(matrix.sum(axis=1),1.,rtol=0.,atol=2.e-13)
    np.testing.assert_allclose(quadrature(n)@matrix,quadrature(k),rtol=0.,atol=2.e-13)
    return matrix


def mapping(net,site,rows,mode):
    if mode=="legacy":
        return mesh.mapping(net,site,rows)
    with (patch.object(mesh,"quadrature",quadrature),
          patch.object(mesh,"distribute",lambda n,k:basis(n,k,mode))):
        return mesh.mapping(net,site,rows)


def volume(length,profiles,levels):
    """Reconstruct native volume from each tabulated cross section and exact slope."""
    profile = np.asarray(profiles,dtype=float)
    z,w = profile[:,0],profile[:,1]
    assert np.all(z==z[0]) and len(z)==2*len(levels)-1
    eta = np.empty(len(z))
    eta[::2] = levels
    eta[1::2] = .5*(levels[1:]+levels[:-1])
    assert eta.min()>z[0,0] and eta.max()<z[0,-1]
    clipped = np.minimum(z[0,1:],eta[:,None])
    change = np.maximum(0.,clipped-z[0,:-1])
    slope = np.diff(w,axis=1)/np.diff(z[0])
    areas = ((w[:,:-1]+.5*change*slope)*change).sum(axis=1)
    assert (areas>0.).all()
    return float(length*(quadrature(len(z))@areas))


def native(length,n,profile,levels,rate):
    """A two-boundary isolated reach, read from the installed solver before any step."""
    boundary = [levels[0],levels[-1]]
    initial = (boundary,[(levels.tolist(),rate.tolist())],[])
    channel = (0,1,length,n,profile[::2])
    solver = fdmr_py.SaintVenant(2,[channel],[],[],[],initial,300.,1,.6,1.e-4,
                                [(i,[v]) for i,v in enumerate(boundary)],[],[],
                                midpoints=[profile[1::2]])
    record = np.asarray(solver.points(),dtype=float)
    assert len(record)==2*len(levels)+3
    np.testing.assert_array_equal(record[:len(levels)],levels)
    np.testing.assert_array_equal(record[len(levels):2*len(levels)],rate)
    answer = volume(length,profile,levels)
    assert abs(record[-1]-answer)/answer<=1.e-12
    return float(record[-1])


def transfer(length,old,new,initial):
    """Apply a smooth internal correction, preserving original nodes and end rates."""
    z,q = (np.asarray(x,dtype=float) for x in initial)
    assert len(z)==len(q)==len(old[1][::2])
    target = native(length,*old,z,q)
    x = np.linspace(0.,1.,len(new[1][::2]))
    before = np.linspace(0.,1.,len(z))
    zs = np.interp(x,before,z)
    qs = np.interp(x,before,q)
    raw = native(length,*new,zs,qs)
    adjustment = 0.
    if abs(raw-target)>1.e-10*target:
        # Each original solver point, including an internal height if present,
        # stays fixed. Only the new points can move.
        phase = x*(len(z)-1)
        shape = np.sin(np.pi*phase)**2
        shape[np.abs(phase-np.rint(phase))<1.e-12] = 0.
        left,right = -.02,.02
        def change(amount):
            return volume(length,new[1],zs+amount*shape)-target
        assert change(left)<=0.<=change(right)
        for _ in range(55):
            adjustment = .5*(left+right)
            if change(adjustment)>0.:
                right = adjustment
            else:
                left = adjustment
        zs += adjustment*shape
    actual = native(length,*new,zs,qs)
    assert abs(actual-target)<=target*1.e-8
    step = (len(zs)-1)//(len(z)-1)
    np.testing.assert_allclose(zs[::step],z,rtol=0.,atol=1.e-12)
    np.testing.assert_allclose(qs[::step],q,rtol=0.,atol=1.e-12)
    np.testing.assert_array_equal([zs[0],zs[-1],qs[0],qs[-1]],[z[0],z[-1],q[0],q[-1]])
    return (zs.tolist(),qs.tolist()),dict(initial_m3=target,unadjusted_m3=raw,stored_m3=actual,
                                          correction_m=adjustment,error=(actual-target)/target)

def uniform(site,all_cases,mode,length):
    before = all_cases["original"]
    old_width,old_perimeter = np.asarray(before[1])[:,1:].transpose(1,0,2)
    old = quadrature(len(old_width))
    for method,(n,profiles) in all_cases.items():
        widths,perimeters = np.asarray(profiles)[:,1:].transpose(1,0,2)
        wt = quadrature(len(widths))
        dw = float(abs(wt@widths-old@old_width).max())
        dp = float(abs(wt@perimeters-old@old_perimeter).max())
        for h in QUERY:
            target = float(length*(old@values(before[1],h)[1]))
            level = np.full(len(profiles[::2]),h)
            actual = native(length,n,profiles,level,np.zeros_like(level))
            yield dict(site=site,mode=mode,variant=method,level=h,width_error=dw,perimeter_error=dp,
                       target_m3=target,storage_m3=actual,relative=(actual-target)/target)


def reused(rows,source):
    for r,t in zip(rows,mesh.table(SOURCE/source),strict=True):
        for k,v in r.items():
            if isinstance(v,str):
                assert t[k]==v
            else:
                assert float(t[k])==v


def grade(base,out):
    net = mesh.fixed(base)
    fixed = read(SOURCE/"checks.json")
    starts = {}
    for d in DAYS:
        tf = base/ARCHIVE
        t = np.arange(6049)*300+CASES[d]["last"]-6048*300
        local,run = network.read(tf,origin(tf,t),2)
        starts[d] = {}
        for site,c in CHANNELS.items():
            assert section(net,site)==section(local,site)
            starts[d][site] = run.initial[1][local.channel_ids.index(c)]
    controls = {}
    report,trials,table,profiles = [],[],[],[]
    for mode in MODES:
        previous,retained = [],[]
        for site in CHANNELS:
            record = topology(net,site)
            assert record==fixed["arms"][site]["topology"]
            observed = surveys(site)
            samples = cuts(observed)
            train = [r for j,r in enumerate(samples) if (j+1)%3]
            reserve = [r for j,r in enumerate(samples) if not (j+1)%3]
            all_cases,a = mapping(net,site,samples,mode)
            split,b = mapping(net,site,train,mode)
            controls.setdefault(mode,{})[site] = dict(main=a,validation=b)
            report.extend(uniform(site,all_cases,mode,record["length"]))
            if mode=="legacy":
                assert a==fixed["arms"][site]["main"]
                assert b==fixed["arms"][site]["validation"]
                previous.extend(section_scan.summary(site,all_cases,observed))
                retained.extend(section_scan.missing(site,split,reserve))
                continue
            with patch.object(section_scan,"quadrature",quadrature):
                profiles.extend(dict(mode=mode,**r) for r in section_scan.summary(site,all_cases,observed))
            table.extend(dict(mode=mode,**r) for r in section_scan.missing(site,split,reserve))
            for day in DAYS:
                for key,pair in all_cases.items():
                    _,proof = transfer(record["length"],all_cases["original"],pair,starts[day][site])
                    trials.append(dict(mode=mode,site=site,variant=key,day=day,**proof))
        if mode=="legacy":
            reused(previous,"sections.csv")
            reused(retained,"withheld.csv")
    eligible = decisions(report,trials)
    manifest = {name:digest(SOURCE/name) for name in ("checks.json","sections.csv","withheld.csv")}
    assert not out.exists()
    out.mkdir(mode=0o700)
    proof = dict(transfers=controls,eligibility=eligible,source=manifest,
                 installed=digest(Path(fdmr_py.__file__)),weight=[.25,.5,.25])
    (out/"receipt.json").write_text(json.dumps(proof,allow_nan=False,indent=2)+"\n")
    for name,records in (("fixed_level",report),("starts",trials),("withheld",table),("sections",profiles)):
        write(out/(name+".csv"),records)
    print("Native storage eligibility",eligible)


def decisions(rows,sloped):
    decision = {}
    for mode in MODES:
        fixed = [r for r in rows if r["mode"]==mode]
        moved = [r for r in sloped if r["mode"]==mode]
        assert len(fixed)==len(CHANNELS)*len(SCHEMES)*len(QUERY)
        assert len(moved)==(0 if mode=="legacy" else len(CHANNELS)*len(SCHEMES)*len(DAYS))
        steady = all(abs(float(r["relative"]))<=1.e-8 and float(r["width_error"])<=1.e-10 and
                     float(r["perimeter_error"])<=1.e-10 for r in fixed)
        slope = all(abs(float(r["error"]))<=1.e-8 and abs(float(r["correction_m"]))<=.02 for r in moved)
        decision[mode] = bool(steady and slope and moved)
    return decision


def verify():
    record = read(HERE/"receipt.json")
    assert record["weight"]==[.25,.5,.25]
    for k,v in record["source"].items():
        assert digest(SOURCE/k)==v
    for s in CHANNELS:
        for mode in MODES[1:]:
            f = basis(KNOTS[s],REFINE[s],mode)
            np.testing.assert_allclose(quadrature(len(f))@f,quadrature(2*KNOTS[s]+1),rtol=1.e-12)
    controls = mesh.table(HERE/"fixed_level.csv")
    trials = mesh.table(HERE/"starts.csv")
    for key,rows,q,a,b in (("relative",controls,"target_m3","storage_m3","target_m3"),
                           ("error",trials,"initial_m3","stored_m3","initial_m3")):
        for r in rows:
            assert (float(r[a])-float(r[b]))/float(r[q])==float(r[key])
    assert decisions(controls,trials)==record["eligibility"]
    profiles = mesh.table(HERE/"sections.csv")
    blind = mesh.table(HERE/"withheld.csv")
    assert len(profiles)==640 and len(blind)==32
    for mode in MODES[1:]:
        for site in CHANNELS:
            ratio = record["transfers"][mode][site]["main"]["factor"]
            pan = {r["variant"]:float(r["drag"]) for r in profiles
                   if r["mode"]==mode and r["site"]==site and r["survey"]=="primary"
                   and float(r["stage"])==REFERENCE}
            for key,old in (("distributed","grid"),("equivalent","original")):
                np.testing.assert_allclose(pan[key]/pan[old],ratio)
    print("Rechecked legacy profile, two FOURPT transfers and all signed-volume controls.")


if __name__=="__main__":
    if len(sys.argv)==1:
        verify()
    else:
        grade(*(Path(p) for p in sys.argv[1:]))
