"""Post-outcome diagnostic: P1 depth-transport divergence, not an adoption gate."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import fdmr_py

root=Path(sys.argv[1]); folder=root/'results/fields-h2/branches'
geo=json.loads((folder/'control/geometry/coast.json').read_text())
xy=np.c_[geo['x'],geo['y']]; tri=np.asarray(geo['triangles'],int); depth=np.asarray(geo['depth_m'])
dx=xy[tri[:,1]]-xy[tri[:,0]]; dy=xy[tri[:,2]]-xy[tri[:,0]]
area=np.abs(dx[:,0]*dy[:,1]-dx[:,1]*dy[:,0])/2
grad=np.linalg.inv(np.concatenate([np.ones((len(tri),3,1)),xy[tri]],axis=2))[:,1:,:]
edges={}
for nodes in tri:
    for a,b,c in [(nodes[0],nodes[1],nodes[2]),(nodes[1],nodes[2],nodes[0]),(nodes[2],nodes[0],nodes[1])]:
        edges.setdefault(tuple(sorted((a,b))),[]).append(c)
boundary=np.asarray([e for e,other in edges.items() if len(other)==1])
delta=xy[boundary[:,1]]-xy[boundary[:,0]]
normal=np.c_[delta[:,1],-delta[:,0]]
third=np.asarray([edges[tuple(e)][0] for e in boundary])
normal[np.einsum('ij,ij->i',normal,xy[third]-xy[boundary[:,0]])>0]*=-1
join={tuple(sorted(e)) for e in geo['edges']['bay']}
sea={tuple(sorted(e)) for e in geo['edges']['open']}
groups={'join':np.array([tuple(e) in join for e in boundary]),'sea':np.array([tuple(e) in sea for e in boundary])}
groups['land']=~(groups['join']|groups['sea'])
seam=np.isin(tri,np.unique(np.asarray(geo['edges']['bay']))).any(axis=1)

def read(name):
    held={}; hashes={}
    for p in sorted((folder/name/'coast').glob('*.fdf')):
        _,_,n,_,steps,t,dt,fields=fdmr_py.read_field_file(str(p))
        values={k:np.asarray(v,dtype=float).reshape(steps,n) for k,_,v in fields if k in ['u','v','level']}
        for i in range(steps):held[t+i*dt]=np.stack([values[k][i] for k in ['u','v','level']])
        hashes[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
    return np.array(sorted(held)),np.stack([held[t] for t in sorted(held)]),hashes

def summarize(x):
    return dict(rms=float(np.sqrt(np.mean(x*x))),max_abs=float(np.max(abs(x))),p95_abs=float(np.quantile(abs(x),.95)))

def measure(water):
    h=depth[None,:]+water[:,2]; assert h.min()>0
    uv=water[:,:2]; ht=h[:,tri]; ut=uv[:,:,tri]
    dh=np.einsum('tji,hti->htj',grad,ht)
    du=np.einsum('tji,hcti->htcj',grad,ut)
    divu=du[:,:,0,0]+du[:,:,1,1]
    # Integral mean of div(H*u), with H,u linear on each triangle.
    divhu=ht.mean(axis=2)*divu+np.einsum('htj,hjt->ht',dh,ut.mean(axis=3))
    he=h[:,boundary]; ue=uv[:,:,boundary]
    exact=np.einsum('hce,ec->he',((2*he[:,:,0]+he[:,:,1])[:,None]*ue[:,:,:,0]+(he[:,:,0]+2*he[:,:,1])[:,None]*ue[:,:,:,1])/6,normal)
    midpoint=np.einsum('hce,ec->he',he.mean(axis=2)[:,None]*ue.mean(axis=3),normal)
    integrated=divhu@area
    error=integrated-exact.sum(axis=1)
    assert np.max(abs(error))<1e-3, np.max(abs(error))
    return dict(divhu=divhu,divu=divu,exact=exact,midpoint=midpoint,integrated=integrated),float(h.min()),float(np.max(abs(error)))

held={}; result={}; sources={}
for branch in ['control','E1']:
    t,w,hashes=read(branch); measured,hmin,identity_error=measure(w)
    held[branch]=(t,w,measured);sources.update(hashes)
    result[branch]=dict(minimum_water_thickness_m=hmin,divergence_Hu_mps=summarize(measured['divhu']),
                       seam_divergence_Hu_mps=summarize(measured['divhu'][:,seam]),interior_divergence_Hu_mps=summarize(measured['divhu'][:,~seam]),
                       area_weighted_rms_divergence_Hu_mps=float(np.sqrt(np.mean((measured['divhu']**2)@area/area.sum()))),
                       velocity_divergence_per_s=summarize(measured['divu']),
                       exact_P1_integrated_boundary_m3s=summarize(measured['exact'].sum(axis=1)),
                       production_midpoint_boundary_m3s=summarize(measured['midpoint'].sum(axis=1)),
                       boundary_parts={k:{'exact_P1_product_m3s':summarize(measured['exact'][:,v].sum(axis=1)),
                                          'production_midpoint_m3s':summarize(measured['midpoint'][:,v].sum(axis=1))} for k,v in groups.items()},
                       divergence_theorem_max_error_m3s=identity_error)
assert np.array_equal(held['control'][0],held['E1'][0])
assert np.array_equal(held['control'][1][:,2],held['E1'][1][:,2])
change={k:held['E1'][2][k]-held['control'][2][k] for k in held['E1'][2]}
result['increment']=dict(divergence_Hu_mps=summarize(change['divhu']),
                        seam_divergence_Hu_mps=summarize(change['divhu'][:,seam]),
                        interior_divergence_Hu_mps=summarize(change['divhu'][:,~seam]),
                        exact_P1_integrated_boundary_m3s=summarize(change['exact'].sum(axis=1)),
                        production_midpoint_boundary_m3s=summarize(change['midpoint'].sum(axis=1)),
                        boundary_parts={k:{'exact_P1_product_m3s':summarize(change['exact'][:,v].sum(axis=1)),
                                           'production_midpoint_m3s':summarize(change['midpoint'][:,v].sum(axis=1))} for k,v in groups.items()})
print(json.dumps(dict(passed=True,created_as='Post-outcome explanatory diagnostic requested after radar/dye results; not a new promotion gate.',
                     hours=len(t),triangles=len(tri),seam_triangles=int(seam.sum()),results=result,
                     source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),field_sha256=sources,
                     scope='P1 velocity and H=published depth+level, positive everywhere. Exact mean divergence of quadratic H*u and exact boundary product integral. Production flux instead uses mean H times mean velocity per edge; both quadratures reported. Same levels mean the correction adds no storage tendency. This measures projected-field continuity residual, not observed transport error, and exposes rather than claims finite-volume closure.'),indent=2))
