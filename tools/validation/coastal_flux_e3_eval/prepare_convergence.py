"""Fixed four-site native advection refinement; unchanged300s fate sampling."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--specs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    receipt=json.loads((a.specs/'receipt.json').read_text())
    cases=[c for c in receipt['cases'] if c['phase_hour']==0 and c['mode']=='advection' and c['seed']==2027]
    if len(cases)!=8 or {(c['site'],c['branch']) for c in cases}!={(s,b) for s in ['chipps','delta','richmond_deep','gate_inside'] for b in ['control','E3']}:
        raise ValueError('Fixed all-site paired convergence cohort missing')
    a.out.mkdir(parents=True,exist_ok=False);out=[]
    for case in cases:
        if sha(case['file'])!=case['sha256']:raise ValueError('Frozen parent spec changed')
        spec=json.loads(Path(case['file']).read_text())
        if spec['track_gate'] is not True or spec['mesh_diffusivity']!=0 or spec['network_dispersion']!=0:raise ValueError('Advection/300s fate-observation control changed')
        for step in [60,30,15]:
            name=case['name']+'-dt'+str(step);path=a.out/(name+'.json')
            path.write_text(json.dumps({**spec,'integration_step_s':step},separators=(',',':'),allow_nan=False)+'\n')
            out.append({**case,'name':name,'integration_step_s':step,'file':str(path.resolve()),'sha256':sha(path)})
    result={**receipt,'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),
            'parent_receipt_sha256':sha(a.specs/'receipt.json'),'cases':out,'expected_cases':24,
            'scope':'Four reused sites, phase0, seed2027, pure advection; actual internal integration60/30/15s with unchanged300s Gate observations. New binary must implement optional integration_step_s.'}
    (a.out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'cases':len(out)}))


if __name__=='__main__':main()
