"""Research-only Bay u/v replacement; all other published state remains fixed."""
import argparse,datetime as dt,hashlib,json,os,shutil
from pathlib import Path
import numpy as np
import fdmr_py


def main():
    p=argparse.ArgumentParser();p.add_argument('--probe',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    freeze={'frozen_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'question':'Does removing only the Bay current correction change the reported Chipps retention?','changed':'Only Bay core FDF u,v; raw remapped SFBOFS at exact published node mapping. Published level,geometry,diffusion,network,coast remain unchanged.',
            'support':'Available raw knots Nov21 00Z throughDec4 21Z inclusive (333h duration). Unsupported final hours/day omitted; no extrapolation. Parent must use common support, e.g3/7days, or stop both controls at333h.',
            'warning':'This deliberately inconsistent diagnostic breaks corrected Delta/Bay and Bay/coast flux matching; it is not a deployable correction or field-validation win.',
            'control':'Parent uses same release,particlecount,seed,timestep,simulation duration for published and raw-u/v.'}
    a.out.parent.mkdir(parents=True,exist_ok=True);(a.out.parent/'raw-counterfactual-plan.json').write_text(json.dumps(freeze,indent=2)+'\n')
    shutil.copytree(a.probe,a.out,copy_function=os.link,ignore=shutil.ignore_patterns('raw-bay'))
    changed=[]
    for f in sorted((a.out/'bay').glob('*.fdf')):
        if f.name.count('.')>1:continue
        reach,dims,n,layers,steps,t0,step,fields=fdmr_py.read_field_file(str(f));new=[];times=[]
        for i in range(steps):
            t=t0+step*i;name=dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y%m%dT%H%MZ.npz');p=a.probe/'raw-bay'/name
            if not p.exists():break
            times.append((t,dict(np.load(p))))
        if not times:
            f.unlink()
            continue
        for name,unit,v in fields:
            old=np.array(v).reshape(steps,n);vals=np.stack([d[name] for _,d in times]) if name in ['u','v'] else old[:len(times)]
            # F32 retains the decoded controls exactly; re-quantising changes u/v.
            new.append((name,unit,False,vals.ravel().tolist()))
        original_hash=hashlib.sha256(f.read_bytes()).hexdigest();f.unlink()
        fdmr_py.write_field_file(str(f),reach,dims,n,layers,len(times),t0,step,new)
        _,_,_,_,ns,_,_,check=fdmr_py.read_field_file(str(f));got={k:np.array(v).reshape(ns,n) for k,_,v in check}
        errors={k:float(np.max(abs(got[k]-np.array(v).reshape(ns,n)))) for k,_,_,v in new}
        if any(v>1e-6 for v in errors.values()):raise ValueError(f'FDF roundtrip changed fields {errors}')
        changed.append({'file':str(f.relative_to(a.out)),'hours':len(times),'original_sha256':original_hash,'counterfactual_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'maximum_roundtrip_error':errors})
    (a.out/'counterfactual-receipt.json').write_text(json.dumps({'plan':freeze,'changed':changed},indent=2)+'\n')
    print(json.dumps({'out':str(a.out),'files':len(changed),'hours':sum(x['hours'] for x in changed)}))


if __name__=='__main__':main()
