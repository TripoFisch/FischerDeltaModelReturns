"""Read-only publication inventory and crossing-direction diagnostic."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import fdmr_py
from scipy.spatial import cKDTree
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals
from fdmr_plugins.fvcom.mesh import boundary_edges, Coarse
from model import signed_integrals, wet_integrals


def epoch(s):return int(dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())


def load_fields(path, start, end, quality=True):
    hours={}
    for p in sorted(path.glob('*.fdf')):
        if p.name.count('.')>1 and not (quality and p.name.endswith('.quality.fdf')):continue
        if p.name[:10]<dt.datetime.fromtimestamp(start,dt.timezone.utc).strftime('%Y-%m-%d') or p.name[:10]>dt.datetime.fromtimestamp(end,dt.timezone.utc).strftime('%Y-%m-%d'):continue
        _,_,n,_,steps,t0,step,fs=fdmr_py.read_field_file(str(p))
        for k,_,v in fs:
            if len(v)!=steps*n:continue
            a=np.asarray(v,float).reshape(steps,n)
            for i in range(steps):
                t=t0+i*step
                if start<=t<=end:hours.setdefault(t,{})[k]=a[i]
    return hours


def plane(g):
    return SimpleNamespace(x=np.array(g['x']),y=np.array(g['y']),tri=np.array(g['triangles']),depth=np.array(g['depth_m']))


def budget(t,q):return signed_integrals(t,np.asarray(q))


def crossing_audit(pub,start,end):
    ix=json.loads((pub/'index.json').read_text());g=json.loads((pub/'geometry/bay.json').read_text());m=plane(g)
    net=json.loads((pub/'geometry/delta.json').read_text())
    join=next(j for j in ix['handoffs'] if j['from']=='delta' and j['to']=='bay')
    cr=list(join.get('cuts',[]))+[{**j,'at':j['fraction'],'inside':'down' if j['fraction']==1 else 'up'} for j in join.get('junctions',[])]
    edges=np.array(g['edges']['delta']);en=edge_normals(m,edges)
    mids=np.c_[(m.x[edges[:,0]]+m.x[edges[:,1]])/2,(m.y[edges[:,0]]+m.y[edges[:,1]])/2]
    xy=np.array([[c['x'],c['y']] for c in cr]);seg=cKDTree(xy).query(mids)[1]
    bh=load_fields(pub/'bay',start,end,False);dh=load_fields(pub/'delta',start,end,False)
    times=np.array(sorted(set(bh)&set(dh)))
    if len(times)<2:raise ValueError('Insufficient simultaneous Bay and Delta knots')
    q=[];bq=[]
    for t in times:
        d=dh[t];b=bh[t];q.append([(d['flow_up'][c['element']]*(1-c['at'])+d['flow_down'][c['element']]*c['at'])*(1 if c['inside']=='down' else -1) for c in cr])
        f=edge_flux(m,en,b['u'],b['v'],b['level']);bq.append([-f[seg==k].sum() for k in range(len(cr))])
    q=np.array(q);bq=np.array(bq);rows=[]
    for k,c in enumerate(cr):
        rows.append({'element':c['element'],'channel':net['elements'][c['element']]['id'],'at':c['at'],'inside':c['inside'],'lon':c.get('lon'),'lat':c.get('lat'),'edges':int((seg==k).sum()),
                     'delta_to_bay':budget(times,q[:,k]),'bay_inward':budget(times,bq[:,k]),
                     'maximum_discharge_mismatch_m3s':float(abs(q[:,k]-bq[:,k]).max()),
                     'inland_hour_fraction':float((q[:,k]<0).mean()),'minimum_q_m3s':float(q[:,k].min()),'maximum_q_m3s':float(q[:,k].max())})
    return {'version':ix.get('version'),'model_version':ix.get('model_version'),'knots':len(times),'start':int(times[0]),'end':int(times[-1]),'positive_direction':'Delta to Bay; signed_integrals outward refers to this diagnostic sign, not mesh outward',
            'total_across_individual_crossings':budget(times,q),'net_total_then_split':budget(times,q.sum(axis=1)),
            'crossings':rows,'note':'One-hour common knots, linear diagnostic flux between knots; shoreline-rounded published geometry can differ slightly from prepublication geometry. No parcel trajectory or observation skill inferred.'},times,q,bq


def inventory_audit(pub,raw,start,end):
    g=json.loads((pub/'geometry/bay.json').read_text());m=plane(g);h=load_fields(pub/'bay',start,end)
    coarse=Coarse.load(raw/'bay/mesh.npz');dist,ix=cKDTree(np.c_[coarse.x,coarse.y]).query(np.c_[m.x,m.y])
    if dist.max()>1:raise ValueError(f'Published/raw node identity failed {dist.max()}m')
    edges=boundary_edges(m.tri);en=edge_normals(m,edges)
    times=np.arange(start,end+1,3600);rows=[];saved={}
    for t in times:
        if t not in h:raise ValueError(f'Missing published hour {t}')
        b=h[t];stamp=dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y%m%dT%H%MZ.npz');p=raw/'bay/hours'/stamp
        if not p.exists():raise ValueError(f'Missing raw hour {stamp}')
        r=dict(np.load(p));r={k:np.asarray(v)[ix] for k,v in r.items() if np.asarray(v).shape==(len(coarse.x),)}
        row={'time':int(t)}
        for branch,d in [('raw_remapped',r),('published',b)]:
            depth=m.depth+d['level'];v,s=wet_integrals(m.x,m.y,m.tri,depth,d['salinity']);_,te=wet_integrals(m.x,m.y,m.tri,depth,d['temperature'])
            row[branch]={'water_m3':float(v.sum()),'salinity_psu_m3':float(s.sum()),'temperature_c_m3':float(te.sum())}
            f=edge_flux(m,en,d['u'],d['v'],d['level']);saved.setdefault(branch,[]).append(f)
        for field in ['salinity','temperature']:
            source=b.get(field+'_source')
            if source is not None:
                _,s=wet_integrals(m.x,m.y,m.tri,m.depth+b['level'],source)
                row['published'][field+'_source_proxy']=float(s.sum())
        row['current_increment_rms_mps']=float(np.sqrt(np.mean((b['u']-r['u'])**2+(b['v']-r['v'])**2)))
        rows.append(row)
    out={'knots':len(times),'node_identity_max_m':float(dist.max()),'rows':rows,'boundary':{}}
    for branch,flux in saved.items():
        led=budget(times,flux);dv=rows[-1][branch]['water_m3']-rows[0][branch]['water_m3'];led['storage_change_m3']=dv;led['storage_plus_outward_flux_m3']=dv+led['net_outward'];out['boundary'][branch]=led
    out['scope']='Represented fixed triangulation. Raw/remapped and published use identical rounded geometry. Full mesh boundary flux includes shore segments; not an FVCOM finite-volume budget. Storage compartments and exchange, precipitation/evaporation, density, sediment and external river source terms absent; residual diagnoses this published representation, not source-model mass closure.'
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--probe',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    results={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'probe':{},'windows':{},'units':'water m3, discharge m3/s, practical-salinity-volume PSU*m3 and Celsius-volume degreeC*m3; never kg salt or heat'}
    arrays={}
    for variant,path in [('dsm2',a.probe),('ours',a.probe/'versions/ours')]:
        try:
            r,t,q,bq=crossing_audit(path,epoch('2026-11-21T00:00:00Z'),epoch('2026-12-05T00:00:00Z'));results['probe'][variant]=r
            arrays.update({variant+'_time':t,variant+'_delta_q':q,variant+'_bay_q':bq})
        except (ValueError,KeyError,FileNotFoundError) as e:results['probe'][variant]={'failed_gate':str(e)}
    for name,start in [('storm_nov26','2026-11-26T00:00:00Z'),('recent_dec02','2026-12-02T00:00:00Z')]:
        try:results['windows'][name]=inventory_audit(a.input/'bay_publication',a.input,epoch(start),epoch(start)+48*3600)
        except (ValueError,KeyError,FileNotFoundError) as e:results['windows'][name]={'failed_gate':str(e)}
    np.savez_compressed(a.out/'flux-traces.npz',**arrays)
    (a.out/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'probe':{k:{x:v[x] for x in ['knots','start','end','failed_gate'] if x in v} for k,v in results['probe'].items()},'windows':{k:v.get('failed_gate','complete') for k,v in results['windows'].items()}}))


if __name__=='__main__':main()
