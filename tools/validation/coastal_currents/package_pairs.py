"""Publish exact common-mask vectors in bounded, independently valid archives.

Dense values outside the explicit score mask are omitted; all original dense
files remain hashed on compute. Temporal sensitivities require adjacent common
rows, so every value used by those panels also survives this lossless selection.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    manifest={'scope':'Exact values on every original common finite/wet mask; unsupported dense values omitted. No dtype conversion. Each valid NPZ shard carries static geometry/time metadata and sparse row/column indices. Reconstruct missing cells as NaN and mask false. Adjacent-hour sensitivities require three common rows and are fully retained.','source_sha256':sha(Path(__file__)),'datasets':{},'files':[]}
    for source in sorted(a.input.glob('*-pairs.npz')):
        d=dict(np.load(source));mask=d['mask'];nt,nc=mask.shape
        dynamic={k:v for k,v in d.items() if v.shape==mask.shape}
        static={k:v for k,v in d.items() if k not in dynamic}
        rows,cols=np.where(mask)
        count=0
        for part,start in enumerate(range(0,nt,32)):
            select=(rows>=start)&(rows<start+32);rr,cc=rows[select],cols[select]
            values={k:v[rr,cc] for k,v in dynamic.items()}
            path=a.out/f'{source.stem}-{part:02}.npz'
            np.savez_compressed(path,time_index=rr,cell_index=cc,original_shape=np.array(mask.shape),**static,**values)
            with np.load(path) as check:
                if any(not np.array_equal(check[k],v,equal_nan=True) for k,v in values.items()):
                    raise ValueError('Evidence roundtrip changed scored values')
            if path.stat().st_size>=8_000_000:
                raise ValueError(f'Notebook asset too large: {path}')
            count+=len(rr)
            manifest['files'].append({'name':path.name,'bytes':path.stat().st_size,'sha256':sha(path),'pairs':len(rr),'hour_index_start':start,'hour_index_end_exclusive':min(start+32,nt)})
        if count!=int(mask.sum()):raise ValueError('Dropped common pairs')
        manifest['datasets'][source.stem]={'original_sha256':sha(source),'shape':list(mask.shape),'pairs':count,'dynamic_keys':list(dynamic),'static_keys':list(static)}
    (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'files':len(manifest['files']),'bytes':sum(f['bytes'] for f in manifest['files']),'largest':max(f['bytes'] for f in manifest['files']),'pairs':{k:v['pairs'] for k,v in manifest['datasets'].items()}}))


if __name__=='__main__':main()
