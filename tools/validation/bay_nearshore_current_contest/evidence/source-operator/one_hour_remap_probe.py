"""Read-only retained-face versus existing coarse operator, not observation scores."""
import hashlib, json
from pathlib import Path
import numpy as np
import h5py

def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def difference(a,b):
    d=np.asarray(a,float)-np.asarray(b,float)
    mag=np.linalg.norm(d,axis=1)
    return {'n':len(d),'vector_rms_mps':float(np.sqrt(np.mean(mag**2))),'mean_east_north_difference_mps':d.mean(axis=0).tolist(),'vector_difference_mps_percentile_50_95_100':np.percentile(mag,[50,95,100]).tolist()}

def main(request,plan):
    root=Path('/srv/fdmr-data/bay/sf-bay-delta')
    source=root/'template.nc'; cache=root/'hours/20261125T1500Z.npz'
    bound={source:plan['template_sha256'],cache:plan['cache_sha256'],root/'mesh.npz':plan['mesh_sha256']}
    assert all(digest(p)==h for p,h in bound.items())
    with h5py.File(source) as f:
        xy=np.c_[f['x'][:],f['y'][:]].astype(float)
        tri=f['nv'][:].T.astype(int)-1
        sigma=-np.asarray(f['siglev'][:,0],float)
        zeta=f['zeta'][0].astype(float)
        depth=f['h'][:].astype(float)[tri].mean(axis=1)+zeta[tri].mean(axis=1)
        raw=np.stack([f['u'][0],f['v'][0]],axis=-1).astype(float)
        source_unix=1356998400+float(f['time'][0]);assert source_unix==request['time']
    # Use unrounded source sigma; the existing coarse extractor rounds its common interfaces.
    # This <=float32-level difference is reported separately against rounded arithmetic below.
    def surface(levels):
        top=levels[:-1,None]*depth[None,:]; bot=levels[1:,None]*depth[None,:]
        cutoff=np.minimum(depth,np.maximum(2.0,bot[0]))
        w=np.maximum(0,np.minimum(bot,cutoff[None,:])-top)/np.maximum(cutoff,1e-20)[None,:]
        return np.sum(w[:,:,None]*raw,axis=0)
    # Match the existing operator's exact interfaces for remapping-only comparison.
    fine_surface=surface(np.round(sigma,6));fine_surface_unrounded=surface(sigma)
    xx=xy[tri];low=xx.min(axis=1);high=xx.max(axis=1)
    with np.load(cache) as f:
        coarse_views=np.stack([f['u_views'][0],f['v_views'][0]],axis=-1)
        coarse_level=f['level']
    rows=[]
    for point in request['points']:
        p=np.asarray(point['xy'],float)
        choices=np.flatnonzero(((p>=low-1e-7)&(p<=high+1e-7)).all(axis=1))
        found=-1;weights=None
        for face in choices:
            corners=xx[face]
            matrix=np.column_stack([corners[1]-corners[0],corners[2]-corners[0]])
            if np.linalg.det(matrix)==0:continue
            b,c=np.linalg.solve(matrix,p-corners[0]); w=np.array([1-b-c,b,c])
            if w.min()>=-1e-10:found=int(face);weights=w;break
        nodes=np.asarray(point['source_coarse_nodes'],int);bary=np.asarray(point['barycentric_weight'],float)
        assert abs(bary.sum()-1)<1e-10 and bary.min()>=-1e-10
        coarse_depth=np.asarray(point['serialized_depth'])+coarse_level[nodes]
        fine_wet=found>=0 and depth[found]>=.1
        coarse_wet=bool((coarse_depth>=.1).all())
        row={**point,'fine_face':found,'fine_weight':None if weights is None else weights.tolist(),'fine_depth_m':None if found<0 else float(depth[found]),'fine_top_layer_thickness_m':None if found<0 else float(np.round(sigma,6)[1]*depth[found]),'coarse_node_depth_m':coarse_depth.tolist(),'fine_wet':bool(fine_wet),'coarse_wet':coarse_wet,'common':bool(fine_wet and coarse_wet),'coarse2m':np.sum(coarse_views[nodes]*bary[:,None],axis=0).tolist(),'fine2m':None if found<0 else fine_surface[found].tolist(),'fineTop':None if found<0 else raw[0,found].tolist()}
        rows.append(row)
    panels={}
    for name in plan['panels']:
        group=[]
        for row in rows:
            near=37.72<=row['lat']<=37.90 and -122.65<=row['lon']<=-122.40
            include=name=='all_Bay' or (near and (name=='near_Gate' or (name=='near_Gate_inside' and row['inside_gate']) or (name=='near_Gate_outside' and not row['inside_gate'])))
            if include:group.append(row)
        panels[name]={}
        for support in ['all_fixed_grid_points','finite_radar_at_hour']:
            original=[r for r in group if support=='all_fixed_grid_points' or r['radar_finite_at_hour']]
            common=[r for r in original if r['common']]
            value={'original_points':len(original),'common_points':len(common),'native_missing_ids':[r['radar_flat_id'] for r in original if r['fine_face']<0],'native_dry_ids':[r['radar_flat_id'] for r in original if r['fine_face']>=0 and not r['fine_wet']],'coarse_dry_ids':[r['radar_flat_id'] for r in original if not r['coarse_wet']]}
            if common:
                for a,b,key in [('coarse2m','fine2m','remapping'),('fine2m','fineTop','vertical_operator'),('coarse2m','fineTop','combined')]:value[key]=difference([r[a] for r in common],[r[b] for r in common])
            panels[name][support]=value
    assert all(digest(p)==h for p,h in bound.items())
    result={'scope':'One retained hour, operator differences only; no observation values/scores, no native field reconstruction, no skill/causation claim.','plan':plan,'input_hashes':{str(p):h for p,h in bound.items()},'source_unix':source_unix,'sigma_rounding_max_surface_component_difference_mps':float(np.max(abs(fine_surface-fine_surface_unrounded))),'panels':panels,'points':rows}
    print(json.dumps(result,indent=2,allow_nan=False))
