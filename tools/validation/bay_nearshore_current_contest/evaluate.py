"""Frozen control-only Bay-owned radar comparison; no acquisition or fitting."""
from __future__ import annotations
import argparse
from datetime import UTC, datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def module(path):
    spec=importlib.util.spec_from_file_location('bay_frozen_controls',path)
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def projection(lon,lat,x,y,radar_lon,radar_lat):
    """Same total-degree cubic contract as production plane_fit, with coefficients."""
    lon0,lat0=float(np.mean(lon)),float(np.mean(lat))
    powers=[(i,j) for i in range(4) for j in range(4-i)]
    def matrix(lo,la):
        a,b=np.asarray(lo,float)-lon0,np.asarray(la,float)-lat0
        return np.column_stack([a**i*b**j for i,j in powers])
    basis=matrix(lon,lat)
    cx=np.linalg.lstsq(basis,x,rcond=None)[0]
    cy=np.linalg.lstsq(basis,y,rcond=None)[0]
    miss=float(np.hypot(basis@cx-x,basis@cy-y).max())
    assert miss<=1, ('Geographic transform residual',miss)
    radar=matrix(radar_lon,radar_lat)
    return radar@cx,radar@cy,{'origin_lon_lat':[lon0,lat0],'powers':powers,'x_coefficients':cx.tolist(),'y_coefficients':cy.tolist(),'max_source_node_residual_m':miss}


def stats(mask,cells):
    return {'grid_cells':int(cells.sum()),'pairs':int(mask.sum()),'hours':int(mask.any(axis=1).sum()),'observed_cells':int(mask.any(axis=0).sum())}


