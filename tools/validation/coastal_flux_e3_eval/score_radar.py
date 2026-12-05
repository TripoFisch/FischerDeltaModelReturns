"""Same radar coordinates, common actual-mesh operator, rational E3 carrier."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import numpy as np


def local_module(name):
    spec=importlib.util.spec_from_file_location('coastal_e3_'+name,Path(__file__).with_name(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


load=local_module('probe_native').load
SERIES_SHA=local_module('write_candidate').SERIES_SHA

# Load only primary metric/geometric helpers by an unambiguous module name.
MODEL_PATH=Path(__file__).resolve().parents[1]/'coastal_currents/model.py'
_spec=importlib.util.spec_from_file_location('e3_fixed_current_metrics',MODEL_PATH)
_model=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_model)


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def epoch(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()


def sample(values,nodes,weights):return np.sum(np.asarray(values)[...,nodes]*weights,axis=-1)


def panel(data,plan):
    result={};keys=[k for k in data if k.startswith('model_')]
    for repeat in [False,True]:
        group='repeat_common' if repeat else 'all_models';result[group]={}
        common=data['mask']&(np.isfinite(data['repeat24h']) if repeat else True)
        for block in [{'id':'all','start':plan['inputs']['start_utc'],'end':plan['inputs']['end_utc']},*plan['blocks']]:
            clock=(data['t']>=epoch(block['start']))&(data['t']<epoch(block['end']))
            result[group][block['id']]={}
            for name,(s,n,w,e) in plan['regions'].items():
                cells=(data['lat']>=s)&(data['lat']<=n)&(data['lon']>=w)&(data['lon']<=e)
                mask=common&clock[:,None]&cells[None,:];count=int(mask.sum());hours=int(mask.any(axis=1).sum())
                row={'pairs':count,'hours':hours,'cells':int(mask.any(axis=0).sum()),'gate':'pass' if count>=24 and hours>=24 else 'insufficient support','scores':{}}
                if row['gate']=='pass':
                    obs=data['observation'][mask];counts=mask.sum(axis=0)
                    om=np.divide(np.where(mask,data['observation'],0).sum(axis=0),counts,out=np.zeros(len(counts),complex),where=counts>0)
                    for key in keys:
                        predicted=data[key]
                        if not np.isfinite(predicted[mask]).all():raise ValueError('Candidate cannot censor valid observations')
                        scores=_model.vector_scores(obs,predicted[mask])
                        mm=np.divide(np.where(mask,predicted,0).sum(axis=0),counts,out=np.zeros(len(counts),complex),where=counts>0)
                        temporal=_model.vector_scores((data['observation']-om)[mask],(predicted-mm)[mask])
                        scores['per_cell_temporal_anomaly_correlation_magnitude']=temporal['demeaned_complex_correlation_magnitude']
                        scores['per_cell_temporal_anomaly_correlation_angle_degrees']=temporal['demeaned_complex_correlation_angle_degrees']
                        row['scores'][key.removeprefix('model_')]=scores
                    row['scores']['zero_current']=_model.vector_scores(obs,np.zeros_like(obs))
                    if repeat:row['scores']['observed_repeat24h']=_model.vector_scores(obs,data['repeat24h'][mask])
                result[group][block['id']][name]=row
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--fields',type=Path,required=True);p.add_argument('--series',type=Path,required=True)
    p.add_argument('--prior-pairs',type=Path,required=True);p.add_argument('--comparison-plan',type=Path,required=True)
    p.add_argument('--native-receipt',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if sha(a.series)!=SERIES_SHA:raise ValueError('Frozen source series changed')
    native=json.loads(a.native_receipt.read_text())
    if native.get('pass') is not True or native['field_receipt_sha256']!=sha(a.fields/'receipt.json'):raise ValueError('Actual native carrier proof required')
    series=dict(np.load(a.series));prior=dict(np.load(a.prior_pairs));plan=json.loads(a.comparison_plan.read_text())
    sampler,geo,_=load(a.fields/'branches/E3');a.out.mkdir(parents=True,exist_ok=False)
    xy=np.c_[series['coast_x'],series['coast_y']]
    # Retain the exact original physical observation locations, not old weights
    # moved onto rounded native geometry. This correction was fixed pre-score.
    observation_xy=np.sum(xy[prior['triangle']]*prior['weight'][...,None],axis=1)
    found,weight=_model.containing_weights(geo['x'],geo['y'],np.asarray(geo['triangles']),observation_xy[:,0],observation_xy[:,1])
    contained=found>=0;kept=np.flatnonzero(contained);ids=found[kept];weight=weight[kept];nodes=sampler.tri[ids]
    times=prior['t'];ix=np.searchsorted(series['t'],times)
    if not np.array_equal(series['t'][ix],times):raise ValueError('Radar/source clock changed')
    data={k:prior[k][:,kept] for k in ['observation','repeat24h','mask']}
    data.update(t=times,lat=prior['lat'][kept],lon=prior['lon'][kept],radar_flat_index=prior['radar_flat_index'][kept],
                observation_xy=observation_xy[kept],triangle=nodes,weight=weight,triangle_id=ids)
    vectors={}
    parity={}
    for branch in ['raw','control']:
        h=np.asarray(geo['depth_m'])[None,:]+series['coast_'+branch+'_level'][ix]
        data['mask']&=(h[:,nodes]>=.1).all(axis=-1)
        for operator in ['surface2m','carrier','top_level']:
            suffix='_views' if operator=='surface2m' else '_top' if operator=='top_level' else ''
            u=series['coast_'+branch+'_u'+suffix];v=series['coast_'+branch+'_v'+suffix]
            if operator=='surface2m':u=u[:,0];v=v[:,0]
            vector=np.asarray(u,float)+1j*np.asarray(v,float)
            if not np.isfinite(vector).all():raise ValueError('Frozen source invalid; do not change support silently')
            key=branch+'_'+operator;vectors[key]=vector
            data['model_'+key]=sample(vector[ix],nodes,weight)
            old=_model.sample(vector[ix],prior['triangle'],prior['weight'])
            saved=prior['bary_'+key]
            if not np.allclose(old,saved,rtol=0,atol=1e-12,equal_nan=True):raise ValueError('Prior observation-operator reconstruction failed')
            difference=data['model_'+key]-saved[:,kept]
            parity[key]={'old_operator_max_absolute_difference':float(np.nanmax(abs(old-saved))),
                         'actual_geometry_vs_old_max_velocity_change_mps':float(np.nanmax(abs(difference)))}
    for operator in ['surface2m','carrier','top_level']:
        values=np.array([sampler.at(t,ids,weight,view=vectors['control_'+operator])[0] for t in times])
        data['model_E3_'+operator]=values
    # Prior common support is frozen; roundoff-scale geometry changes can only
    # remove truly unsupported points, disclosed in the coverage receipt.
    coverage={'prior_cells':len(contained),'actual_contained_cells':int(contained.sum()),
              'lost_prior_cell_flat_indices':prior['radar_flat_index'][~contained].tolist(),
              'prior_mask_pairs':int(prior['mask'].sum()),'actual_common_pairs':int(data['mask'].sum()),
              'pairs_lost_from_actual_containment':int(prior['mask'][:,~contained].sum()),
              'original_physical_xy_preserved':True,'control_operator_changes':parity}
    np.savez_compressed(a.out/'instantaneous-pairs.npz',**data)
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'coverage':coverage,
            'evaluation_mode':native['evaluation_mode'],'promotion_forbidden':native['promotion_forbidden'],'native_candidate_eligible':native['native_candidate_eligible'],
            'instantaneous':panel(data,plan),'time_operator_sensitivity':{},
            'sources':{str(p):sha(p) for p in [a.series,a.prior_pairs,a.comparison_plan,a.native_receipt,Path(__file__),MODEL_PATH,Path(__file__).with_name('sampler.py')]},
            'scope':'All dates previously exposed; identical observed physical locations. Actual serialized-mesh barycentric weights replace old unrounded geometry for ALL branches. Raw remapped WCOFS/control/zero/exact prior24h share support. Radar upper1m versus2m/top/carrier mismatch and source radar-assimilation dependence remain. No as-issued forecast or independent-model superiority claim.'}
    interior=np.zeros_like(data['mask']);contiguous=(np.diff(times)[:-1]==3600)&(np.diff(times)[1:]==3600)
    interior[1:-1]=data['mask'][:-2]&data['mask'][1:-1]&data['mask'][2:]&contiguous[:,None]
    for kind in ['instantaneous','hour_centered','preceding_hour']:
        d={**data,'mask':interior}
        if kind!='instantaneous':
            for key,vector in vectors.items():
                value=np.full(data['observation'].shape,np.nan,complex)
                for j,t in enumerate(times[1:-1],1):
                    start,end=(t-1800,t+1800) if kind=='hour_centered' else (t-3600,t)
                    value[j]=sampler.mean(start,end,ids,weight,view=vector,corrected=False)
                d['model_'+key]=value
            for operator in ['surface2m','carrier','top_level']:
                value=np.full(data['observation'].shape,np.nan,complex)
                for j,t in enumerate(times[1:-1],1):
                    start,end=(t-1800,t+1800) if kind=='hour_centered' else (t-3600,t)
                    value[j]=sampler.mean(start,end,ids,weight,view=vectors['control_'+operator])
                d['model_E3_'+operator]=value
        np.savez_compressed(a.out/(kind+'-common-time-pairs.npz'),**d)
        result['time_operator_sensitivity'][kind]=panel(d,plan)
    result['paired_outputs']=[{'file':p.name,'sha256':sha(p)} for p in sorted(a.out.glob('*.npz'))]
    gates=[]
    for block in ['B4_held','B5_held']:
        for region,row in result['instantaneous']['all_models'][block].items():
            if row['gate']!='pass':gates.append({'block':block,'region':region,'gate':'insufficient support'});continue
            old=row['scores']['control_surface2m']['vector_rmse_mps'];new=row['scores']['E3_surface2m']['vector_rmse_mps']
            limit=0 if region=='all' else .05
            gates.append({'block':block,'region':region,'control_rmse':old,'E3_rmse':new,'relative_change':new/old-1,
                          'maximum_allowed_increase':limit,'gate':'pass' if new<=old*(1+limit) else 'fail'})
    result['declared_observation_screen']=gates
    (a.out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'coverage':coverage,'all_primary':result['instantaneous']['all_models']['all']['all']}),flush=True)


if __name__=='__main__':main()
