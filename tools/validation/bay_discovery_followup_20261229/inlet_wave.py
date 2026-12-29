"""Linearized tide between two prescribed stage harmonics, without assimilating the gauge."""
import numpy as np

from inlet_inputs import BANDS, CASES, MODELS, OMEGA, inlet_tables, read, save, surveys

G = 9.80665
FT = .3048


def vector(row):
    tide = row["tide"]
    assert tide["lag_minutes"] is not None
    return FT*tide["simulated_ft"]*np.exp(1j*OMEGA*tide["lag_minutes"]*60.)


def basis():
    weights, rows = inlet_tables()
    left, right, true, old, scale = [], [], [], [], []
    omitted = 0.
    archive = {a: read("discovery-"+a+"-coverage")["flow"] for a in ("complete","inertia-full")}
    # All phasors of the same instrument, date and band have the same
    # observed reference angle. Do not subtract phases of different gauges.
    for band in BANDS:
        for arm in MODELS:
            for c in CASES:
                records = {k:rows[c][k]["DBI"][band]["by_arm"][arm] for k in weights}
                assert len({r["pairs"] for r in records.values()}) == 1
                x = float(records["profile"]["tide"]["observed_ft"])
                assert all(abs(r["tide"]["observed_ft"]-x)<1.e-10 for r in records.values())
                l, r = vector(records["exterior"]), vector(records["interior"])
                for key in ("profile","minus50","plus50"):
                    e = abs(vector(records[key])-(l+(r-l)*weights[key]))/FT
                    omitted = max(omitted, e)
                    assert e < 1.e-6
                left.append(l)
                right.append(r)
                true.append(x*FT)
                old.append(vector(records["profile"]))
                y = archive["inertia-full" if arm=="rline" else "complete"][c][arm]["east"]
                scale.append(max(abs(y["minimum"]),abs(y["maximum"])))
    return tuple(np.asarray(a) for a in (left,right,true,old,scale)), omitted


def solve(g, n, L, R):
    """Integrate harmonic continuity from the outer end. Solve Q0 from the second stage.

    The midpoint quadrature advances the storage part of Q exactly for the current
    piecewise-linear stage. Update friction and the pressure gradient by relaxation.
    Axes are independent records by channel interval. No endpoint value is fitted.
    """
    edges,B,A,radius,station = g
    step = np.diff(edges)
    dist = .5*(edges[:-1]+edges[1:])
    target = (R-L)[:,None]
    level = L[:,None]+target*(dist/edges[-1])
    q = np.zeros_like(level)
    for count in range(1,121):
        dq = 1j*OMEGA*B*level*step
        storage = np.cumsum(dq,axis=1) - .5*dq
        rate = 8./(3.*np.pi)*G*n*n*abs(q)/(A*radius**(4./3.))
        z = (1j*OMEGA-rate)/(G*A)*step
        q0 = (target - np.sum(z*storage,axis=1,keepdims=True))/z.sum(axis=1,keepdims=True)
        current = q0+storage
        head = z*current
        H = L[:,None]+np.cumsum(head,axis=1)
        assert np.isfinite(H).all() and np.isfinite(current).all()
        center = H-.5*head
        residual = np.maximum(np.abs(center-level).max(axis=1)/np.maximum(.01,np.abs(center).max(axis=1)),
                         np.abs(current-q).max(axis=1)/np.maximum(.01,np.abs(current).max(axis=1)))
        if residual.max()<1.e-8:
            break
        level = .6*center+.4*level
        q = .6*current+.4*q
    closure = abs(H[:,-1]-R)
    assert closure.max() < 1.e-6
    f = np.clip((station-edges[:-1])/step,0.,1.)
    point = L+(head*f).sum(axis=1)
    depth = A/B
    ratio = (abs(center)/depth).max(axis=1)
    froude = (abs(current)/A/np.sqrt(G*depth)).max(axis=1)
    return dict(value=point, gap=closure, residual=residual, iterations=count,
                 depth=ratio, froude=froude, flux=abs(q0[:,0]))


def synthetic():
    length, width, depth = 600., 80., 2.
    area = width*depth
    x = 280.
    k = OMEGA/np.sqrt(G*depth)
    v = np.ones(300)
    g = np.linspace(0.,length,301), v*width, v*area, v*(area/(width+2.*depth)), x
    left = np.array([1.,0.],complex)
    result = solve(g,0.,left,left*np.cos(k*length))
    residual = abs(result["value"][0]-np.cos(k*x))
    assert residual<1.e-6 and result["value"][1]==0 and result["residual"].max() < 1.e-6
    return dict(uniform_gap_m=residual, still=abs(result["value"][1]))


def statistics(result, obs, scale, center):
    error = abs(result["value"]-obs)/FT
    misfit = (result["value"]-obs)/FT
    amplitude = (abs(result["value"])-obs)/FT
    flux = result["flux"]/scale
    controls = dict(closure_m=result["gap"].max(), residual=result["residual"].max(),
                    iterations=result["iterations"], max_froude=result["froude"].max(),
                    max_relative_amplitude=result["depth"].max(), max_flux_ratio=flux.max())
    def by(a):return a.reshape(len(BANDS),len(MODELS),len(CASES))
    summary,detail = {},{}
    for i,band in enumerate(BANDS):
        section=summary[band]={}
        for j,arm in enumerate(MODELS):
            block=section[arm]={}
            p = by(error)[i,j]
            base = by(error)[i,0]
            earlier=by(center)[i,j]
            failed=(result["residual"]>=1.e-6)|(result["depth"]>=1.)|(result["froude"]>=1.)
            block.update(mean_ft=p.mean(), prior_ft=earlier.mean(),
                 gain_vs_distance=int((p<earlier-1.e-10).sum()), gain_vs_matching_base=int((p<base-1.e-10).sum()),
                 veto_vs_distance=int((p>1.05*earlier).sum()), veto_vs_matching_base=int((p>1.05*base).sum()),
                 mean_abs_amplitude_ft=np.abs(by(amplitude)[i,j]).mean(),
                 outside_small_signal=int(by(failed)[i,j].sum()), above_modeled_peak=int((by(flux)[i,j]>1.).sum()))
            detail[band+"/"+arm]={k:by(x)[i,j] for k,x in dict(error_ft=error,prior_ft=center,
                real_ft=misfit.real,imag_ft=misfit.imag, amplitude_ft=amplitude, nearby_rate_ratio=flux,
                amplitude_depth=result["depth"],froude=result["froude"],residual=result["residual"]).items()}
    return dict(controls=controls,bands=summary),detail


def main():
    checks=synthetic()
    (l,r,obs,old,scale),checks["omitted_ft"]=basis()
    distance=abs(old-obs)/FT
    summaries,archive,skipped,reference = {},{},{},{}
    for label,(g,receipt) in surveys(False):
        if g is None:
            skipped[label]=receipt
            continue
        for n in (0.,.020,.025,.035):
            key=label+"_"+str(n)
            solution=solve(g,n,l,r)
            summary,record=statistics(solution,obs,scale,distance)
            summaries[key]=summary
            if label in ("center-1.0","fine"):
                archive[key]=record
            if label=="center-1.0":
                reference[n]=solution["value"]
                print(key,summary["controls"],[round(float(x["mean_ft"]),5) for x in summary["bands"]["whole"].values()])
            if label=="fine":
                checks["resolution_ft_"+str(n)]=abs(reference[n]-solution["value"]).max()/FT
    save("wave-summary",dict(geometry_skips=skipped,verification=checks,results=summaries))
    save("wave-by-case",dict(dates=CASES,records=archive))


if __name__ == "__main__":
    main()
