"""Whole-domain overlap and same-knot seam diagnostics; no observation score."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree
from shapely import Polygon, STRtree, intersection, area
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals
from fdmr_runner.coast import bay_flows, join_parts
from reconstruct import published


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plane(g):
    return SimpleNamespace(x=np.array(g['x']), y=np.array(g['y']), tri=np.array(g['triangles']), depth=np.array(g['depth_m']))


def polygons(m):
    xy=np.c_[m.x, m.y]
    return np.array([Polygon(xy[t]) for t in m.tri], dtype=object)


def measure(root):
    bg=json.loads((root/'geometry/bay.json').read_text())
    cg=json.loads((root/'geometry/coast.json').read_text())
    b,c=plane(bg),plane(cg)
    bp,cp=polygons(b),polygons(c)
    pairs=STRtree(cp).query(bp,predicate='intersects')
    overlap=area(intersection(bp[pairs[0]],cp[pairs[1]]))
    positive=overlap>1e-4
    c.join=np.array(cg['edges']['bay'],int)
    c.open=np.array(cg['edges']['open'],int)
    seg,_=join_parts(c,15000)
    bh,ch=published(root/'bay'),published(root/'coast')
    if set(bh)!=set(ch):raise ValueError('Different carrier time support')
    donor={**bg,'join':bg['edges']['coast']}
    td,target=bay_flows(donor,c,seg,bh)
    ce=edge_normals(c,c.join)
    received=np.array([np.bincount(seg,weights=-edge_flux(c,ce,ch[t]['u'],ch[t]['v'],ch[t]['level']),minlength=target.shape[1]) for t in td])
    nodes=np.unique(c.join)
    d,ix=cKDTree(np.c_[b.x,b.y]).query(np.c_[c.x[nodes],c.y[nodes]])
    if d.max()>1:raise ValueError('Mismatched requested seam node')
    jump=np.array([np.hypot(bh[t]['u'][ix]-ch[t]['u'][nodes],bh[t]['v'][ix]-ch[t]['v'][nodes]) for t in td])
    return {'bay_triangles':len(b.tri),'coast_triangles':len(c.tri),'bay_area_m2':float(area(bp).sum()),'coast_area_m2':float(area(cp).sum()),
            'whole_mesh_positive_overlap_m2':float(overlap[positive].sum()),'positive_overlap_triangle_pairs':int(positive.sum()),
            'overlap_numerical_area_threshold_m2':1e-4,'all_intersection_area_m2':float(overlap.sum()),
            'requested_bay_join_edges':len(bg['edges']['coast']),'coast_join_edges':len(c.join),'shared_nodes':len(nodes),
            'knots':len(td),'start':int(td[0]),'end':int(td[-1]),'source_operator':'Dissolved carried Bay depth mean/coast upper100m, full depth where shallower; not surface radar operator.',
            'segment_flow_residual_m3s':{'max_abs':float(np.max(abs(received-target))),'rms':float(np.sqrt(np.mean((received-target)**2)))},
            'total_flow_residual_m3s':{'max_abs':float(np.max(abs(received.sum(axis=1)-target.sum(axis=1)))),'rms':float(np.sqrt(np.mean((received.sum(axis=1)-target.sum(axis=1))**2)))},
            'paired_carried_velocity_jump_mps':{'rms':float(np.sqrt(np.mean(jump**2))),'p95':float(np.quantile(jump,.95)),'max':float(jump.max())},
            'source_hashes':{str(p.relative_to(root)):sha(p) for p in [root/'geometry/bay.json',root/'geometry/coast.json',*sorted((root/'bay').glob('*.fdf')),*sorted((root/'coast').glob('*.fdf'))]}}


def main():
    p=argparse.ArgumentParser();p.add_argument('branches',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    result={name:measure(a.branches/name) for name in ['archived','reconstructed','repaired']}
    # Compare current jumps on EXACTLY the same geographic nodes, in addition
    # to each branch's own seam. New seam nodes must not change the denominator.
    ref=json.loads((a.branches/'archived/geometry/coast.json').read_text())
    ni=np.unique(np.asarray(ref['edges']['bay'],int));xy=np.c_[np.asarray(ref['x'])[ni],np.asarray(ref['y'])[ni]]
    maps={};valid=np.ones(len(xy),bool)
    for branch in ['archived','reconstructed','repaired']:
        maps[branch]={}
        for reach,partner in [('bay','coast'),('coast','bay')]:
            g=json.loads((a.branches/branch/'geometry'/(reach+'.json')).read_text());jj=np.unique(np.asarray(g['edges'][partner],int))
            d,k=cKDTree(np.c_[np.asarray(g['x'])[jj],np.asarray(g['y'])[jj]]).query(xy)
            valid&=d<=1;maps[branch][reach]=jj[k]
    common={}
    for branch in maps:
        hh={reach:published(a.branches/branch/reach) for reach in ['bay','coast']}
        bi=maps[branch]['bay'][valid];ci=maps[branch]['coast'][valid]
        jump=np.array([np.hypot(hh['bay'][t]['u'][bi]-hh['coast'][t]['u'][ci],hh['bay'][t]['v'][bi]-hh['coast'][t]['v'][ci]) for t in sorted(hh['bay'])])
        common[branch]={'rms_mps':float(np.sqrt(np.mean(jump**2))),'p95_mps':float(np.quantile(jump,.95)),'max_mps':float(jump.max())}
    result['common_seam_current_support']={'nodes':int(valid.sum()),'xy':xy[valid].tolist(),'knots':337,'branches':common}
    result['scope']='Whole-mesh geometric overlap and all337 same-knot carrier diagnostics. Small matched total/segment flow does not prove pointwise velocity continuity, environmental skill or salt/heat conservation.'
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'common_seam_current_support':{k:v for k,v in result['common_seam_current_support'].items() if k!='xy'},'overlap':{k:result[k]['whole_mesh_positive_overlap_m2'] for k in ['archived','reconstructed','repaired']}}))


if __name__=='__main__':main()
