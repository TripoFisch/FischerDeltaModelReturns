"""Read retained SFBOFS headers/layout only; writes nothing on the inspected host."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import h5py

def clean(value):
    if isinstance(value, bytes): return value.decode('utf-8', 'replace')
    if isinstance(value, np.ndarray): return clean(value.tolist())
    if isinstance(value, (list,tuple)): return [clean(v) for v in value]
    if isinstance(value, np.generic): return clean(value.item())
    return value

root=Path('/srv/fdmr-data/bay/sf-bay-delta')
path=root/'template.nc'
out={'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size}
sys.path.insert(0,'/home/fdmr/fdmr/python')
from fdmr_plugins.fvcom.layout import Layout
from fdmr_plugins.fvcom.fields import when_of
layout=Layout.from_json((root/'layout.json').read_text())
with h5py.File(path) as f:
    out['global_attrs']={k:clean(v) for k,v in f.attrs.items() if k!='_NCProperties'}
    out['variables']={}
    for name in ['time','Times','Itime','Itime2','x','y','xc','yc','lon','lat','u','v','ua','va','h','siglev','siglay','angle','proj4']:
        if name not in f: continue
        ds=f[name]
        attrs={k:clean(v) for k,v in ds.attrs.items() if not k.startswith('_') and k not in ['DIMENSION_LIST','REFERENCE_LIST']}
        row={'shape':list(ds.shape),'dtype':str(ds.dtype),'attrs':attrs}
        if name in ['time','Times','Itime','Itime2','angle','proj4']: row['values']=clean(ds[:])
        out['variables'][name]=row
    lev=-np.asarray(f['siglev'][:],float)
    out['sigma']={'interfaces':lev[:,0].tolist(),'spatial_max_deviation':float(np.max(abs(lev-lev[:,:1]))),'thickness_min':float(np.diff(lev[:,0]).min()),'thickness_max':float(np.diff(lev[:,0]).max())}
    lo,hi=layout.span()
    with path.open('rb') as stream: stream.seek(lo); block=stream.read(hi-lo)
    out['decoded_unix_time']=when_of(layout,block,lo)
    out['layout_exact_comparison']={k:bool(np.array_equal(layout.decode(k,block,lo),f[k][:])) for k in ['time','zeta','u','v','temp','salinity']}
    # Small source-geometry fit, reporting basis alignment without deciding velocity semantics.
    lon=np.asarray(f['lon'][:],float);lon=np.where(lon>180,lon-360,lon)
    lat=np.asarray(f['lat'][:],float); x=np.asarray(f['x'][:],float);y=np.asarray(f['y'][:],float)
    chosen=(lon>-122.55)&(lon<-122.35)&(lat>37.70)&(lat<37.90)
    lon0=float(lon[chosen].mean());lat0=float(lat[chosen].mean())
    east=(lon[chosen]-lon0)*111320*np.cos(np.deg2rad(lat0));north=(lat[chosen]-lat0)*111320
    design=np.c_[np.ones(chosen.sum()),east,north]
    coef=np.linalg.lstsq(design,np.c_[x[chosen],y[chosen]],rcond=None)[0]
    residual=design@coef-np.c_[x[chosen],y[chosen]]
    out['near_gate_coordinate_basis']={'nodes':int(chosen.sum()),'origin_lon_lat':[lon0,lat0],'x_y_per_metre_approx_east_north':coef[1:].tolist(),'affine_max_residual_m':float(np.max(np.linalg.norm(residual,axis=1))),'east_vector_angle_degrees':float(np.rad2deg(np.arctan2(coef[1,1],coef[1,0])))}
print(json.dumps(out,indent=2,allow_nan=False))
