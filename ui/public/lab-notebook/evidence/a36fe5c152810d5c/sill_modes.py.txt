"""Linear stability test for variable wave-step cycles, independent of the flume outcome."""
import math
import numpy as np

from sill_pressure import FLOW
from marsh import save

G=9.81
DX=.1
INTERVALS=(10,12,15,20,30,40)
SPEEDS=(0.,.13,.20,.30)
DEPTHS=(1.,.95,1.05,1.20)
VARIANTS=("original","equal","half","both")
THRESHOLD=1.000001


def sequence(host,depth,umax,kind):
    wave=math.sqrt(G*depth)
    cap=(.25 if kind in ("half","both") else .5)*DX/(umax+wave)
    steps=[]
    t=0.
    while t<host-1.e-9:
        remaining=host-t
        a=remaining/math.ceil(remaining/cap) if kind in ("equal","both") else min(remaining,cap)
        assert a>0 and a<=cap+1.e-12
        t+=a
        steps.append(a)
    assert abs(t-host)<1.e-9
    return np.array(steps)


def growth(host,depth,speed,kind):
    sub=sequence(host,depth,speed,kind)
    omega=np.linspace(0.,2.*math.sqrt(2.*G*depth)/DX,2049)
    A=D=np.ones_like(omega)
    B=C=np.zeros_like(omega)
    for step in sub:
        v=omega*step
        C,D=C+v*A,D+v*B
        A,B=A-v*C,B-v*D
    np.testing.assert_allclose(A*D-B*C,1.,rtol=1.e-12)
    x=.5*abs(A+D)
    radius=np.where(x<=1.,1.,x+np.sqrt(np.maximum(0.,x**2-1.)))
    j=int(np.argmax(x))
    eigen=np.linalg.eigvals([[A[j],B[j]],[C[j],D[j]]])
    assert abs(max(abs(eigen))-radius[j])<2.e-7
    where=radius>THRESHOLD
    if kind in ("equal","both"):
        assert np.ptp(sub)<=1.e-12 and not np.any(where)
    return dict(peak=radius[j],peak_frequency=omega[j] if where.any() else None,
                equal=bool(np.ptp(sub)<=1.e-12),substeps=sub.tolist(),
                unstable=int(where.sum()),fraction=where.mean())


def main():
    h=FLOW["1"][1]
    primary={str(t):{str(f):{str(s):{kind:growth(1/t,h*f,s,kind) for kind in VARIANTS}
                  for s in SPEEDS} for f in DEPTHS} for t in INTERVALS}
    scan={str(dt):{k:growth(dt/1000,h,.13,k) for k in VARIANTS} for dt in range(10,201)}
    note={}
    for k in VARIANTS:
        sel=[int(t) for t,r in scan.items() if r[k]["unstable"]]
        main_cases=[primary[str(10)][str(f)][str(s)][k] for f in DEPTHS for s in SPEEDS]
        ref=primary["10"]["1.0"]["0.13"][k]
        note[k]=dict(primary=ref,host_variations=sum(r["unstable"]>0 for r in main_cases),
             count=len(sel),first_ms=min(sel) if sel else None,
             peak=max(r[k]["peak"] for r in scan.values()))
        print(k,note[k])
    save("sill-modes.json",dict(dx=DX,depth=h,speeds=SPEEDS,samples=2049,threshold=THRESHOLD,
         summary=note,frequencies_hz=primary,host_ms=scan))


if __name__=="__main__":main()
