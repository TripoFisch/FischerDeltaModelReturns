"""Score an immutable prospective trace only against elapsed exact target rows."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from methods import BASELINES,accepted,score

def verify(folder,verification,out,baseline_version=None):
    receipt=json.loads((folder/'prospective-receipt.json').read_text());trace=folder/'retrospective.npz'
    if hashlib.sha256(trace.read_bytes()).hexdigest()!=receipt['trace_sha256']:raise ValueError('frozen prediction bytes changed')
    raw=json.loads(verification.read_text(encoding='utf-8-sig'));cutoff=raw['capture_at'];origin=receipt['origin']
    if raw['origin']!=origin:raise ValueError('verification origin differs')
    with np.load(trace) as data:
        times=data['times'];sites=data['station_sites'].tolist();observed=np.full((len(times),len(sites)),np.nan);ti={int(t):i for i,t in enumerate(times)}
        qa={}
        for j,site in enumerate(sites):
            source=raw['sites'][site]
            if source['rows'] and source['unit']!='uS/cm':raise ValueError('verification units differ')
            rows,reasons=accepted(source['rows'],available_by=cutoff)
            for r in rows:
                if r[0] in ti and max(origin,receipt['predictions_frozen_at'])<r[0]<=cutoff:observed[ti[r[0]],j]=r[1]
            qa[site]={'accepted_exact_elapsed':int(np.isfinite(observed[:,j]).sum()),'rejected':reasons}
        predictions={k:data[k] for k in ('free','once_initialized','native_cadence',*BASELINES)}
        provenance='original_store_capture'
        if baseline_version is not None:
            meta=json.loads((baseline_version/'receipt.json').read_text());path=baseline_version/'baselines.npz'
            if not meta['eligible'] or meta['capture_completed']>=origin or meta['prediction_sha256']!=receipt['trace_sha256'] or hashlib.sha256(path.read_bytes()).hexdigest()!=meta['baseline_sha256']:
                raise ValueError('supplemental baselines fail preorigin/hash gate')
            with np.load(path) as supplemental:
                if not np.array_equal(supplemental['times'],times) or supplemental['sites'].tolist()!=sites:raise ValueError('supplemental baseline support differs')
                predictions.update({k:supplemental[k].copy() for k in BASELINES})
            provenance='separate_preorigin_primary_capture'
        result,mask=score(times,observed,predictions,sites,origin,cutoff)
    result.update(verification_sha256=hashlib.sha256(verification.read_bytes()).hexdigest(),prediction_sha256=receipt['trace_sha256'],capture_at=cutoff,qa=qa,baseline_provenance=provenance,classification='Prospective research predictions; original model/forcing frozen before verification; exact elapsed support only',missing_horizon_hours=receipt['missing_horizon_hours'])
    out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'verification-support.npz',times=times,observed=observed,common=mask)
    (out/'verification-result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('forecast',type=Path);p.add_argument('verification',type=Path);p.add_argument('out',type=Path);p.add_argument('--baselines',type=Path);a=p.parse_args();r=verify(a.forecast,a.verification,a.out,a.baselines);print(json.dumps({'pairs':r['common_pairs'],'pending_times':r['pending_targets']}))
