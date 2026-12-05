"""Package lossless scored rows and all raw trajectories in bounded assets.

Postprocessing only: it changes no coefficients, masks, scores or gates.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import tarfile
import numpy as np

LIMIT=8_000_000


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pack(out,name,items):
    """Recursively split coherent source groups only when an asset exceeds8MB."""
    target=out/(name+'.tar.gz')
    with tarfile.open(target,'w:gz',compresslevel=9) as archive:
        for path,member in items:archive.add(path,arcname=member,recursive=False)
    if target.stat().st_size>=LIMIT:
        target.unlink()
        if len(items)<=1:raise ValueError('Single public member requires explicit smaller representation: '+str(items[0][0]))
        middle=len(items)//2
        return pack(out,name+'-a',items[:middle])+pack(out,name+'-b',items[middle:])
    return [{'file':target.name,'bytes':target.stat().st_size,'sha256':sha(target),
             'members':[{'path':name,'bytes':path.stat().st_size,'sha256':sha(path)} for path,name in items]}]


def sparse_radar(source,out):
    with np.load(source) as loaded:data=dict(loaded)
    mask=data['mask'];flat=np.flatnonzero(mask.ravel());cells=mask.shape[1]
    keys=['observation','repeat24h',*[k for k in data if k.startswith('model_')]]
    if any(data[k].shape!=mask.shape for k in keys):raise ValueError('Scored vector shape differs from explicit common mask')
    if any(not np.isfinite(data[k].ravel()[flat]).all() for k in keys if k!='repeat24h'):
        raise ValueError('Scored support includes an invalid vector')
    stem=source.stem
    meta={k:data[k] for k in ['t','lat','lon','radar_flat_index','observation_xy','triangle','weight','triangle_id']}
    meta.update(mask_shape=np.array(mask.shape),scored_flat_indices=flat)
    meta_path=out/(stem+'-support.npz');np.savez_compressed(meta_path,**meta)
    assets=[{'file':meta_path.name,'bytes':meta_path.stat().st_size,'sha256':sha(meta_path),'role':'complete support and coordinate metadata'}]
    for part,start in enumerate(range(0,len(flat),25000)):
        inds=flat[start:start+25000]
        chunk={'row_flat_index':inds,'time_index':inds//cells,'cell_index':inds%cells,
               **{k:data[k].ravel()[inds] for k in keys}}
        path=out/(stem+'-vectors-'+str(part).zfill(3)+'.npz');np.savez_compressed(path,**chunk)
        with np.load(path) as held:
            for key,value in chunk.items():
                if held[key].dtype!=value.dtype or not np.array_equal(held[key],value,equal_nan=True):raise ValueError('Sparse evidence roundtrip changed scored values')
        assets.append({'file':path.name,'bytes':path.stat().st_size,'sha256':sha(path),'rows':len(inds),
                       'first_flat_index':int(inds[0]),'last_flat_index':int(inds[-1]),'role':'lossless scored vectors; original dtype retained'})
    if any(a['bytes']>=LIMIT for a in assets):raise ValueError('Public sparse evidence exceeds asset limit')
    return {'source_file':str(source),'source_sha256':sha(source),'scored_rows':len(flat),'shape':list(mask.shape),
            'vector_keys':keys,'assets':assets,'reconstruction':'All indexed rows exactly equal dense source arrays. Outside-mask rows were never scored and are intentionally excluded. Repeat24h retainsNaN where unavailable; repeat panels apply its finite mask. Zero baseline is exactly0 and needs no stored array.'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--radar',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    root=a.root;source=root/'eval-i2-source';assets=[]
    for folder,label in [('eval-i2-runs','paired'),('eval-i2-convergence-runs','convergence')]:
        receipt=json.loads((root/folder/'execution.json').read_text())
        if receipt.get('success') is not True or receipt.get('promotion_forbidden') is not True:raise ValueError('Complete rejected-diagnostic execution required')
        cases=receipt['cases']
        for branch in ['control','E3']:
            selected=[r for r in cases if ('-'+branch+'-dt') in r['name'] or r['name'].endswith('-'+branch)]
            items=[]
            for case in selected:
                path=root/folder/(case['name']+'.jsonl')
                if sha(path)!=case['output_sha256']:raise ValueError('Executed raw trajectory changed')
                items.append((path,label+'/'+path.name))
            expected=64 if label=='paired' else 12
            if len(items)!=expected:raise ValueError('Missing public trajectory cohort')
            assets.extend(pack(a.out,label+'-'+branch,items))
    for folder in ['eval-i2-specs','eval-i2-convergence-specs']:
        spec=json.loads((root/folder/'receipt.json').read_text());items=[]
        for case in spec['cases']:
            path=Path(case['file'])
            if sha(path)!=case['sha256']:raise ValueError('Frozen replay specification changed')
            items.append((path,folder+'/'+path.name))
        assets.extend(pack(a.out,folder,items))
    meta=[]
    for folder in ['eval-i2-preflight','eval-i2-native-probe','eval-i2-fields','eval-i2-specs','eval-i2-convergence-specs',
                   'eval-i2-runs','eval-i2-convergence-runs','eval-i2-execution']:
        name='execution.json' if folder.endswith('-runs') else 'receipt.json'
        path=root/folder/name
        meta.append((path,folder+'/'+name))
    for folder in ['eval-i2-dye-scores','eval-i2-convergence-scores']:
        meta.append((root/folder/'results.json',folder+'/results.json'))
    meta.extend([(a.radar/'results.json','radar/results.json'),(source/'eval-freeze.json','source/eval-freeze.json'),
                 (root/'run-eval-i2-preflight.py','orchestration/run-eval-i2-preflight.py'),
                 (root/'run-eval-i2-execution.py','orchestration/run-eval-i2-execution.py'),
                 (root/'eval-i3-radar-invocation.json','orchestration/eval-i3-radar-invocation.json')])
    assets.extend(pack(a.out,'receipts-and-scores',meta))
    archived_source=root/'eval-i2-source.tar.gz';copy=a.out/archived_source.name;shutil.copy2(archived_source,copy)
    assets.append({'file':copy.name,'bytes':copy.stat().st_size,'sha256':sha(copy),'role':'exact executedPython source and original fixed metric helpers'})
    for name in ['package_public.py','reproduce_public.py']:
        src=Path(__file__).with_name(name);target=a.out/name;shutil.copy2(src,target)
        assets.append({'file':target.name,'bytes':target.stat().st_size,'sha256':sha(target),'role':'exact evidence packaging or public-only metric reproduction source'})
    radar=[sparse_radar(a.radar/name,a.out) for name in ['instantaneous-pairs.npz','instantaneous-common-time-pairs.npz',
                                                     'hour_centered-common-time-pairs.npz','preceding_hour-common-time-pairs.npz']]
    manifest={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),
              'mode':'rejected_diagnostic','promotion_forbidden':True,'native_candidate_eligible':False,
              'assets':assets,'radar':radar,'maximum_asset_bytes':LIMIT,
              'exclusions':['Dense invalid/unscored radar vectors omitted; every scored row and exact source dtype is retained.',
                            'Full Bay/coast/river forcingFDF and native executables remain on compute. Exact field and binary hashes are retained in specifications/execution receipts; native source and coefficient evidence are supplied by the companion physical experiment.',
                            'Browser downloads reproduce scientific metrics/curves and support. A complete hydrodynamic replay also needs the full forcingFDF and native executable retained on compute. Raw physical forcing is not replaced with synthetic fields.']}
    for path in a.out.iterdir():
        if path.is_file() and path.stat().st_size>=LIMIT:raise ValueError('Asset exceeds browser limit: '+path.name)
    (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'assets':len(list(a.out.iterdir())),'bytes':sum(p.stat().st_size for p in a.out.iterdir()),
                      'radar_rows':sum(r['scored_rows'] for r in radar),'public_mask_roundtrip':'exact'}))


if __name__=='__main__':main()
