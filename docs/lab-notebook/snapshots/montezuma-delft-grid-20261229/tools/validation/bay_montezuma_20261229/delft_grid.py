"""Source-locked Delft experiment using the two private wave kernels."""
import json
from math import pi,sin,cos,floor
from pathlib import Path
import resource
import subprocess
import sys
import time

import numpy as np
from wave_growth import WORK,local,KERNEL,command
from marsh import HERE,save,sha

SOURCE=HERE/"delft-observations.json"
OBS=json.loads(SOURCE.read_bytes())
BASELINE=OBS["discharge"]
KERNELS=("original","equal")
ROOT=WORK/"delft"
CFG=("seconds","parts","most","inlet","outlet","return","imbalance","gain","traffic",
        "min_depth","max_depth","max_speed","initial","error")


def folder(f,k=""):
    result=WORK/f/k
    assert result.resolve().is_relative_to(WORK.resolve())
    return result


def build(file="delft_grid",f="delft"):
    expected=json.loads((HERE/"wave-remote-build.json").read_bytes())
    helper=HERE/(file+".rs")
    records={}
    for kind in KERNELS:
        root=folder(f,kind)
        root.mkdir(exist_ok=True,parents=True)
        src=local(kind)/KERNEL.name
        assert sha(src)==expected[kind]["kernel"]
        for p in (helper,src):(root/p.name).write_bytes(p.read_bytes())
        cmd=command(helper.name,"model")
        subprocess.run(cmd,cwd=root,check=True,timeout=220)
        records[kind]=dict(sha=sha(root/"model"),kernel=sha(src),harness=sha(helper),command=cmd)
        print(kind,records[kind]["sha"])
    save(file.replace("_","-")+"-build.json",records)


def executable(kind,f="delft",file="delft-grid"):
    exe=folder(f,kind)/"model"
    ref=json.loads((HERE/(file+"-build.json")).read_bytes())
    assert sha(exe)==ref[kind]["sha"]
    return exe


def timing(cmd,limit=400):
    def cpu():
        v=resource.getrusage(resource.RUSAGE_CHILDREN)
        return v.ru_utime+v.ru_stime
    wall=time.perf_counter()
    prior=cpu()
    out=subprocess.run(cmd,text=True,capture_output=True,timeout=limit)
    return out,time.perf_counter()-wall,cpu()-prior


def candidates():
    for k in KERNELS:
        yield k,"explicit",100,10,11,0,0
        yield k,"semi",100,10,11,0,0
        yield k,"semi",100,10,11,0,1
    for hz in (10,20,40,80,5):
        for k in KERNELS:yield k,"explicit",100,hz,11,0,1
    for rep in (1,2):
        for k in (KERNELS[::-1] if rep==1 else KERNELS):
            yield k,"explicit",100,10,11,rep,1
    for n in (9,13):
        for k in KERNELS:yield k,"explicit",100,10,n,0,1
    for dx in (170,85):
        for hz in (10,40):
            for k in KERNELS:yield k,"explicit",dx,hz,11,0,1


def mesh(mm,hz,rough,on):
    dx=mm/1000.
    R=OBS["center_radius"]
    W=OBS["width"]
    assert R==4.25 and W==1.7 and OBS["leg"]==6
    a,b=R-W/2,R+W/2
    h=OBS["depth"]
    m=round(b/dx)
    L=round(6/dx)
    nx,ny=2*m,L+m
    y,x=np.mgrid[:ny,:nx]
    x,y=(x-m+.5)*dx,(y-L+.5)*dx
    radius=np.hypot(x,np.maximum(0.,y))
    wet=(radius>=a)&(radius<b)
    bed=np.where(wet,0.,np.nan)
    assert isclose(wet[0].sum()*dx/2,W)
    def sample(x0,y0):
        fx,fy=x0/dx+m-.5,y0/dx+L-.5
        points=[]
        for j in (floor(fy),floor(fy)+1):
            for i in (floor(fx),floor(fx)+1):
                f=(1-abs(j-fy))*(1-abs(i-fx))
                if f>1.e-12 and 0<=i<nx and 0<=j<ny and wet[j,i]:
                    points.append((j*nx+i,f))
        total=sum(f for _,f in points)
        assert total>0
        return [(i,f/total) for i,f in points]
    marks=[]
    for row in OBS["readings"]:
        phi=min(row["angle_deg"] if row["angle_deg"] is not None else 180,180)*pi/180
        for r in (a+.1,R,b-.1):
            marks.append(sample(r*cos(phi),r*sin(phi)-(row["straight_after_m"] or 0.)))
    marks.extend([sample(R,-5.5),sample(-R,-5.5)])
    duration=240 if on else 20
    header=[nx,ny,dx,duration,hz,rough/1000,BASELINE*on,h,len(marks)]
    items=header+bed.ravel().tolist()
    for m0 in marks:items.extend([len(m0),*(v for p in m0 for v in p)])
    return " ".join(map(str,items)),dict(nx=nx,ny=ny,dx=dx,wet=int(wet.sum()),leg=L*dx,
         width=W,n=rough/1000,duration=duration,hz=hz,q=BASELINE*on,sensors=len(marks))


