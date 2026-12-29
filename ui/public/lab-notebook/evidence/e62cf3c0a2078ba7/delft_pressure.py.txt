"""Radial head offsets and finite-distance, steady pressure adjustment."""
from math import exp,log,pi,sqrt
import json
import numpy as np

from marsh import HERE,save,sha

SOURCE=HERE/"delft-observations.json"
GEOM=json.loads(SOURCE.read_bytes())
G=9.80665
W=GEOM["width"]
ARM=W/2-GEOM["bank_inset"]
METHODS=("none","local","outside","half","radial","vortex","gravity","causal")
REFERENCE=GEOM["depth"]
POSITIONS=GEOM["readings"]


def modal(width,speed,depth,offset,n=192):
    """Amplitudes and kernels for a unit of signed local curvature."""
    f=speed*speed/(G*depth)
    if f>=1:raise ValueError("subcritical response only")
    if abs(offset)>width/2:raise ValueError("outside channel")
    j=np.arange(n)
    b=(2*j+1)*pi/width
    length=sqrt(1-f)/b
    amplitude=4*speed**2*(-1.)**j*np.sin(b*offset)/(G*width*b*b)
    return amplitude,length


def integral(x,length):
    """Convolution of a unit rising step with the normalized two-sided kernel."""
    a=.5*np.exp(-abs(x)/length)
    return 1.-a if x>0 else a


def plateau(x,L,length):
    return integral(x,length)-integral(x-L,length)


def law(kind,s,R,U,H,W,arm,n=192):
    """Offset relative to the center. s measured from the beginning of the arc."""
    L=pi*abs(R)
    p=U**2/G
    if kind=="none" or not U:return 0.
    if kind=="gravity":
        a,ls=modal(W,U,H,arm,n)
        return float(np.dot(a,plateau(s,L,ls)))/R
    if kind=="causal":
        x=(s if U>0 else L-s)
        scale=abs(U)*W/sqrt(G*H)
        def step(z):return 1.-exp(-z/scale) if z>0 else 0.
        return arm*p/R*(step(x)-step(x-L))
    cap=np.isclose(s,0,rtol=0,atol=1.e-10) or np.isclose(s,L,rtol=0,atol=1.e-10)
    inside=s>0. and s<L
    multiplier=float(inside or cap)
    if cap:
        if kind=="outside":multiplier=0.
        if kind=="half":multiplier=.5
    if kind=="radial":
        return p*log(1+arm/R)*multiplier
    if kind=="vortex":
        C=U*W/log((R+W/2)/(R-W/2))
        return C*C/(2*G)*(R**-2-(R+arm)**-2)*multiplier
    assert kind in ("local","half","outside")
    return arm*p/R*multiplier


def sections(r):
    for t in POSITIONS:
        a=t["angle_deg"]
        s=pi*r*a/180 if a is not None else pi*r+t["straight_after_m"]
        yield s,t


def checks(R,U,H):
    L=pi*R
    places=[-6.,-.2,L+6.,*list(x for x,r in sections(R))]
    out={}
    for x in places:
        def test(arm=ARM,r=R,u=U,n=192):
            return law("gravity",x,r,u,H,W,arm,n)
        value=test()
        a,l=modal(W,U,H,ARM,192)
        scale=2*U*U*ARM/G/R
        uniform=abs(2*a.sum()/R-scale)
        diffs=dict(curve_sign=abs(value+test(r=-R)),same_reversed=abs(value-test(u=-U)),
            reflected=abs(value+test(arm=-ARM)),rest=abs(test(u=0.)),
            resolution=2*abs(value-test(n=384)),uniform=uniform)
        if x in (-6.,L+6.):diffs["tail"]=abs(2*value)
        if x==0.:
            u2=test(u=.5*U)
            diffs["scale"]=abs(4*u2-value)
        for key,v in diffs.items():out[key]=max(out.get(key,0.),v)
    try:
        modal(W,2*sqrt(G*H),H,ARM)
        raise AssertionError("accepted a supercritical state")
    except ValueError:pass
    return dict(differences_m=out,passed=all(v<(1.e-5 if key in ("uniform","tail","resolution") else 1.e-8)
                                           for key,v in out.items()))


def summary(rows):
    def error(k):
        e=np.array([r[k] for r in rows])*1000
        return dict(rmse=np.sqrt(np.mean(e*e)),mae=np.mean(abs(e)),bias=np.mean(e),
                    maximum=max(abs(e)))
    return dict(transverse=error("miss"),outer=error("miss_outer"),inner=error("miss_inner"),
                within=sum(r["within"] for r in rows),count=len(rows))


def compare(kind,r,u,h):
    values=[]
    for x,row in sections(r):
        a=law(kind,x,r,u,h,W,-ARM)
        b=law(kind,x,r,u,h,W,ARM)
        miss=b-a-row["rise_m"]
        values.append(dict(section=row["section"],s=x,rise=b-a,inner=-a,outer=b,miss=miss,
                      miss_outer=b-row["outer_from_center_m"],miss_inner=-a-row["center_from_inner_m"],
                      within=bool(abs(miss)<=row["uncertainty_m"])))
    z=np.array([t["rise"] for t in values])
    y=np.array([t["rise_m"] for t in POSITIONS])
    scale=z[1:4].mean()
    tested=dict(positive=all(t>0 for t in z[:5]),
           start_end=bool(scale>0 and all(.25<=z[j]/scale<=.75 for j in (0,4))),
           mean=bool(abs(scale/y[1:4].mean()-1)<.25),
           interior=bool(max(abs(z[1:4]-y[1:4]))<.003),
           straights=bool(max(abs(z[5:]-y[5:]))<.002))
    return dict(rows=values,all=summary(values),without_axis=summary(values[1:]),
           interior=summary(values[1:4]),ends=summary([values[0],values[4]]),
           exit=summary([values[4]]),downstream=summary(values[5:]),acceptable=tested)


def evaluate():
    output={}
    for r in (4.25,5.1):
        for depth in (1.,1.05,1.1,.95):
            for q in (.189,.190):
                h=REFERENCE*depth
                u=q/(W*h)
                numerical=checks(r,u,h)
                compare_all={k:compare(k,r,u,h) for k in METHODS}
                for k,item in compare_all.items():
                    baseline=min(compare_all[x]["all"]["transverse"]["rmse"] for x in ("none","local"))
                    item["acceptable"]["beats"]=bool(item["all"]["transverse"]["rmse"]<baseline)
                    item["passes"]=all(item["acceptable"].values()) and numerical["passed"]
                tag=f"R{r}-H{depth}-Q{q}"
                output[tag]=dict(radius=r,depth=h,speed=u,q=q,check=numerical,cases=compare_all)
    counts={}
    for k in METHODS:
        counts[k]=sum(c["cases"][k]["passes"] for c in output.values())
    print("qualified",counts)
    key=next(iter(output))
    for k,r in output[key]["cases"].items():
        print(k,round(r["all"]["transverse"]["rmse"],4),r["all"]["within"],r["passes"])
    save("delft-pressure.json",dict(source=sha(SOURCE),nominal=key,units="mm in summary. Individual values in SI.",
                                 counts=counts,series=output))


if __name__=="__main__":evaluate()
