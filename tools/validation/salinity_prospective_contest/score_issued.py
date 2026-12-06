"""Freeze future predictions and score only already elapsed activated targets."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from methods import BASELINES,accepted,baselines,score

def run(path,out,gate):
    raw=json.loads(path.read_text(encoding='utf-8-sig'));origin=raw['issue'];cutoff=raw['capture_started']
    points={p['id']:p for p in raw['points']};cycles={c['kind']:c for c in raw['cycles']}
    sites=sorted({points[r['point']]['site'] for r in raw['predictions']})
    times=np.array(sorted({r['t'] for r in raw['predictions'] if origin<r['t']<=origin+14*86400}))
    ti={int(t):i for i,t in enumerate(times)};si={s:i for i,s in enumerate(sites)}
    shape=(len(times),len(sites));pred={k:np.full(shape,np.nan) for k in ('issued_default','issued_ours',*BASELINES)}
    names={'live':'issued_default','live:ours':'issued_ours'}
    for r in raw['predictions']:
        if r['t'] not in ti:continue
        if not np.isfinite(r['value']) or r['value']<0:raise ValueError('invalid declared issued model value')
        c=cycles[r['kind']]
        if r['t']<=c['published'] or r['t']<=c['recorded']:continue
        pred[names[r['kind']]][ti[r['t']],si[points[r['point']]['site']]]=r['value']
    snapshots={};receipts={}
    for s in raw['baseline_snapshots']:
        site=points[s['point']]['site'];state=s['state'];history=s['history']
        if history['unit']!='uS/cm' or state['captured_at']>cycles[s['kind']]['published']:raise ValueError('snapshot unit/availability differs')
        values,receipt=baselines(history['rows'],origin,times,state['captured_at'])
        digest=hashlib.sha256(json.dumps({k:[float(v) if np.isfinite(v) else None for v in a] for k,a in values.items()},sort_keys=True).encode()).hexdigest()
        if site in snapshots and snapshots[site]!=digest:raise ValueError('variant baseline snapshots differ; cannot silently pool')
        snapshots[site]=digest;receipts[site]=receipt
        for k,a in values.items():pred[k][:,si[site]]=a
    obs=np.full(shape,np.nan)
    for site in sites:
        if raw['units'][site]!='uS/cm':raise ValueError('verification unit mismatch')
        rows,_=accepted(raw['verification_available_at_capture'][site],available_by=cutoff)
        for r in rows:
            if r[0] in ti and r[0]>max(c['published'] for c in cycles.values()):obs[ti[r[0]],si[site]]=r[1]
    scores,mask=score(times,obs,pred,sites,origin,cutoff)
    future=times>gate
    np.savez_compressed(out/'issued-frozen.npz',times=times,observed_at_capture=obs,sites=np.array(sites),common_elapsed=mask,prospective_cohort=future,**pred)
    result={'capture_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'issue':origin,'capture_at':cutoff,'cohort_gate':gate,'classification':'As-activated published predictions; strict exact-time verification. Future cohort captured before target. Different from unissued three-branch conditional experiment.','cycles':{k:{x:c[x] for x in ('cycle','recorded','published')} for k,c in cycles.items()},'actual_issued_sites':sites,'missing_declared_sites':['PCT','CSE','JER'],'unavailable_branches':{'once_initialized':'Never issued or archived in this ledger capture','native_cadence':'Never issued or archived in this ledger capture'},'baseline_receipts':receipts,'future':{'target_times':int(future.sum()),'model_station_pairs':int(sum(np.isfinite(pred[k][future]).sum() for k in names.values())),'common_predictor_pairs':int(np.logical_and.reduce([np.isfinite(v[future]) for v in pred.values()]).sum()),'first_target':int(times[future].min()) if future.any() else None,'last_target':int(times[future].max()) if future.any() else None,'status':'pending; no future observations fabricated'},'elapsed_scores':scores,'operator':'Existing ledger field/element operator, preserved in raw points; distinct from channel-distance QUAL output operator in the conditional replay.','western_scope':'Only EMM is present among the declared western sites; PCT and CSE absent. CLL is a distinct station identity and is not substituted.','storm_panel':'No new independently selected storm event; pending.'}
    (out/'issued-result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('capture',type=Path);p.add_argument('out',type=Path);p.add_argument('--gate',type=int,default=1796529600);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    result=run(a.capture,a.out,a.gate);print(json.dumps({'elapsed_common_pairs':result['elapsed_scores']['common_pairs'],'future':result['future'],'sites':result['actual_issued_sites']}))
