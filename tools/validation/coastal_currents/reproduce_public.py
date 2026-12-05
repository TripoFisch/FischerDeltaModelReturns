"""Recompute all radar panels using only extracted public sparse evidence."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from score_radar import panels,time_panels


def load_pairs(root,manifest,name):
    meta=manifest['datasets'][name];d={};seen=np.zeros(meta['shape'],bool)
    parts=sorted(root.glob(name+'-*.npz'))
    for path in parts:
        z=dict(np.load(path));rr,cc=z['time_index'],z['cell_index']
        if seen[rr,cc].any():raise ValueError('Duplicate evidence pair')
        seen[rr,cc]=True
        if not d:
            d={k:z[k] for k in meta['static_keys']}
            for k in meta['dynamic_keys']:
                dtype=z[k].dtype
                d[k]=np.full(meta['shape'],False if dtype==bool else np.nan,dtype=dtype)
        for k in meta['dynamic_keys']:d[k][rr,cc]=z[k]
    if int(seen.sum())!=meta['pairs'] or not np.array_equal(d['mask'],seen):raise ValueError('Incomplete score support')
    return d


def compare(a,b,path=''):
    if isinstance(a,dict):
        if set(a)!=set(b):raise ValueError(f'Keys differ at{path}')
        return sum(compare(a[k],b[k],path+'/'+k) for k in a)
    if isinstance(a,list):
        if len(a)!=len(b):raise ValueError('Length mismatch')
        return sum(compare(x,y,path) for x,y in zip(a,b,strict=True))
    if isinstance(a,(float,int)) and not isinstance(a,bool):
        if not np.isclose(a,b,atol=1e-12,rtol=1e-12):raise ValueError(f'Metric differs{path}: {a}vs{b}')
        return 1
    if a!=b:raise ValueError(f'Value differs{path}')
    return 1


def main():
    p=argparse.ArgumentParser();p.add_argument('extracted',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    manifest=json.loads((a.extracted/'pairs/manifest.json').read_text());plan=json.loads((a.extracted/'source/plan.json').read_text());reference=json.loads((a.extracted/'radar/results.json').read_text())
    checks=0
    for name,reach in [('coast-pairs','coast'),('bay-pairs','bay'),('source-overlap-pairs','source_overlap')]:
        data=load_pairs(a.extracted/'pairs',manifest,name)
        checks+=compare(panels(data,plan),reference['panels'][reach],reach)
        if reach!='source_overlap':checks+=compare(time_panels(data,plan),reference['time_operator_sensitivity'][reach],reach+'/time')
    result={'checks':checks,'discrepancies':0,'scope':'Reproduced every primary/nearest/repeat/source-overlap/time-sensitive radar panel using only public sparse vectors and frozen source/plan; no remote dense arrays.'}
    a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))


if __name__=='__main__':main()
