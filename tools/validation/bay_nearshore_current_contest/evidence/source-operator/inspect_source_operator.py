"""One retained template only; source/operator arithmetic, never an observation fit."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import h5py
sys.path.insert(0,'/home/fdmr/fdmr/python')
from fdmr_plugins.fvcom import fields, mesh
from fdmr_plugins.fvcom.layout import Layout
root=Path('/srv/fdmr-data/bay/sf-bay-delta')
c=mesh.Coarse.load(root/'mesh.npz')
layout=Layout.from_json((root/'layout.json').read_text())
lo,hi=layout.span()
with (root/'template.nc').open('rb') as f: f.seek(lo); block=f.read(hi-lo)
sigma=fields.sigma_interfaces(root/'template.nc')
t,actual=fields.hour(layout,block,lo,c,True,None,(sigma,2.0))
with h5py.File(root/'template.nc') as f:
    z=f['zeta'][0].astype(float)
    depth=f['h'][:].astype(float)[c.el_nodes].mean(axis=1)+z[c.el_nodes].mean(axis=1)
    depth=np.maximum(depth,0)
    # Literal physical metres of layer overlap; separately written from production's fraction weights.
    top=sigma[:-1,None]*depth[None,:];bottom=sigma[1:,None]*depth[None,:]
    cutoff=np.minimum(depth,np.maximum(2.0,bottom[0]))
    overlap=np.maximum(0,np.minimum(bottom,cutoff[None,:])-top)
    weights=overlap/np.maximum(cutoff,1e-20)[None,:]
    direct={}
    for name in ['u','v']:
        raw=f[name][0].astype(float)
        fine=(weights*raw).sum(axis=0)
        ok=c.el_owner>=0
        total=np.bincount(c.el_owner[ok],weights=c.el_area[ok],minlength=len(c.x))
        weighted=np.bincount(c.el_owner[ok],weights=c.el_area[ok]*fine[ok],minlength=len(c.x))
        value=np.divide(weighted,total,out=np.zeros_like(weighted),where=total>0)
        missing=total==0
        value[missing]=fine[c.el_near[missing]]
        direct[name]={'independent_surface_max_abs_mps':float(np.max(abs(value-actual[name+'_views'][0]))),'independent_surface_rms_mps':float(np.sqrt(np.mean((value-actual[name+'_views'][0])**2)))}
    lon=np.where(f['lon'][:]>180,f['lon'][:]-360,f['lon'][:]).astype(float)
    lat=f['lat'][:].astype(float)
    el_lon=lon[c.el_nodes].mean(axis=1);el_lat=lat[c.el_nodes].mean(axis=1)
    near=(el_lon>=-122.62)&(el_lon<=-122.36)&(el_lat>=37.70)&(el_lat<=37.90)
    top_thickness=bottom[0,near]
    valid=c.el_owner>=0
    xy=np.c_[f['x'][:],f['y'][:]].astype(float)
    centroid=xy[c.el_nodes].mean(axis=1)
    distance=np.linalg.norm(centroid[valid]-c.xy[c.el_owner[valid]],axis=1) if hasattr(c,'xy') else np.linalg.norm(centroid[valid]-np.c_[c.x,c.y][c.el_owner[valid]],axis=1)
    summary={'near_gate_source_elements':int(near.sum()),'top_layer_thicker_than_2m':int((top_thickness>2).sum()),'top_layer_thickness_m_percentiles':np.percentile(top_thickness,[0,25,50,75,95,100]).tolist(),'owned_fine_element_to_coarse_node_distance_m_percentiles':np.percentile(distance,[0,50,95,100]).tolist()}
cache=root/'hours/20261125T1500Z.npz'
with np.load(cache) as old:
    parity={k:{'max_abs':float(np.max(abs(actual[k]-old[k]))),'exact':bool(np.array_equal(actual[k],old[k]))} for k in ['u','v','level','u_views','v_views']}
out={'template_sha256':hashlib.sha256((root/'template.nc').read_bytes()).hexdigest(),'coarse_mesh_sha256':hashlib.sha256((root/'mesh.npz').read_bytes()).hexdigest(),'source_cache_sha256':hashlib.sha256(cache.read_bytes()).hexdigest(),'decoded_unix_time':t,'scope':'One source template, not all historical raw SFBOFS files; no observation scores or fitted parameters.','independent_surface_reconstruction':direct,'template_vs_same_time_retained_cache':parity,'vertical_and_coarsening_support':summary}
print(json.dumps(out,indent=2,allow_nan=False))
