"""Prepare the unchanged64 releases for both branches on the same new engine."""
from __future__ import annotations
import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cohort(rows):
    selected=[row for row in rows if row['branch']=='control']
    wanted={(site,phase,mode,seed) for site in ['chipps','delta','richmond_deep','gate_inside']
            for phase in [0,6,12,18] for mode,seeds in [('diffusive',[2027,2028,2029]),('advection',[2027])] for seed in seeds}
    keys=[(r['site'],r['phase_hour'],r['mode'],r['seed']) for r in selected]
    if len(keys)!=64 or set(keys)!=wanted:raise ValueError('Must retain every one of the64 fixed control releases')
    for r in selected:
        if r['duration_h']!=336-r['phase_hour']:raise ValueError('Release phase/end support changed')
    return selected


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prior',type=Path,required=True,help='old HROOT/specs-h3/receipt.json')
    ap.add_argument('--fields',type=Path,required=True,help='new writer output')
    ap.add_argument('--binary',type=Path,required=True,help='new native engine; used for BOTH branches')
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    prior=json.loads(args.prior.read_text());cases=cohort(prior['cases'])
    fields=json.loads((args.fields/'receipt.json').read_text())
    if fields.get('complete') is not True or fields.get('core_fields_exact') is not True:raise ValueError('Candidate serialization proof missing')
    for row in fields['files']:
        if sha(row['source'])!=row['source_sha256'] or sha(row['file'])!=row['sha256']:raise ValueError('Frozen field changed')
    args.out.mkdir(parents=True,exist_ok=False)
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),
            'plan_sha256':sha(Path(__file__).with_name('plan.json')),'prior_receipt_sha256':sha(args.prior),
            'field_receipt_sha256':sha(args.fields/'receipt.json'),'binary':str(args.binary.resolve()),'binary_sha256':sha(args.binary),
            'evaluation_mode':fields['mode'],'promotion_forbidden':fields['promotion_forbidden'],'native_candidate_eligible':fields['native_candidate_eligible'],
            'cases':[],'reuse':False,'scope':'128 freshly run paired cases on one new binary; geometry/release/source support unchanged. No remote launch performed.'}
    for old in cases:
        if sha(old['file'])!=old['sha256']:raise ValueError('Original release specification changed')
        original=json.loads(Path(old['file']).read_text())
        for branch in ['control','E3']:
            spec=copy.deepcopy(original);proof=[]
            for mesh in spec['meshes']:
                root=args.fields/'branches'/branch
                if json.loads((root/'geometry'/(mesh['id']+'.json')).read_text())!=mesh['geometry']:
                    raise ValueError('Candidate changed geometry')
                paths=sorted((root/mesh['id']).glob('*.fdf'))
                if len(paths)!=len(mesh['days']):raise ValueError('Changed day-file support')
                for old_path,new_path in zip(mesh['days'],paths,strict=True):
                    if Path(old_path).name!=new_path.name:raise ValueError('Changed field-day identity')
                    if (branch=='control' or mesh['id']!='coast') and sha(old_path)!=sha(new_path):
                        raise ValueError('An unchanged branch/mesh field differs')
                    proof.append({'mesh':mesh['id'],'path':str(new_path),'sha256':sha(new_path)})
                mesh['days']=[str(p.resolve()) for p in paths]
            name=old['name'].removesuffix('-control')+'-'+branch
            path=args.out/(name+'.json');path.write_text(json.dumps(spec,separators=(',',':'),allow_nan=False)+'\n')
            result['cases'].append({**old,'name':name,'branch':branch,'file':str(path.resolve()),'sha256':sha(path),'field_identity':proof})
    if len(result['cases'])!=128:raise AssertionError('Incomplete paired cohort')
    (args.out/'receipt.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'cases':128,'branches':['control','E3'],'remote_jobs_started':0}))


if __name__=='__main__':main()
