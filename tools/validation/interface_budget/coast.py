"""Frozen same-support coast correction and radar diagnostic; no forecast claim."""
from __future__ import annotations
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
import fdmr_py
from scipy.spatial import cKDTree
from fdmr_plugins.roms import grid,mesh,fields
from fdmr_plugins.fvcom.correct import match_crossings,seam
from fdmr_runner.coast import partner,join_parts,bay_flows,join_nodes,Plane
from model import wet_integrals,vector_scores
from run import epoch,load_fields


def views(path,start,end,hours):
    for p in sorted(path.glob('*.views.fdf')):
        _,_,n,_,steps,t0,step,fs=fdmr_py.read_field_file(str(p))
        for k,_,v in fs:
            a=np.array(v).reshape(steps,2,n)
            for i in range(steps):
                t=t0+i*step
                if start<=t<=end:hours.setdefault(t,{})[k+'_views']=a[i]
    return hours


def radar_check(r,m,hours,branches,start,end):
    select=(r['t']>=start)&(r['t']<=end)
    valid=np.isfinite(r['u'])&np.isfinite(r['v']);good=valid[select].mean(axis=0)>=.5
    iy,ix=np.where(good);lon=r['lon'][ix];lat=r['lat'][iy]
    # Local geographic metric, identically applied to every candidate.
    xy=np.c_[m.lon*np.cos(np.radians(38))*111000,m.lat*111000]
    dist,node=cKDTree(xy).query(np.c_[lon*np.cos(np.radians(38))*111000,lat*111000])
    near=dist<=2000;iy,ix,node,lon,lat=iy[near],ix[near],node[near],lon[near],lat[near]
    paired={k:[] for k in branches};obs=[];where=[];times=[]
    lookup={int(t):i for i,t in enumerate(r['t'])}
    for t in sorted(hours):
        if t not in lookup:continue
        i=lookup[t];o=r['u'][i,iy,ix]+1j*r['v'][i,iy,ix];vals={}
        for name,(hh,uk,vk,view) in branches.items():
            d=hh[t];u,v=d[uk],d[vk]
            if view is not None:u,v=u[view],v[view]
            vals[name]=u[node]+1j*v[node]
        mask=np.isfinite(o)
        for v in vals.values():mask&=np.isfinite(v)
        obs.extend(o[mask]);where.extend(zip(lat[mask],lon[mask]));times.extend([t]*int(mask.sum()))
        for name,v in vals.items():paired[name].extend(v[mask])
    o=np.array(obs);where=np.array(where);out={}
    boxes={'all':[-90,90,-180,180],'Reyes_Bodega':[38,38.3,-123.4,-122.8],'join':[37.55,38,-123.1,-122.85],'Half_Moon':[37.2,37.55,-122.9,-122.3],'shelf':[37.2,38.3,-123.7,-123.2]}
    if not len(o):return {'failed_gate':'No common finite radar pairs'}
    for name,(s,n,w,e) in boxes.items():
        mask=(where[:,0]>=s)&(where[:,0]<=n)&(where[:,1]>=w)&(where[:,1]<=e)
        out[name]={'pairs':int(mask.sum()),'hours':len(set(np.array(times)[mask])),
                   'scores':{k:vector_scores(o[mask],np.array(v)[mask]) for k,v in paired.items()} if mask.sum()>=24 else {},
                   'gate':'pass' if mask.sum()>=24 else 'insufficient pairs'}
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    donor=partner(a.input/'bay_publication','coast');g=grid.Grid.load(a.input/'coast/grid.npz');m=mesh.build(g,donor);m.depth=np.minimum(m.depth,100)
    pg=json.loads((a.input/'coast_publication/geometry/coast.json').read_text())
    if len(pg['x'])!=len(m.x) or np.max(np.hypot(m.x-pg['x'],m.y-pg['y']))>1:raise ValueError('Coast mesh identity failed')
    boxes={epoch(dt.datetime.strptime(p.stem,'%Y%m%dT%H%MZ').replace(tzinfo=dt.timezone.utc).isoformat()):p for p in (a.input/'coast/boxes').glob('*.npz')}
    ts=np.array(sorted(boxes));at={t:fields.on_mesh(m,dict(np.load(boxes[t]))) for t in ts};allhours=fields.between(ts,at,np.arange(ts[0],ts[-1]+1,3600))
    seg,points=join_parts(m,15000);jn,bn=join_nodes(donor,m);r=dict(np.load(a.input/'coast/hfradar_ucsdHfrW2.npz'))
    out={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'scope':'Reused historical raw WCOFS remapped upper100m and2m surface vs archived corrected publication. HF radar may be assimilated into WCOFS; these pairs are not independent validation. Reconstructed seam uses latest frozen Bay donor, with parity explicitly checked against older coast publication. Inventories are proxies, not mass salt/heat. No density feedback.', 'windows':{}}
    for name,s in [('storm_nov26','2026-11-26T00:00:00Z'),('recent_dec02','2026-12-02T00:00:00Z')]:
        start=epoch(s);end=start+172800;tt=np.arange(start,end+1,3600)
        try:
            raw={t:allhours[t] for t in tt};bh=load_fields(a.input/'bay_publication/bay',start,end);td,q=bay_flows(donor,m,seg,bh)
            mc=match_crossings(Plane(m.x,m.y,m.tri,m.depth),m.join,m.open,points,raw,tt,td,q,seg)
            current=mc['data'];quality={}
            for field in ['salinity','temperature']:
                series=np.array([bh[t][field][bn] for t in td]);quality[field]=(td,series)
            fixed=dict(current)
            check=seam(fixed,Plane(m.x,m.y,m.tri,m.depth),jn,quality,5000)
            published=views(a.input/'coast_publication/coast',start,end,load_fields(a.input/'coast_publication/coast',start,end))
            miss=max(float(np.max(np.hypot(current[t]['u']-published[t]['u'],current[t]['v']-published[t]['v']))) for t in tt)
            panel={'knots':len(tt),'reconstruction_max_velocity_difference_mps':miss,'reconstructed_current_matches_archive_at_1e_4mps':miss<=1e-4,
                   'maximum_reconstructed_crossing_discharge_error_m3s':float(abs(mc['after']-mc['target']).max()),'maximum_added_current_mps':mc['added_speed'],'quality_seam':check,'inventories':[]}
            for t in tt:
                row={'time':int(t)}
                for branch,hh in [('raw_remapped',raw),('reconstructed_seam',fixed),('archived_publication',published)]:
                    d=hh[t];dep=m.depth+d['level'];v,si=wet_integrals(m.x,m.y,m.tri,dep,d['salinity']);_,te=wet_integrals(m.x,m.y,m.tri,dep,d['temperature'])
                    row[branch]={'volume_m3':float(v.sum()),'salinity_psu_m3':float(si.sum()),'temperature_c_m3':float(te.sum())}
                panel['inventories'].append(row)
            branches={'raw_surface2m':(raw,'u_views','v_views',0),'published_surface2m':(published,'u_views','v_views',0),'raw_upper100m':(raw,'u','v',None),'published_upper100m':(published,'u','v',None),'raw_top_level':(raw,'u_top','v_top',None)}
            panel['radar']=radar_check(r,m,raw,branches,start,end)
            out['windows'][name]=panel
        except (ValueError,KeyError,FileNotFoundError) as e:out['windows'][name]={'failed_gate':str(e)}
    (a.out/'coast-results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:{z:v[z] for z in ['failed_gate','knots','reconstruction_max_velocity_difference_mps'] if z in v} for k,v in out['windows'].items()}))


if __name__=='__main__':main()
