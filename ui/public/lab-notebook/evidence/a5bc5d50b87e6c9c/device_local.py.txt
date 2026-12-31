"""Isolate an existing gate equation using previously sealed pairs of prescribed levels."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from control import CASES,DAYS,digest
from mapped import surface
from overflow import CREST,FACTOR,LENGTH,G,ideal
from gate_check import write

K = float(LENGTH*FACTOR*np.sqrt(2.*G))
FOLDER = Path(__file__).resolve().parent
SECTION = FOLDER.parent/"prospect_control_section_20261231"
METHODS = ("squared_1000","squared_10000","squared_local",
           "direct_1000","direct_10000","direct_local","guarded_local","bisect_local")
RATE_LIMIT = 1.e-7


def law(river,basin):
    """Positive is into the wetland. Return M, dM/db and the derivative of M|M|."""
    u,v = np.maximum(river-CREST,0.),np.maximum(basin-CREST,0.)
    delta = u-v
    h = np.maximum(u,v)
    root = np.sqrt(abs(delta))
    flow = np.sign(delta)*K*h*root
    # For the squared equation an equal wet pair has a finite derivative.
    square = np.where(v>0.,-K**2*(h*h+2.*h*np.maximum(v-u,0.)),0.)
    derivative = np.divide(square,2.*abs(flow),out=np.zeros_like(flow),where=flow!=0.)
    derivative = np.where((h>0.) & (delta==0.),-np.inf,derivative)
    return flow,derivative,square,h,delta


def score(q,river,basin):
    expected,_,_,high,head = law(river,basin)
    wet = high>0.
    dry_error = ~wet & (abs(q)>1.e-4)
    direction = (q*head<0.) & (abs(q)>1.e-4)
    implied = np.divide(q*abs(q),(K*high)**2,where=wet,out=np.zeros_like(q))
    discrepancy = abs(implied-head)
    invalid = ~np.isfinite(q) | direction | dry_error | (discrepancy>.0002)
    direct = abs(q-expected)
    return ~(invalid | (direct>RATE_LIMIT)),invalid,direction,discrepancy,direct


def bracket(a,b,q0,slope):
    limit = law(a,b-slope*q0)[0]
    return np.minimum(limit,0.),np.maximum(limit,0.)


def reference(a,b,q0,slope):
    lo,hi = bracket(a,b,q0,slope)
    for _ in range(72):
        q = (lo+hi)/2.
        y = law(a,b+slope*(q-q0))[0]
        lo,hi = np.where(q<y,q,lo),np.where(q>=y,q,hi)
    return (lo+hi)/2.


def solve(a,b,q0,slope,method):
    kind,tol = method.split("_")
    local = tol=="local"
    lo,hi = bracket(a,b,q0,slope)
    q = np.clip(q0,lo,hi) if kind=="guarded" else q0.copy()
    if kind=="bisect":
        q = (lo+hi)/2.
    iterations = np.zeros(len(q),dtype=int)
    done = np.zeros(len(q),dtype=bool)
    for _ in range(40):
        basin = b+slope*(q-q0)
        if local:
            done |= score(q,a,basin)[0]
        if np.all(done):
            break
        iterations[~done] += 1
        goal,prime,gradient,high,_ = law(a,basin)
        if kind in ("guarded","bisect"):
            lo = np.where(q<goal,q,lo)
            hi = np.where(q>=goal,q,hi)
        if kind=="squared":
            jac = 2.*np.maximum(np.maximum(abs(q),abs(goal)),.001)-slope*gradient
            candidate = q-(q*abs(q)-goal*abs(goal))/jac
            candidate = np.where(high>0.,candidate,0.)
        elif kind=="bisect":
            candidate = (lo+hi)/2.
        else:
            slope_term = np.multiply(slope,prime,out=np.zeros_like(prime),where=slope!=0.)
            candidate = q-(q-goal)/(1.-slope_term)
            fallback = ~np.isfinite(prime) | ~np.isfinite(candidate)
            if kind=="guarded":
                fallback |= (candidate<lo) | (candidate>hi)
            candidate = np.where(fallback,(lo+hi)/2.,candidate)
        current = np.where(done,q,candidate)
        if not local:
            done |= (abs(current-q)<1.e-4*float(tol)) & (abs(slope*(current-q))<1.e-4)
        q = current
    valid,bad,opposed,head,diff = score(q,a,b+slope*(q-q0))
    if local:
        done |= valid
    return q,iterations,done,valid,bad,opposed,head,diff


def run_one(a,b,flex):
    expected,_,high,_,_ = ideal(a,b,CREST)
    np.testing.assert_allclose(expected,law(a,b)[0],rtol=1.e-13,atol=1.e-12)
    active = high>0.
    seed = np.r_[0.,expected[:-1]]
    slope = (0.6*300./np.interp(b,*surface(0,"tidal"))) if flex else np.zeros_like(b)
    ref = reference(a,b,seed,slope)
    ref_status = score(ref,a,b+slope*(ref-seed))
    for method in METHODS:
        q,n,ok,passed,bad,opposed,head,delta = solve(a,b,seed,slope,method)
        discrepancy = abs(q-ref)
        yield dict(mode="responsive" if flex else "fixed",method=method,steps=len(a),
                   wet_steps=int(active.sum()),dry_changes=int((active[1:]!=active[:-1]).sum()),
                   iterations=int(n.sum()),peak_iterations=int(n.max()),unfinished=int((~ok).sum()),
                   pressure_or_sign=int(bad.sum()),opposed=int(opposed.sum()),
                   false_stops=int((ok&~passed).sum()),failed=int((~passed).sum()),
                   oracle_failed=int((~ref_status[0]).sum()),outside_reference=int((discrepancy>RATE_LIMIT).sum()),
                   peak_head_m=float(head.max()),peak_law_m3s=float(delta.max()),
                   peak_reference_m3s=float(discrepancy.max()),
                   absolute_law_m3=float(delta.sum()*300.),absolute_reference_m3=float(discrepancy.sum()*300.))


def main(raw,out):
    inventory = json.loads((SECTION/"support.json").read_bytes())
    with (SECTION/"signals.csv").open() as f:
        rows = list(csv.DictReader(f))
    samples = []
    for code in ("crest","fine","very_fine"):
        for d in DAYS:
            key = d+"-"+code
            item = inventory[key]
            assert digest(raw/(key+".json"))==item["audit"]
            if not item["complete"]:
                continue
            path = raw/(key+"-heads.npz")
            assert digest(path)==item["sha256"]
            with np.load(path,allow_pickle=False) as f:
                np.testing.assert_array_equal(f["t"],np.arange(CASES[d]["issue"]+300,CASES[d]["last"]+1,300))
                a,b = f["river"],f["wetland"]
            earlier, = [row for row in rows if row["day"]==d and row["method"]==code and row["period"]=="all"]
            q,_,high,_,_ = ideal(a,b,CREST)
            assert (high>0.).sum()==int(earlier["active"])
            for sign,name in ((1.,"gate_in"),(-1.,"gate_out")):
                np.testing.assert_allclose(300.*np.maximum(sign*q,0.).sum(),float(earlier[name]),rtol=1.e-12)
            for flex in (False,True):
                for r in run_one(a,b,flex):
                    samples.append(dict(day=d,host=code,accepted_host=item["passed"],**r))
    assert len(samples)==17*2*len(METHODS)
    out.mkdir(mode=0o700)
    write(out/"rates.csv",samples)


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
