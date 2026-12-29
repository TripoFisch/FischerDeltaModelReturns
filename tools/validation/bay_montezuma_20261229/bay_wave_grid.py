"""Direct pressure-forced Bay floodplain sweeps, independent of the network."""
import json
import resource
import subprocess
import sys
import time
import numpy as np
from marsh import HERE,MC,sha,save as save,clock
from bay_wave_probe import list_blocks,CASES
from delft_grid import build,folder,executable,KERNELS

GROUP="bay-direct"
WORK=folder(GROUP)
HEADER=("initial","volume","net","gross","error","speed","minimum","maximum","steps")
SITES=("new_hope","west_of_snodgrass","mccormack_williamson","reed45","bank45","deep45")
SIZE={"short":48,"issue":216}


def encode(c,name,hours):
    proof=json.loads((HERE/(c+"-bay-water.json")).read_bytes())
    original=MC/(c+"-bay-water.npz")
    assert proof["hydraulic_and_ec_identity"] and proof["trace"]==sha(original)
    b=next(b for n,b,_ in list_blocks(c) if n==name)
    nt=hours*12
    values=[b.nx,b.ny,b.dx,len(b.breaches),nt,*b.bed,*b.manning]
    nodes=[]
    with np.load(original) as f:
        ids=f["nodes"].tolist()
        assert ids==proof["nodes"]
        x=f["levels"][:nt+1]
        assert f["t"][nt]==clock(c)[0]+(hours-168)*3600
    sill=[]
    for j,faces,levels in b.breaches:
        nodes.append(j)
        values.append(len(faces))
        if len(levels)==0:levels=[float("nan")]*len(faces)
        for (cell,side),h in zip(faces,levels,strict=True):
            values.extend((cell,side,h))
            sill.append(max(b.bed[cell],h) if np.isfinite(h) else b.bed[cell])
    times=x[:,[ids.index(j) for j in nodes]]
    values.extend(times.ravel().tolist())
    path=WORK/(c+"-"+name+"-"+str(hours)+".txt")
    path.write_text(" ".join(map(str,values))+"\n")
    return path,dict(case=c,name=name,h=hours,node_count=len(nodes),nodes=nodes,
          stage_low=times.min(axis=0).tolist(),stage_high=times.max(axis=0).tolist(),
          sill=min(sill),dx=b.dx,wet=int(np.isfinite(b.bed).sum()),source=sha(original),inputs=sha(path))


def key(c,name,hours,kind,scheme,ratio,repeat):
    return f"{c}-{name}-{hours}-{kind}-{scheme}-{ratio}-{repeat}"


def one(path,meta,kind,scheme,ratio,repeat):
    c,name,hours=meta["case"],meta["name"],meta["h"]
    code=key(c,name,hours,kind,scheme,ratio,repeat)
    out=WORK/(code+".json")
    if out.exists():return json.loads(out.read_bytes())
    exe=executable(kind,GROUP,"bay-wave-grid")
    record=dict(key=code,kernel=kind,scheme=scheme,seconds=300./ratio,
                repeat=repeat,source=meta,kernel_sha256=sha(exe))
    def cpu():
        v=resource.getrusage(resource.RUSAGE_CHILDREN)
        return v.ru_utime+v.ru_stime
    t0=time.perf_counter()
    work=cpu()
    p=subprocess.run([str(exe),str(path),scheme,str(ratio)],capture_output=True,timeout=420)
    record.update(cpu=cpu()-work,time=time.perf_counter()-t0,returned=p.returncode)
    if p.returncode:
        record.update(error=p.stderr.decode("utf-8","replace")[-360:],valid=False)
    else:
        cols=len(HEADER)+meta["node_count"]
        data=np.frombuffer(p.stdout,dtype="<f8").reshape(hours*12,cols+meta["wet"])
        assert np.isfinite(data).all()
        hist,depth=data[:,:cols],data[12*12:,cols:]
        output=WORK/(code+".npz")
        np.savez_compressed(output,values=data)
        final=dict(zip(HEADER,hist[-1,:len(HEADER)].tolist()))
        error=final["error"]/max(final["gross"],final["initial"],1.)
        q=hist[12*12:,len(HEADER):]
        wet=(depth>=.01).sum(axis=1)*meta["dx"]**2
        record.update(final=final,active=bool(final["steps"]>0),saved=sha(output),
                   rms_discharge=np.sqrt(np.mean(q*q)),water_relative=error,
                   area=[float(wet.min()),float(wet.mean()),float(wet.max())],
                   reversing=((q[:-1]*q[1:])<0).sum(axis=0).tolist(),
                   positive_m3=(300*np.maximum(q,0.).sum(axis=0)).tolist(),
                   negative_m3=(300*np.maximum(-q,0.).sum(axis=0)).tolist(),
                   valid=bool(final["minimum"]>=-1.e-8 and error<1.e-6))
    text=json.dumps(record,allow_nan=False,indent=1)+"\n"
    out.write_text(text)
    print(code,record["valid"],record.get("active"),round(record["cpu"],3),
          record.get("water_relative"),record.get("error"),flush=True)
    return record


def cases(c,name,hours):
    for k in KERNELS:
        yield k,"explicit",1,0
        yield k,"semi",1,0
    dry=[]
    for k in KERNELS:
        out=WORK/(key(c,name,hours,k,"explicit",1,0)+".json")
        d=json.loads(out.read_bytes())
        dry.append(d["valid"] and not d["active"])
    if all(dry):return
    for ratio in (2,4,8,16):
        if ratio==16 and name!="reed45":continue
        for kind in KERNELS:yield kind,"explicit",ratio,0
    for ratio in (1,4):
        for kind in KERNELS[::-1]:yield kind,"explicit",ratio,1


def run(c,mode,limit,*names):
    assert c in CASES
    start=time.perf_counter()
    h=SIZE[mode]
    for name in (names or SITES):
        assert name in SITES
        path,meta=encode(c,name,h)
        for args in cases(c,name,h):
            if time.perf_counter()-start>float(limit):return
            one(path,meta,*args)


if __name__=="__main__":
    if sys.argv[1]=="build":build("bay_wave_grid",GROUP)
    else:run(*sys.argv[1:])
