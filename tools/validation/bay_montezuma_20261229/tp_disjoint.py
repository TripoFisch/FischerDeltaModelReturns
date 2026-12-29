"""Meter incoming and outgoing terminal water in the original transport update."""
from contextlib import contextmanager as contextmanager
from hashlib import sha256
from unittest.mock import patch
import inspect,json,math,sys,textwrap

import numpy as np

import tp_matched as matched
import tp_pair_review as reviewer
import tp_resolution as solver
from tp_operator import projections
from marsh import MC,HERE,save,sha
from node197_geometry import normalize

transport=matched.transport
ARMS=("mterminal","mstir","msplit")
REF="mzero"


def fraction(a,q,h,v,r):
    assert q>=0. and h>0. and v>0. and 0.<r<=1.
    if a==REF:return 0.
    if a=="mterminal":return 1.
    if a=="msplit":return r
    assert a=="mstir"
    z=q*h/(v*r)
    return -math.expm1(-z)/z if z>0. else 1.


def analytic():
    results={}
    for a in (REF,*ARMS):
        errors=[]
        for u in (-2.,-.1,0.,.02,.1):
            for supply,cell in ((1500.,500.),(0.,0.),(0.,125.),(1600.,1600.)):
                Q=.1+max(-u,0.)
                D=Q-max(u,0.)
                I=(.1*supply+max(-u,0.)*cell)/Q
                v=1500.
                h=100.
                b=fraction(a,Q,h,v,.3)
                O=I+b*(cell-I)
                f=u*(O if u>0. else cell)
                correction=Q*(I-O)
                m=cell*v+h*(f+correction)
                gap=m+h*D*O-(v*cell+h*.1*supply)
                assert 0.<=b<=1. and m>=0. and O>=0.
                if supply==cell:assert abs(O-cell)<1.e-10
                errors.append(abs(gap))
        results[a]=dict(groups=len(errors),max_gap=max(errors),zero=fraction(a,0.,1.,1.,.3))
        assert max(errors)<1.e-7
    return results


class Capture:
    def __init__(self,c,a):
        self.name=a
        dx,p=projections()
        self.r=(p["platform"]+39.)/dx
        base=json.loads((HERE/(c+"-nbase-trace.json")).read_bytes())
        self.column=base["tom"]["column"]
        self.newton=base["issue"]
        self.node=self.cell=None
        self.calls=0
        self.peak=0.
        self.sums=np.zeros((2,9))
        self.extremes=[np.inf,-np.inf]
        self.exchanged=0.
        self.switches=0
        self.disjoint=None
        self.split_checks=0

    def hook(self,block,elapsed,step,qu,face_end,ext,Qin,Qout,v_mid,out_cell,vmin):
        j=self.column
        assert block.tidal_return is None and not block.variance
        assert step<=300. and step>0.
        if self.node is None:
            self.node=block.net.up[j]
            self.cell=block.net.first[j]
            assert not block.net.is_boundary[self.node]
            assert int(np.sum(block.net.end_node==self.node))==1
        n=self.node
        k=self.cell
        if block.split is not None:
            # Existing launch chemistry may assign a separate river junction.
            # Keep its original routing and fail if it could touch our terminal.
            from fdmr_plugins.transport.split import JunctionSplit
            obj=block.split
            assert isinstance(obj,JunctionSplit)
            assert obj.node!=n and j not in obj.ports and k not in obj.cells
            assert k not in block.net.end_cell[list(obj.ports)]
            tag=dict(node=obj.node,ports=obj.ports,cells=obj.cells)
            if self.disjoint is None:self.disjoint=tag
            assert self.disjoint==tag
            self.split_checks+=1
        Q=Qin[n]
        D=Qout[n]-max(qu[j],0.)
        assert D>=-1.e-8 and Q>0.
        C=block.c[k]
        before=block.cn[n]
        b=fraction(self.name,Q,step,v_mid[k],self.r)
        O=before+b*(C-before)
        assert 0.<=b<=1. and O>=0.
        if self.name!=REF:block.cn[n]=O
        correction=Q*(before-O)
        self.peak=max(self.peak,(out_cell[k]+b*Q)*step/vmin[k])
        assert self.peak<=transport.COURANT+1.e-9
        signed=qu[j]*(O if qu[j]>0. else face_end[j])
        left=ext[n]
        right=D*O+signed+correction
        absolute_gap=abs(left-right)
        local=self.sums[int(elapsed>self.newton)]
        local+=step*np.array([Q,D,left,D*O,signed,correction,left+D*O+abs(signed)+abs(correction),
                       absolute_gap,left-right])
        self.calls+=1
        self.extremes[0]=min(self.extremes[0],O)
        self.extremes[1]=max(self.extremes[1],O)
        self.exchanged+=step*Q*b
        self.switches+=int(qu[j]>0.)
        return k,correction

    def report(self):
        result=dict(calls=self.calls,courant=self.peak,area=self.r,
                         exchange=self.exchanged,interiorward=self.switches,low_high=self.extremes)
        result.update(disjoint=self.disjoint,checked=self.split_checks)
        for label,s in zip(("spin","issued"),self.sums):
            row=dict(zip(("in_m3","removed_m3","source_ec_m3","removed_ec_m3",
                     "advected_ec_m3","offset_ec_m3","scale_ec_m3","absolute_gap","gap"),s))
            row["ratio"]=s[7]/max(1.,s[6])
            assert row["ratio"]<1.e-6
            result[label]=row
        return result


