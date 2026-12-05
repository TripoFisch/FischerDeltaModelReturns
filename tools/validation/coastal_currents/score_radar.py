"""Score fixed historical fields on identical wet-mesh radar support."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from fdmr_plugins.meshjoin import plane_fit
from model import containing_weights,sample,vector_scores,interpolate_previous


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def epoch(s):
    return int(dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())


def paired(radar,series,reach,tri_override=None):
    prefix='coast' if reach=='coast' else 'full_bay'
    lon,lat=np.meshgrid(radar['lon'],radar['lat']); lon,lat=lon.ravel(),lat.ravel()
    transform,miss=plane_fit(series[prefix+'_lon'],series[prefix+'_lat'],series[prefix+'_x'],series[prefix+'_y'])
    if miss>1:
        raise ValueError('Geographic projection residual >1m')
    px,py=transform(lon,lat)
    triangles=series[prefix+'_tri'] if tri_override is None else tri_override
    found,w=containing_weights(series[prefix+'_x'],series[prefix+'_y'],triangles,px,py)
    inside=found>=0
    inds=np.flatnonzero(inside); tr=triangles[found[inside]]; w=w[inside]
    lookup={int(t):i for i,t in enumerate(radar['t'])}
    ix=np.array([i for i,t in enumerate(series['t']) if int(t) in lookup and int(t)<epoch('2026-12-05T00:00:00Z')])
    oi=np.array([lookup[int(series['t'][i])] for i in ix])
    obs=(radar['u']+1j*radar['v']).reshape(len(radar['t']),-1)[oi][:,inds]
    prior=interpolate_previous(radar['t'],(radar['u']+1j*radar['v']).reshape(len(radar['t']),-1))[oi][:,inds]
    nn_dist,nn=cKDTree(np.c_[series[prefix+'_x'],series[prefix+'_y']]).query(np.c_[px[inside],py[inside]])
    values={}; nearest={}
    wet=None
    for branch in (['raw','control','E1'] if reach=='coast' else ['raw','control']):
        base=reach+'_'+branch+'_'
        dep=series[prefix+'_depth'][None,:]+series[base+'level'][ix]
        thiswet=(dep[:,tr]>0).all(axis=-1)
        wet=thiswet if wet is None else wet&thiswet
        for op in (['surface2m','carrier','top_level'] if reach=='coast' else ['surface2m','carrier']):
            if op=='surface2m':
                vec=series[base+'u_views'][ix,0]+1j*series[base+'v_views'][ix,0]
            elif op=='top_level':
                vec=series[base+'u_top'][ix]+1j*series[base+'v_top'][ix]
            else:
                vec=series[base+'u'][ix]+1j*series[base+'v'][ix]
            key=branch+'_'+op
            values[key]=sample(vec,tr,w)
            nearest[key]=vec[:,nn]
    common=np.isfinite(obs)&wet
    for v in values.values():
        common&=np.isfinite(v)
    nearest_common=common&(nn_dist[None,:]<=2000)
    for v in nearest.values():
        nearest_common&=np.isfinite(v)
    return {'t':series['t'][ix],'lon':lon[inside],'lat':lat[inside],'radar_flat_index':inds,'observation':obs,'repeat24h':prior,'mask':common,
            'nearest_mask':nearest_common,'triangle':tr,'weight':w,'nearest_node':nn,'nearest_distance_m':nn_dist,'model_depth':sample(series[prefix+'_depth'],tr,w),
            **{'bary_'+k:v for k,v in values.items()},**{'nearest_'+k:v for k,v in nearest.items()}}, {'total_radar_cells':len(lon),'contained_cells':int(inside.sum()),'projection_max_residual_m':miss,'matched_clock_hours':len(ix)}


def panels(data,plan):
    result={}
    for operator in ['bary','nearest']:
        keys=[k for k in data if k.startswith(operator+'_') and k not in ['nearest_mask','nearest_node','nearest_distance_m']]
        base=data['mask'] if operator=='bary' else data['nearest_mask']
        for repeat in [False,True]:
            allmask=base&(np.isfinite(data['repeat24h']) if repeat else True)
            group=operator+('_repeat_common' if repeat else '')
            result[group]={}
            for block in [{'id':'all','start':plan['inputs']['start_utc'],'end':plan['inputs']['end_utc']},*plan['blocks']]:
                ts=(data['t']>=epoch(block['start']))&(data['t']<epoch(block['end']))
                result[group][block['id']]={}
                for region,(s,n,w,e) in plan['regions'].items():
                    cells=(data['lat']>=s)&(data['lat']<=n)&(data['lon']>=w)&(data['lon']<=e)
                    mask=allmask&ts[:,None]&cells[None,:]
                    hours=int(mask.any(axis=1).sum()); count=int(mask.sum())
                    row={'pairs':count,'hours':hours,'cells':int(mask.any(axis=0).sum()),'eligible_clock_hours':int(ts.sum()),'potential_contained_pairs':int(ts.sum()*cells.sum()),'gate':'pass' if hours>=24 and count>=24 else 'insufficient support','scores':{}}
                    if row['gate']=='pass':
                        obs=data['observation'][mask]
                        row['scores']={k.removeprefix(operator+'_'):vector_scores(obs,data[k][mask]) for k in keys}
                        counts=mask.sum(axis=0)
                        om=np.divide(np.where(mask,data['observation'],0).sum(axis=0),counts,out=np.zeros(len(counts),complex),where=counts>0)
                        for k in keys:
                            mm=np.divide(np.where(mask,data[k],0).sum(axis=0),counts,out=np.zeros(len(counts),complex),where=counts>0)
                            temporal=vector_scores((data['observation']-om)[mask],(data[k]-mm)[mask])
                            row['scores'][k.removeprefix(operator+'_')]['per_cell_temporal_anomaly_correlation_magnitude']=temporal['demeaned_complex_correlation_magnitude']
                            row['scores'][k.removeprefix(operator+'_')]['per_cell_temporal_anomaly_correlation_angle_degrees']=temporal['demeaned_complex_correlation_angle_degrees']
                        row['scores']['zero_current']=vector_scores(obs,np.zeros_like(obs))
                        if repeat:
                            row['scores']['observed_repeat24h']=vector_scores(obs,data['repeat24h'][mask])
                    result[group][block['id']][region]=row
    return result


def time_panels(data,plan):
    common=data['mask'].copy();common[:]=False
    contiguous=(np.diff(data['t'])[:-1]==3600)&(np.diff(data['t'])[1:]==3600)
    common[1:-1]=data['mask'][:-2]&data['mask'][1:-1]&data['mask'][2:]&contiguous[:,None]
    result={}
    for kind in ['instantaneous','hour_centered','preceding_hour']:
        d={**data,'mask':common}
        for k,v in data.items():
            if not k.startswith('bary_'):continue
            a=v.copy()
            if kind=='hour_centered':a[1:-1]=.125*v[:-2]+.75*v[1:-1]+.125*v[2:]
            if kind=='preceding_hour':a[1:-1]=.5*v[:-2]+.5*v[1:-1]
            d[k]=a
        result[kind]=panels(d,plan)['bary']
    return result


def source_overlap(coast,bay):
    if not np.array_equal(coast['t'],bay['t']):raise ValueError('Cross-source time mismatch')
    ids,ci,bi=np.intersect1d(coast['radar_flat_index'],bay['radar_flat_index'],return_indices=True)
    d={}
    for k,v in coast.items():
        if k=='t':d[k]=v
        elif k in ['triangle','weight']:d[k]=v[ci]
        elif v.ndim==2 and v.shape==coast['observation'].shape:d[k]=v[:,ci]
        else:d[k]=v[ci]
    if not np.array_equal(d['observation'],bay['observation'][:,bi],equal_nan=True):raise ValueError('Cross-source radar identity mismatch')
    d['mask']&=bay['mask'][:,bi];d['nearest_mask']&=bay['nearest_mask'][:,bi]
    for k,v in bay.items():
        if k.startswith(('bary_raw_','bary_control_','nearest_raw_','nearest_control_')):
            prefix,rest=k.split('_',1);d[prefix+'_SFBOFS_'+rest]=v[:,bi]
    d['radar_flat_index']=ids
    return d


def main():
    p=argparse.ArgumentParser();p.add_argument('--fields',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    plan=json.loads(a.plan.read_text()); series=dict(np.load(a.fields/'series.npz'))
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),'model_sha256':sha(Path(__file__).with_name('model.py')),'plan_sha256':sha(a.plan),'series_sha256':sha(a.fields/'series.npz'),'panels':{},'support':{},'scope':'Reused historical mosaics; WCOFS radar assimilation dependence; radar upper1m/time mean versus instantaneous model2m/top/carrier knots. Common layer masks, no target tuning. Raw source arrays are remapped/coarsened, not a claim of native-model point truth.'}
    held={}
    bg=json.loads((a.fields/'branches/control/geometry/bay.json').read_text())
    bay_tri=series['bay_used'][np.asarray(bg['triangles'],int)]
    for reach in ['coast','bay']:
        radar_path=a.original/'input'/reach/'hfradar_ucsdHfrW2.npz'
        data,support=paired(dict(np.load(radar_path)),series,reach,bay_tri if reach=='bay' else None)
        target=a.out/(reach+'-pairs.npz');np.savez_compressed(target,**data)
        result['support'][reach]={**support,'radar_sha256':sha(radar_path),'pairs_sha256':sha(target)}
        result['panels'][reach]=panels(data,plan)
        result.setdefault('time_operator_sensitivity',{})[reach]=time_panels(data,plan)
        held[reach]=data
    rawbay,_=paired(dict(np.load(a.original/'input/coast/hfradar_ucsdHfrW2.npz')),series,'bay')
    cross=source_overlap(held['coast'],rawbay)
    np.savez_compressed(a.out/'source-overlap-pairs.npz',**cross)
    result['panels']['source_overlap']=panels(cross,plan)
    result['metric_definitions']={'demeaned_complex_correlation':'Pooled global complex mean removed; spatial patterns can contribute. Magnitude and angle both reported.','per_cell_temporal_anomaly_correlation':'Each cell mean removed on the exact same panel mask before pooled correlation.','time_operator_sensitivity':'All three fixed interpretations share the same stricter interior-hour mask; no best lag selected.','source_overlap':'Raw/coarsened SFBOFS and remapped WCOFS on common radar points actually inside BOTH meshes; source preprocessing retained, not native-grid solver validation.'}
    # No adaptive threshold: fixed held-block engineering screen.
    gate=[]
    for block in ['B4_held','B5_held']:
        for region,row in result['panels']['coast']['bary'][block].items():
            if row['gate']!='pass':
                gate.append({'block':block,'region':region,'gate':'no support'})
                continue
            old=row['scores']['control_surface2m']['vector_rmse_mps'];new=row['scores']['E1_surface2m']['vector_rmse_mps']
            limit=0 if region=='all' else .05
            gate.append({'block':block,'region':region,'relative_rmse_change':new/old-1,'maximum_allowed_increase':limit,'gate':'pass' if new<=old*(1+limit) else 'fail'})
    result['declared_observation_gate']=gate
    (a.out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'support':result['support'],'declared_observation_gate':gate}),flush=True)


if __name__=='__main__':
    main()
