"""Conditional one-snapshot historical diagnostic; see frozen snapshot-plan.json."""
import csv
import gzip
import hashlib
import json
import sys
import urllib.request
import zipfile
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
from parse_usgs import Reader, ensembles

MODEL_URL='https://www.ncei.noaa.gov/thredds/fileServer/model-sfbofs-files/2017/02/nos.sfbofs.fields.n003.20170227.t21z.nc'
MEMBER='2017_February/374906122281801_0_000_17-02-27_092302_ASC.TXT'
TARGET=datetime(2017,2,27,18,tzinfo=UTC)


def download(root):
    path=root/'originals'/'nos.sfbofs.fields.n003.20170227.t21z.nc'
    if path.exists() and (root/'evidence'/'snapshot-source.json').exists():
        prior=json.loads((root/'evidence'/'snapshot-source.json').read_text())
        h=hashlib.sha256()
        with path.open('rb') as f:
            while block:=f.read(1024*1024):h.update(block)
        if prior['bytes']!=path.stat().st_size or prior['sha256']!=h.hexdigest():raise ValueError('retained snapshot changed')
        return path
    receipt={'url':MODEL_URL,'retrieved_utc':datetime.now(UTC).isoformat(),'limit_bytes':60_000_000}
    digest=hashlib.sha256();n=0
    with urllib.request.urlopen(urllib.request.Request(MODEL_URL,headers={'User-Agent':'FDMR bounded historical current diagnostic'}),timeout=45) as response:
        receipt.update(status=response.status,headers=dict(response.headers))
        with path.with_suffix('.part').open('wb') as output:
            while block:=response.read(1024*1024):
                n+=len(block)
                if n>60_000_000:raise ValueError('source exceeds authorized60MB bound')
                output.write(block);digest.update(block)
    path.with_suffix('.part').replace(path)
    receipt.update(bytes=n,sha256=digest.hexdigest(),file=path.name)
    (root/'evidence'/'snapshot-source.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return path


def read_source(path):
    names=['lon','lat','nv','h','zeta','siglev','u','v','Itime','Itime2','wet_nodes','wet_cells']
    attrs={}
    if path.open('rb').read(3)==b'CDF':
        from scipy.io import netcdf_file
        with netcdf_file(path,mmap=False) as f:
            data={k:np.array(f.variables[k].data) for k in names}
            for k in ['time','u','v','siglev','h','zeta']:
                attrs[k]={n:(v.decode('utf8','replace') if isinstance(v,bytes) else str(v)) for n,v in f.variables[k]._attributes.items()}
    else:
        import h5py
        with h5py.File(path,'r') as f:
            data={k:f[k][:] for k in names}
            for k in ['time','u','v','siglev','h','zeta']:
                attrs[k]={n:(v.decode('utf8','replace') if isinstance(v,bytes) else str(v)) for n,v in f[k].attrs.items()}
    (path.parent.parent/'evidence'/'snapshot-native-attributes.json').write_text(json.dumps(attrs,indent=2)+'\n')
    if attrs['time'].get('units')!='days since 2013-01-01 00:00:00' or attrs['time'].get('time_zone')!='UTC':
        raise ValueError('unadmitted model epoch/time zone')
    source_time=datetime(2013,1,1,tzinfo=UTC)+timedelta(days=int(data['Itime'].ravel()[0]),milliseconds=int(data['Itime2'].ravel()[0]))
    if source_time!=TARGET:raise ValueError(f'wrong historical valid time {source_time}')
    for name,expected in [('u','eastward_sea_water_velocity'),('v','northward_sea_water_velocity')]:
        # Historical FVCOM capitalizes Northward in v.standard_name; its
        # Northward Water Velocity long_name independently agrees. Retain bytes.
        if attrs[name].get('standard_name','').lower()!=expected or attrs[name].get('units')!='meters s-1':
            raise ValueError('unadmitted velocity units/basis')
    return data,attrs,source_time


def barycentric(point,triangle):
    a,b,c=np.asarray(triangle,dtype=float)
    den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if den==0:return None
    x,y=point
    wa=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
    wb=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
    w=np.array([wa,wb,1-wa-wb])
    return w if np.min(w)>=-1e-10 and np.max(w)<=1+1e-10 else None


def vertical_average(edges,u,v,lo,hi):
    edges=np.asarray(edges,dtype=float);u=np.asarray(u,dtype=float);v=np.asarray(v,dtype=float)
    if not np.isfinite(lo) or not np.isfinite(hi) or not np.all(np.isfinite(edges)):return None
    if hi<=lo or edges.size!=u.size+1 or v.size!=u.size or np.any(np.diff(edges)<0):return None
    overlap=np.maximum(0.,np.minimum(edges[1:],hi)-np.maximum(edges[:-1],lo))
    if abs(overlap.sum()-(hi-lo))>1e-7:return None
    used=overlap>0
    if not np.all(np.isfinite(u[used])) or not np.all(np.isfinite(v[used])):return None
    return float(np.dot(overlap[used],u[used])/(hi-lo)),float(np.dot(overlap[used],v[used])/(hi-lo))


def scores(rows):
    if not rows:return {'pairs':0,'ensembles':0}
    obs=np.array([[r['obs_u'],r['obs_v']] for r in rows]);mod=np.array([[r['model_u'],r['model_v']] for r in rows])
    result={'pairs':len(rows),'ensembles':len({r['ensemble'] for r in rows})}
    for name,field in [('raw_native_sfbofs',mod),('zero',np.zeros_like(mod))]:
        err=field-obs;mse=np.sum(err**2,axis=1)
        by_ensemble=defaultdict(list)
        for r,value in zip(rows,mse):by_ensemble[r['ensemble']].append(value)
        result[name]={'vector_rmse_m_s':float(np.sqrt(mse.mean())),
                      'east_bias_m_s':float(err[:,0].mean()),'north_bias_m_s':float(err[:,1].mean()),
                      'speed_bias_m_s':float((np.linalg.norm(field,axis=1)-np.linalg.norm(obs,axis=1)).mean()),
                      'ensemble_balanced_vector_rmse_m_s':float(np.sqrt(np.mean([np.mean(v) for v in by_ensemble.values()]))) }
    result['raw_rmse_minus_zero_m_s']=result['raw_native_sfbofs']['vector_rmse_m_s']-result['zero']['vector_rmse_m_s']
    return result


def run(root):
    path=download(root)
    data,attrs,valid_time=read_source(path)
    vertices=np.asarray(data['nv'],dtype=int).T-1
    lon=(np.asarray(data['lon'],float)+180)%360-180
    coords=np.column_stack([lon,data['lat']]);triangles=coords[vertices]
    geometry={'raw_longitude_range':[float(np.min(data['lon'])),float(np.max(data['lon']))],
              'normalized_longitude_range':[float(np.min(lon)),float(np.max(lon))],
              'latitude_range':[float(np.min(data['lat'])),float(np.max(data['lat']))],
              'wet_cell_values':np.unique(data['wet_cells']).tolist(),
              'wet_node_values':np.unique(data['wet_nodes']).tolist(),
              'longitude_conversion':'Exact geographic convention wrap: (lon+180)%360-180, float64 arithmetic; no spatial relocation.'}
    (root/'evidence'/'snapshot-geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')
    bboxlo=triangles.min(axis=1);bboxhi=triangles.max(axis=1)
    counts=Counter();pairs=[];profiles=[]
    with zipfile.ZipFile(root/'originals'/'2017_February.zip') as archive,archive.open(MEMBER) as raw:
        for e in ensembles(Reader(raw,MEMBER),{'status':'verified','offset_seconds':-28800}):
            counts['transect_ensembles']+=1
            t=datetime.fromisoformat(e['clock_utc']);dt=(t-TARGET).total_seconds()
            if abs(dt)>300:continue
            counts['nominal_time_window_ensembles']+=1
            if not e['navigation_valid']:
                counts['invalid_navigation_ensembles']+=1;continue
            point=np.array([e['longitude'],e['latitude']])
            candidates=np.flatnonzero(np.all(point>=bboxlo-1e-10,axis=1)&np.all(point<=bboxhi+1e-10,axis=1))
            face=None
            for candidate in candidates:
                weights=barycentric(point,triangles[candidate])
                if weights is not None:face=int(candidate);break
            if face is None:
                counts['outside_native_mesh_ensembles']+=1;continue
            nodes=vertices[face]
            if data['wet_cells'][0,face]!=1 or np.any(data['wet_nodes'][0,nodes]!=1):
                counts['dry_native_ensembles']+=1;continue
            h=np.asarray(data['h'][nodes],float);zeta=np.asarray(data['zeta'][0,nodes],float)
            sigma=np.asarray(data['siglev'][:,nodes],float)
            edges=(-(h+zeta)[None,:]*sigma)@weights
            u=np.asarray(data['u'][0,:,face],float);v=np.asarray(data['v'][0,:,face],float)
            pid=len(profiles)
            profiles.append({'ensemble':e['number'],'clock_utc':e['clock_utc'],'offset_seconds':dt,
                             'point_lon_lat':point.tolist(),'face_zero_based':face,'nodes_zero_based':nodes.tolist(),
                             'triangle_lon_lat':triangles[face].tolist(),'barycentric':weights.tolist(),
                             'h_nodes_m':h.tolist(),'zeta_nodes_m':zeta.tolist(),'siglev_nodes':sigma.tolist(),
                             'depth_interfaces_m':edges.tolist(),'native_layer_u':u.tolist(),'native_layer_v':v.tolist()})
            middle_lo,middle_hi=e['measured_middle_bounds_m']
            for b in e['bins']:
                counts['window_exported_bins']+=1
                if b['east_m_s'] is None or b['north_m_s'] is None:
                    counts['missing_observed_vector_bins']+=1;continue
                if not middle_lo<=b['depth_m']<=middle_hi:
                    counts['outside_measured_middle_bins']+=1;continue
                counts['finite_measured_bins_before_model_support']+=1
                lo,hi=b['cell_interval_m'];pred=vertical_average(edges,u,v,lo,hi)
                if pred is None:
                    counts['unsupported_model_depth_or_layer_bins']+=1;continue
                z=b['depth_m'];group=next((label for lim,label in [(2,'0-2m'),(10,'2-10m'),(30,'10-30m'),(60,'30-60m')] if z<lim),'60m+')
                pairs.append({'profile':pid,'ensemble':e['number'],'clock_utc':e['clock_utc'],'offset_seconds':dt,
                              'depth_m':z,'cell_low_m':lo,'cell_high_m':hi,'depth_group':group,'percent_good':b['percent_good'],
                              'obs_u':b['east_m_s'],'obs_v':b['north_m_s'],'model_u':pred[0],'model_v':pred[1]})
    (root/'evidence'/'snapshot-mask-counts.json').write_text(json.dumps(dict(counts),indent=2)+'\n')
    if not pairs:raise ValueError('no supported pairs; inspect preserved source and mask counts')
    with (root/'evidence'/'snapshot-pairs.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(pairs[0]));writer.writeheader();writer.writerows(pairs)
    with gzip.open(root/'evidence'/'snapshot-profiles.json.gz','wt') as f:json.dump(profiles,f)
    panels={}
    for name,rows in [('all_finite_measured',pairs),('percent_good_100',[r for r in pairs if r['percent_good']==100])]:
        panels[name]={'all_depths':scores(rows),'depths':{g:scores([r for r in rows if r['depth_group']==g]) for g in ['0-2m','2-10m','10-30m','30-60m','60m+']}}
    result={'scope':'Conditional nominal-time single-snapshot diagnostic; not strict averaged-support skill or forecast validation.',
            'model_time_utc':valid_time.isoformat(),'observation_member':MEMBER,'model_attributes':attrs,'counts':dict(counts),
            'profile_count':len(profiles),'source_native_faces':len({p['face_zero_based'] for p in profiles}),
            'min_observation_offset_s':min(p['offset_seconds'] for p in profiles),'max_observation_offset_s':max(p['offset_seconds'] for p in profiles),
            'panels':panels,'assumptions':['Native and observation geographic coordinates share conventional GPS geographic basis; USGS realization is undocumented.','Ensemble start used as nominal time; actual five-ping averaging interval remains unspecified.','Single instantaneous model snapshot stands for samples within +/-5min; no temporal interpolation or phase fitting.']}
    (root/'evidence'/'snapshot-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':run(Path(sys.argv[1]))