def instrument(c,a,repeat):
    meter=Capture(c,a)
    schedule=MC/(c+"-kmatch-steps.npz")
    pulse=json.loads((HERE/(c+"-kmatch-steps.json")).read_bytes())
    assert pulse["file"]==sha(schedule)
    with np.load(schedule) as z:required=z["need"]
    total=0
    def choose(s):
        nonlocal total
        assert int(required[total])==s
        total+=1
        return s*repeat
    text=textwrap.dedent(inspect.getsource(transport.Transport._advance))
    edits=[("self.substeps = max(self.substeps, s)",
           "s = choose(s)\n    self.substeps = max(self.substeps, s)"),
          ("self.node_concentration_time += h * self.cn",
           "cell,transfer = meter.hook(self,elapsed(),h,qu,face_end,ext,w_in_all,w_out,v_mid,out_cell,vmin)\n        self.node_concentration_time += h * self.cn"),
          ("if self.split is not None:\n            self.split.route",
           "dm[cell] += transfer\n        if self.split is not None:\n            self.split.route")]
    for needle,new in edits:
        assert text.count(needle)==1,needle
        text=text.replace(needle,new)
    env=dict(vars(transport),meter=meter,choose=choose,elapsed=lambda:total)
    exec(compile(text,"<terminal-conservative-substep>","exec"),env)
    scratch=a if repeat==1 else a+"h"
    source=inspect.getsource(solver.run)
    old='assert q["valid"] and (f>1 or q["control_ok"])'
    assert source.count(old)==1
    trial={}
    exec(compile(source.replace(old,'assert q["valid"]'),"<supply-check>","exec"),vars(solver),trial)
    with patch.dict(solver.RATIO,{scratch:1}),patch.object(transport.Transport,"_advance",env["_advance"]):
        trial["run"](c,scratch)
    result=meter.report()
    assert total==len(required) and meter.calls==int(required.sum())*repeat
    ref,base,key=matched.record(c,"tjbase")
    y,proof,entry=matched.record(c,scratch)
    assert base["history"]==proof["history"]
    np.testing.assert_array_equal(y["t"],ref["t"])
    if a==REF and repeat==1:
        for k in ref: np.testing.assert_array_equal(ref[k],y[k])
    if a!=REF:
        before=REF if repeat==1 else REF+"h"
        ref,_,identity=matched.record(c,before)
        result['same_clock']=identity
    x=abs(y["y"]-ref["y"]).max(axis=0)
    j=proof["target"]
    result.update(new=entry,previous=key,synthetic=analytic(),water=base["history"],calendar=sha(schedule),
                  divisor=repeat,modified=sha256(text.encode()).hexdigest(),
                  point=x[j],other=np.delete(x,j).max(),west=abs(y["west"]-ref["west"]).max())
    save(c+"-"+scratch+"-allocation.json",normalize(result))
    print(c,scratch,result["point"],result["other"],result["west"],result["courant"],flush=True)


def compare(label,dates):
    with patch.object(reviewer,"ARMS",(REF,*ARMS)):
        reviewer.main(label,dates)


if __name__=="__main__":
    if sys.argv[1]=="score":compare(sys.argv[2],sys.argv[3:])
    elif sys.argv[1]=="check":print(analytic())
    else:
        c,a=sys.argv[1:]
        repeat=2 if a.endswith("h") else 1
        instrument(c,a[:-1] if repeat==2 else a,repeat)
