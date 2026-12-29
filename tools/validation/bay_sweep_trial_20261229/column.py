"""A delayed shear response to the drag implied by the fitted horizontal tide."""
import numpy as np
from scipy.signal import lfilter
from vector import norm, turn, bodies, bands, matrix


def tide(t, x, minutes):
    """Evaluate the earlier interaction regression anywhere on its astronomical clock."""
    grid = np.r_[t, minutes]
    n = len(t)
    ok = np.isfinite(x).all((1, 2))
    y = x.mean(1)
    (m1,m2),(s1,s2),_ = bodies(grid)
    estimates = []
    def weights(fit):
        scale = np.sqrt(np.mean(norm((fit[:n].mean(1)-y)[ok])**2))
        return 1/np.hypot(norm(fit.mean(1)),scale),scale
    for a,day,semi in [(bands([m1,m2,s1,s2]),[0,2],[1,3]),
                       (matrix(grid-grid[0]),[2,3,6],[0,1,5])]:
        k = a.shape[1]//2
        b = np.linalg.lstsq(a[:n][ok],y[ok],rcond=None)[0]
        z = (a[:,1:k+1]+1j*a[:,1+k:])[:,:,None]*(b[1:k+1]-1j*b[1+k:])
        d,q = z[:,day].sum(1),z[:,semi].sum(1)
        u,v = a@b,z.sum(1).imag
        D = np.column_stack([a,bands([(d*q).sum(1),(q*q).sum(1)])[:,1:],
                             u*norm(u)[:,None],v*norm(v)[:,None],
                             bands([(turn(d)*q).sum(1)])[:,1:]])
        def solve(w):
            lhs=(D[:n]*w)[ok]
            rhs=(x.reshape(n,4)*w)[ok]
            coeff,_,rank,s=np.linalg.lstsq(lhs,rhs,rcond=None)
            assert rank==D.shape[1] and s[0]/s[-1]<1.e8
            return (D@coeff).reshape(len(grid),2,2)
        straight=solve(1.)
        estimates.append([straight,solve(weights(straight)[0][:n,None])])
    plain,slow=np.mean(estimates,axis=0)
    w,s=weights(plain)
    return (plain+(slow-plain)*(w*s)[:,None,None]**2)[n:]


PERIOD=60*12.4206


def lag(x,tau):
    a=-np.expm1(-1/tau)
    y=lfilter([a],[1.,a-1.],x,axis=0)
    assert np.max(norm(y)) <= np.max(norm(x)) + 1.e-12
    return y


def modes(n):
    odd=1+2*np.arange(n)
    k=odd*np.pi/2
    # Mean forcing coefficient times lower-minus-upper half integral,
    # multiplied by the steady gain of the vertical diffusion operator.
    w=(1-2*np.cos(k/2)+np.cos(k))/k**4
    return w/w.sum(),PERIOD/(2*np.pi*odd**2)


def delays(u):
    s=norm(u)[:,None]
    d=u*s
    result={"carry": lag(d,PERIOD/16)-d,
            "speed": u*(lag(s,PERIOD/16)-s),
            "direction": (lag(u,PERIOD/16)-u)*s}
    for n,k in [(8,"column"),(16,"fine")]:
        w,taus=modes(n)
        assert abs(w.sum()-1.)<1.e-13
        result[k]=sum(a*lag(d,tau) for a,tau in zip(w,taus))-d
    return result


def half(x):
    return .5*(x[:,0]-x[:,1])


def correct(inputs,ii,err,ok):
    out={}
    for k,z in inputs.items():
        b,_,rank,s=np.linalg.lstsq(z[ii][ok],err[ok],rcond=None)
        assert rank==2 and s[0]/s[-1]<1.e8
        out[k]=z@b
    return out


def check():
    u=np.zeros((12000,2))
    u[:]=[.45,-.61]
    constant=max(abs(z[-1]).max() for z in delays(u).values())
    assert constant<1.e-12
    t=np.arange(len(u))*2*np.pi/PERIOD
    u=np.stack([.5*np.sin(t),.23*np.cos(t)+.13*np.sin(2*t)],1)
    i=np.arange(0,9000,6)
    ok=np.ones(len(i),dtype=bool)
    err=turn(u[i])*.01+.015*u[i]
    expected=correct(delays(u),i,err,ok)
    symmetry=0.
    for m in (np.array([[.8,-.6],[.6,.8]]),np.diag([-1.,1.])):
        trial=correct(delays(u@m),i,err@m,ok)
        symmetry=max(symmetry,max(abs(trial[k]-v@m).max() for k,v in expected.items()))
    assert symmetry<1.e-10
    return dict(constant=float(constant),symmetry=float(symmetry))


def add(t,x,at,p,checks):
    grid=np.arange(at[0]-30*1440,at[-1]+1)
    assert (grid[-len(at):]==at).all() and t.min()>=grid[0]+2*1440
    baseline=tide(t,x,grid)
    ref=p["interact"]
    diff=np.max(abs(baseline[-len(at):]-ref))
    assert diff<1.e-10, diff
    ii=t-grid[0]
    ok=np.isfinite(x).all((1,2))
    extra=correct(delays(baseline.mean(1)),ii,half(x-baseline[ii]),ok)
    closure=0.
    for k,z in extra.items():
        delta=z[-len(at):]
        p[k]=ref+np.stack([delta,-delta],axis=1)
        closure=max(closure,abs(p[k].mean(1)-ref.mean(1)).max())
    assert closure<1.e-12
    truncation=np.sqrt(np.mean(norm(half(p["column"]-p["fine"]))**2))
    checks.update(closure=float(closure),reference=float(diff),truncation=float(truncation))
