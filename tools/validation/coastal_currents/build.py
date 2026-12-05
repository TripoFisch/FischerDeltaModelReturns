"""Reconstruct fixed surface/carrier controls and the single declared candidate."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import numpy as np
from scipy.spatial import cKDTree
from fdmr_plugins.fvcom import mesh as bm
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_plugins.roms import fields, grid, mesh as cm
from fdmr_runner.coast import Plane, bay_flows, join_parts, match_bay_crossings

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'nearshore_join'))
from reconstruct import START, END, file_time, published, parity, stamp
from build_branches import write_core


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--repaired', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    g = a.repaired/'results/branches-g3/repaired'
    bg = json.loads((g/'geometry/bay.json').read_text())
    cg = json.loads((g/'geometry/coast.json').read_text())
    full = bm.Coarse.load(a.original/'input/bay/mesh.npz')
    tt = np.arange(START, END+1, 3600)
    dist, used = cKDTree(np.c_[full.x, full.y]).query(np.c_[bg['x'], bg['y']])
    if dist.max()>1:
        raise ValueError('Repaired Bay source mapping failed')
    source = {file_time(f): f for f in (a.repaired/'additional/bay/hours').glob('*.npz')}
    source.update({file_time(f): f for f in (a.repaired/'additional/bay/forecast').glob('*.npz')})
    bayraw, baycorrected = {}, {}
    for t in tt:
        with np.load(source[t]) as d:
            r = {k:d[k] for k in ['u','v','level','u_views','v_views']}
        c = dict(np.load(a.repaired/'results/parity-g2/bay-full-corrected'/(stamp(t)+'.npz')))
        for k in ['u','v']:
            c[k+'_views'] = (r[k+'_views']+(c[k]-r[k])[None]).astype(np.float32)
        bayraw[int(t)], baycorrected[int(t)] = r,c
    bh = {t:{k:h[k][...,used] for k in h} for t,h in baycorrected.items()}
    bp = published(g/'bay')
    baypar = parity(bh,bp)
    if not all(v['gate_1e_4'] for v in baypar.values()):
        raise ValueError('Unchanged Bay carrier parity failed')
    donor = {**bg, 'join':bg['edges']['coast'], 'id':'bay'}
    m = cm.build(grid.Grid.load(a.original/'input/coast/grid.npz'), donor)
    m.depth = np.minimum(m.depth,100)
    if len(m.x)!=len(cg['x']) or not np.array_equal(m.tri,cg['triangles']) or np.max(np.hypot(m.x-cg['x'],m.y-cg['y']))>1:
        raise ValueError('Repaired coastal geometry identity failed')
    boxes = {file_time(f):f for f in (a.original/'input/coast/boxes').glob('*.npz') if file_time(f)>=START}
    boxes.update({file_time(f):f for f in (a.repaired/'additional/coast/forecast').glob('*.npz')})
    ts = np.array(sorted(boxes))
    if not np.all(np.diff(ts)==10800):
        raise ValueError('Coastal source gap')
    keys = ['u','v','level','u_views','v_views','u_top','v_top']
    at = {int(t):fields.on_mesh(m,{k:np.load(boxes[t])[k] for k in keys}) for t in ts}
    raw = fields.between(ts,at,tt)
    seg,cxy = join_parts(m,15000)
    td,q = bay_flows(donor,m,seg,bh)
    control = match_crossings(Plane(m.x,m.y,m.tri,m.depth),m.join.tolist(),m.open.tolist(),cxy,raw,tt,td,q,seg)
    cp = parity(control['data'],published(g/'coast'))
    if not all(v['gate_1e_4'] for v in cp.values()):
        raise ValueError('Unchanged coastal carrier parity failed')
    candidate = match_bay_crossings(donor,m,raw,bh,tt)
    branches = {'raw':raw,'control':control['data'],'E1':candidate['data']}
    arrays = {'t':tt,'bay_used':used,'coast_x':m.x,'coast_y':m.y,'coast_lon':m.lon,'coast_lat':m.lat,'coast_tri':m.tri,'coast_depth':m.depth,'coast_join':m.join,'coast_open':m.open,
              'full_bay_x':full.x,'full_bay_y':full.y,'full_bay_lon':full.lon,'full_bay_lat':full.lat,'full_bay_tri':full.tri,'full_bay_depth':full.depth}
    for name,hh in branches.items():
        for k in ['u','v','level','u_views','v_views']:
            arrays['coast_'+name+'_'+k] = np.stack([hh[t][k] for t in tt])
        # Existing correction explicitly shifts both depth views. Top-level
        # diagnostic receives the SAME barotropic increment; this is derived,
        # not a claim that the runner publishes a corrected u_top field.
        for k in ['u','v']:
            arrays['coast_'+name+'_'+k+'_top'] = np.stack([raw[t][k+'_top']+(hh[t][k]-raw[t][k]) for t in tt])
    for name,hh in [('raw',bayraw),('control',baycorrected)]:
        for k in ['u','v','level','u_views','v_views']:
            arrays['bay_'+name+'_'+k] = np.stack([hh[t][k] for t in tt])
    np.savez_compressed(a.out/'series.npz',**arrays)
    receipts=[]
    for name,hh in branches.items():
        dest=a.out/'branches'/name
        (dest/'geometry').mkdir(parents=True)
        shutil.copy2(g/'index.json',dest/'index.json')
        for reach in ['bay','coast','delta','canals']:
            shutil.copy2(g/'geometry'/(reach+'.json'),dest/'geometry'/(reach+'.json'))
            if reach!='coast':
                os.symlink((g/reach).resolve(),dest/reach,target_is_directory=True)
        receipts.extend(write_core(dest/'coast','coast',hh))
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(Path(__file__)),'plan_sha256':sha(Path(__file__).with_name('plan.json')),
            'decision_amendment_sha256':sha(Path(__file__).with_name('decision-amendment.json')),'series_sha256':sha(a.out/'series.npz'),'knots':len(tt),'bay_parity':baypar,'coast_parity':cp,
            'control':{'max_flow_error_m3s':float(np.max(abs(control['after']-control['target']))),'added_speed_mps':float(control['added_speed'])},
            'E1':{'max_flow_error_m3s':float(np.max(abs(candidate['after']-candidate['target']))),'added_speed_mps':float(candidate['added_speed']),'method':candidate['method']},
            'files':receipts,'inputs':{str(f):sha(f) for f in [*[source[t] for t in tt],*boxes.values(),g/'geometry/bay.json',g/'geometry/coast.json']},
            'scope':'Fixed 337-knot reconstructed historical carrier and layer fields. No issue-time forecast claim; source interpolation remains retrospective. Raw coastal tracer branch is knowingly flux-inconsistent diagnostic. Bay unchanged; all levels/K/geometry/storage identical.'}
    for key,obj in [('control',control),('E1',candidate)]:
        for name in ['target','noaa','after']:
            arrays[key+'_'+name]=np.asarray(obj[name])
    np.savez_compressed(a.out/'flow-ledger.npz',**{k:v for k,v in arrays.items() if k.startswith(('control_','E1_'))})
    (a.out/'receipt.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['knots','bay_parity','coast_parity','control','E1']}),flush=True)


if __name__=='__main__':
    main()