def coverage(data,plan,common):
    result={}
    for block in [{'id':'all','start':plan['inputs']['start_utc'],'end':plan['inputs']['end_utc']},*plan['blocks']]:
        clock=(data['t']>=datetime.fromisoformat(block['start'].replace('Z','+00:00')).timestamp())&(data['t']<datetime.fromisoformat(block['end'].replace('Z','+00:00')).timestamp())
        result[block['id']]={}
        for name,(south,north,west,east) in plan['regions'].items():
            cells=(data['lat']>=south)&(data['lat']<=north)&(data['lon']>=west)&(data['lon']<=east)
            base=data['finite']&clock[:,None]&cells[None,:]
            row={'raw':stats(base,cells)}
            for category,owned in [('bay',data['bay']),('coast',data['coast']),('both',data['bay']&data['coast']),('neither',~data['bay']&~data['coast'])]:
                row[category]=stats(base&owned[None,:],cells&owned)
            row['bay_common']=stats(common&clock[:,None]&cells[None,:],cells&data['bay'])
            row['bay_repeat_common']=stats(common&data['repeat_finite']&clock[:,None]&cells[None,:],cells&data['bay'])
            result[block['id']][name]=row
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('methods_root',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    plan=json.loads(a.plan.read_text())
    sources={k:{**v,'actual_sha256':sha(v['path'])} for k,v in plan['inputs'].items()}
    assert all(v['sha256']==v['actual_sha256'] for v in sources.values())
    method_root=a.output/'methods'
    shutil.copytree(a.methods_root,method_root)
    methods={p.relative_to(method_root).as_posix():sha(p) for p in method_root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    controls=module(method_root/'tools/validation/coastal_current_contest/controls.py')
    model=controls.METRICS._model
    comparison_path=method_root/'tools/validation/coastal_currents/plan.json'
    comparison=json.loads(comparison_path.read_text())
    write(a.output/'preparation.json',{'started_utc':datetime.now(UTC).isoformat(),'plan_sha256':sha(a.plan),'evaluator_sha256':sha(__file__),'inputs':sources,'methods':methods})
    shutil.copyfile(a.plan,a.output/'plan.json')
    shutil.copyfile(__file__,a.output/'evaluate.py')
    series=np.load(sources['series']['path'])
    with np.load(sources['radar']['path']) as z:
        radar={k:z[k] for k in z.files}
    geo=json.loads(Path(sources['bay_geometry']['path']).read_text())
    coast=json.loads(Path(sources['coast_geometry']['path']).read_text())
    used=series['bay_used']
    assert len(used)==len(geo['x']) and len(np.unique(used))==len(used)
    assert np.issubdtype(used.dtype,np.integer) and used.min()>=0 and used.max()<len(series['full_bay_x'])
    node_miss=np.hypot(series['full_bay_x'][used]-geo['x'],series['full_bay_y'][used]-geo['y'])
    assert node_miss.max()<=1
    source_times=series['t']
    assert np.array_equal(source_times,np.arange(1795219200,1796428800+1,3600))
    times=source_times[:-1]
    lookup={float(t):i for i,t in enumerate(radar['t'])}
    assert len(lookup)==len(radar['t']) and all(float(t) in lookup for t in times)
    ti=np.array([lookup[float(t)] for t in times])
    lon,lat=np.meshgrid(radar['lon'],radar['lat'])
    lon,lat=lon.ravel(),lat.ravel()
    px,py,bay_projection=projection(series['full_bay_lon'],series['full_bay_lat'],series['full_bay_x'],series['full_bay_y'],lon,lat)
    found,weights=model.containing_weights(geo['x'],geo['y'],np.asarray(geo['triangles'],int),px,py)
    cx,cy,coast_projection=projection(series['coast_lon'],series['coast_lat'],series['coast_x'],series['coast_y'],lon,lat)
    cf,_=model.containing_weights(coast['x'],coast['y'],np.asarray(coast['triangles'],int),cx,cy)
    ids=np.flatnonzero(found>=0)
    triangles=np.asarray(geo['triangles'],int)[found[ids]]
    bary=weights[ids]
    full=radar['u'].reshape(len(radar['t']),-1)+1j*radar['v'].reshape(len(radar['t']),-1)
    repeat=model.interpolate_previous(radar['t'],full)
    obs=full[ti]
    gate=np.array([geo['mouth']['inside'][int(i)]=='1' for i in found[ids]])
    data={'t':times,'lon':lon[ids],'lat':lat[ids],'radar_flat_index':ids,'observation_xy':np.c_[px[ids],py[ids]],
          'triangle':triangles,'triangle_id':found[ids],'weight':bary,'gate_inside':gate,
          'observation':obs[:,ids],'repeat24h':repeat[ti][:,ids],'mask':np.isfinite(obs[:,ids])}
    wet=np.ones(data['mask'].shape,bool)
    field_finite=np.ones(data['mask'].shape,bool)
    for branch in ['raw','control']:
        prefix='bay_'+branch+'_'
        level=np.asarray(series[prefix+'level'],float)[:,used]
        depth=np.asarray(geo['depth_m'],float)[None,:]+level[:-1]
        wet &= (depth[:,triangles]>=.1).all(axis=-1)
        for operator in ['surface2m','carrier']:
            suffix='_views' if operator=='surface2m' else ''
            u,v=series[prefix+'u'+suffix],series[prefix+'v'+suffix]
            if suffix: u,v=u[:,0],v[:,0]
            vector=(np.asarray(u,float)+1j*np.asarray(v,float))[:,used]
            if not np.isfinite(vector).all():
                raise ValueError('Frozen Bay source has nonfinite velocity; do not censor silently')
            values=np.sum(vector[:-1,triangles]*bary,axis=-1)
            data['model_'+branch+'_'+operator]=values
            field_finite &= np.isfinite(values)
    data['mask'] &= wet & field_finite
    full_common=np.zeros(obs.shape,bool)
    full_common[:,ids]=data['mask']
    raw_coverage={'t':times,'lon':lon,'lat':lat,'finite':np.isfinite(obs),'repeat_finite':np.isfinite(repeat[ti]),'bay':found>=0,'coast':cf>=0}
    coverage_result=coverage(raw_coverage,comparison,full_common)
    geometry={'bay_projection':bay_projection,'coast_projection':coast_projection,
              'bay_used_count':len(used),'bay_used_unique':len(np.unique(used)),
              'max_source_to_serialized_node_distance_m':float(node_miss.max()),
              'max_source_to_serialized_bed_difference_m':float(np.max(abs(series['full_bay_depth'][used]-np.asarray(geo['depth_m'])))),
              'bay_source_keys':sorted(k for k in series.files if k.startswith('bay_')),
              'top_level_available':False,'radar_grid_cells':len(lon),'bay_contained_cells':len(ids),
              'inside_gate_cells':int(gate.sum()),'outside_gate_cells':int((~gate).sum()),
              'bay_contained_finite_pairs_before_wet':int(np.isfinite(data['observation']).sum()),
              'common_pairs':int(data['mask'].sum()),'pairs_removed_by_wet':int((np.isfinite(data['observation'])&~wet).sum()),
              'pairs_removed_by_field_nonfinite':int((np.isfinite(data['observation'])&~field_finite).sum())}
    # Geometry and support are retained before calculating any score.
    write(a.output/'coverage.json',{'geometry':geometry,'stages':coverage_result})
    np.savez_compressed(a.output/'ownership.npz',lon=lon,lat=lat,t=times,radar_finite=np.isfinite(obs),bay_triangle=found,coast_triangle=cf,bay_xy=np.c_[px,py],bay_weight=weights)
    pairs=controls.save_pairs(a.output/'pairs',data)
    result={'scope':plan['scope'],'plan_sha256':sha(a.plan),'coverage_sha256':sha(a.output/'coverage.json'),
            'geometry':geometry,'coverage':coverage_result,'pair_files':pairs,'panels':{},
            'top_level':'Unavailable in frozen Bay arrays; no fabricated top-level view.',
            'quality_summary':{k:{'finite':int(np.isfinite(v).sum()),'shape':list(v.shape)} for k,v in radar.items() if k.startswith('qc_')},
            'prediction':'Retrospective exposed controls; no new carrier or forecast improvement claim.'}
    for name,chosen in [('bay_owned_all',np.ones(len(ids),bool)),('bay_inside_Gate',gate),('bay_outside_Gate',~gate)]:
        subset={**data,'mask':data['mask']&chosen[None,:]}
        result['panels'][name]=controls.panels(subset,comparison)
    write(a.output/'results.json',result)
    assert all(sha(v['path'])==v['sha256'] for v in plan['inputs'].values())
    write(a.output/'completion.json',{'success':True,'results_sha256':sha(a.output/'results.json'),'coverage_sha256':sha(a.output/'coverage.json'),'finished_utc':datetime.now(UTC).isoformat(),'forcing_hashes_rechecked':True})
    print(json.dumps({'near_Gate_coverage':coverage_result['all']['near_Gate'],'near_Gate_primary':result['panels']['bay_owned_all']['instantaneous']['all_models']['all']['near_Gate']}))


if __name__=='__main__':
    main()
