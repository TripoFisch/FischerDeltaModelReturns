"""Preserve exact prior releases and reuse only byte-identical control fields."""
from __future__ import annotations
import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
from functools import cache


@cache
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--repaired',type=Path,required=True)
    p.add_argument('--fields',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--results',type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    a.results.mkdir(parents=True,exist_ok=False)
    prior=json.loads((a.repaired/'specs-g2/receipt.json').read_text())
    if sha(prior['binary'])!=prior['binary_sha256']:
        raise ValueError('Prior declared binary changed')
    cases=[c for c in prior['cases'] if c['branch']=='repaired']
    if len(cases)!=64:
        raise ValueError('Expected all64 fixed repaired cases')
    receipt={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),'plan_sha256':sha(Path(__file__).with_name('plan.json')),
             'binary':prior['binary'],'binary_sha256':prior['binary_sha256'],'cases':[],'reused_controls':[]}
    for old in cases:
        if sha(old['file'])!=old['sha256']:
            raise ValueError('Prior frozen release spec changed')
        spec=json.loads(Path(old['file']).read_text())
        for branch in ['control','E1','raw']:
            now=copy.deepcopy(spec)
            proof=[]
            for m in now['meshes']:
                root=a.fields/'branches'/branch
                geom=json.loads((root/'geometry'/(m['id']+'.json')).read_text())
                if geom!=m['geometry']:
                    raise ValueError('Geometry changed in current-only experiment')
                paths=sorted((root/m['id']).glob('*.fdf'))
                if len(paths)!=len(m['days']):
                    raise ValueError('Field date support changed')
                for oldfile,newfile in zip(m['days'],paths,strict=True):
                    if Path(oldfile).name!=newfile.name:
                        raise ValueError('Field-day identity changed')
                    if branch=='control' and sha(oldfile)!=sha(newfile):
                        raise ValueError('Cannot reuse control: encoded field bytes differ')
                    proof.append({'old':oldfile,'new':str(newfile),'sha256':sha(newfile)})
                m['days']=[str(f) for f in paths]
            name=old['name'].removesuffix('-repaired')+'-'+branch
            f=a.out/(name+'.json')
            f.write_text(json.dumps(now,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
            row={**old,'name':name,'branch':branch,'file':str(f),'sha256':sha(f)}
            receipt['cases'].append(row)
            if branch=='control':
                source=a.repaired/'results/replays-g1'/(old['name']+'.jsonl')
                dest=a.results/(name+'.jsonl')
                shutil.copy2(source,dest)
                receipt['reused_controls'].append({'name':name,'prior_spec_sha256':sha(old['file']),'result_sha256':sha(dest),'source':str(source),'field_identity':proof,'provenance_limit':'Copied trajectory hash records present bytes; prior execution receipt and public archive separately retain historical provenance. This copy operation alone does not establish independent immutability of prior results.'})
    (a.out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    fresh={**receipt,'cases':[c for c in receipt['cases'] if c['branch']!='control']}
    (a.out/'fresh-receipt.json').write_text(json.dumps(fresh,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'total_cases':len(receipt['cases']),'fresh_cases':len(fresh['cases']),'reused_exact_controls':len(receipt['reused_controls'])}))


if __name__=='__main__':
    main()