def isclose(a,b):
    return abs(a-b)<1.e-10


def run(kind,scheme,mm,hz,n,rep,on):
    code=f"{kind}-{scheme}-{mm}-{hz}-{n}-{rep}-{on}"
    path=ROOT/(code+".json")
    if path.exists():return
    source,meta=mesh(mm,hz,n,on)
    filename=ROOT/(code+".txt")
    filename.write_text(source)
    exe=executable(kind)
    record=dict(key=code,method=scheme,kernel=kind,repeat=rep,flow=on,shape=meta,
              geometry=sha(filename),binary=sha(exe),observations=sha(SOURCE))
    result,wall,cpu=timing([str(exe),str(filename),scheme])
    record.update(runtime=wall,cpu=cpu,code_result=result.returncode)
    if result.returncode:
        record.update(error=result.stderr[-390:])
    else:
        rows=iter(result.stdout.splitlines())
        times=[]
        charts=[]
        for line in rows:
            current=np.fromstring(line,sep=" ")
            assert len(current)==len(CFG)
            times.append(current)
            if current[-1]:break
            charts.append(np.array([np.fromstring(next(rows),sep=" ") for i in range(meta["sensors"])]))
        raw=np.asarray(times)
        error=raw[-1,-1]
        npz=ROOT/(code+".npz")
        np.savez_compressed(npz,sections=charts,history=raw)
        record.update(final=dict(zip(CFG,raw[-1].tolist())),output=sha(npz))
        if not error:
            assert len(charts)==meta["duration"]
            a=np.array(charts)
            assert a.shape==(len(raw),23,5) and np.isfinite(a).all() and np.isfinite(raw).all()
            v=a[-40:]
            avg=np.mean(v[:,:,0],axis=0)
            swing=v[:,:,2].max(axis=0)-v[:,:,1].min(axis=0)
            means=avg[:21].reshape((7,3))
            measured=np.array([[row["pixels"][label]["z_m"] for label in
                       ("inner","middle","outer")] for row in OBS["readings"]])
            delta=(means-measured)*1000
            transverse=delta[:,2]-delta[:,0]
            precision=np.array([row["uncertainty_m"] for row in OBS["readings"]])*1000
            def rms(x):
                return float(np.sqrt(np.mean(x*x)))
            record.update(average=avg.tolist(),velocity=np.mean(v[:,:,3:],axis=0).tolist(),
                pressure_mm=(1000*(means[:,2]-means[:,0])).tolist(),
                departure_mm=delta.tolist(),pressure_error_mm=transverse.tolist(),
                pressure_rmse_mm=rms(transverse),without_overlap_mm=rms(transverse[1:]),
                absolute_rmse_mm=rms(delta),bank_rmse_mm=[rms(e) for e in delta.T],
                within=int((np.abs(transverse)<=precision).sum()),swing_mm=swing.max()*1000,
                gauge_swing_mm=swing[:21].max()*1000,drop_mm=(avg[-2]-avg[-1])*1000,
                discharge=raw[-40:,4].mean(),reverse=raw[-40:,5].mean(),
                out_range=np.ptp(raw[-40:,4]),
                mass_error=raw[-1,6]/max(1.,raw[-1,8],raw[-1,12]),
                startup_change=float(np.max(abs(avg-np.mean(a[-60:-40,:,0],axis=0)))) if on else 0.,
                predicted_seconds=cpu/meta["duration"])
        else:record["error"]=int(error)
    path.write_text(json.dumps(record,allow_nan=False,indent=1)+"\n")
    print(code,record.get("error"),round(cpu,3),record.get("pressure_rmse_mm"),
          record.get("gauge_swing_mm"),record.get("discharge"),flush=True)


def launch(s,first,last):
    start=time.perf_counter()
    for i,k in enumerate(candidates()):
        if not first<=i<last:continue
        if time.perf_counter()-start>s:break
        run(*k)


if __name__=="__main__":
    if sys.argv[1]=="build":build()
    elif sys.argv[1]=="mesh":
        for mm in (170,100,85):print(mesh(mm,10,11,1)[1])
    else:launch(*map(int,sys.argv[1:]))
