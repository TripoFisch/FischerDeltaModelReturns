"""Offline arithmetic reproduction from retained point vectors; Python + NumPy."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path);args=parser.parse_args();root=args.directory
    def read(name):return json.loads((root/name).read_text(encoding='utf-8-sig'))
    plan=read('one-hour-remap-plan.json'); request=read('one-hour-remap-request.json');result=read('one-hour-remap-results.json')
    assert hashlib.sha256((root/'one-hour-remap-request.json').read_bytes()).hexdigest()==plan['request_sha256']
    assert result['plan']==plan and result['source_unix']==request['time']
    assert len(request['points'])==len(result['points'])==plan['request_points']==420
    for before,after in zip(request['points'],result['points']):
        assert all(after[key]==value for key,value in before.items())
        assert after['common']==(after['fine_face']>=0 and after['fine_depth_m']>=.1 and min(after['coarse_node_depth_m'])>=.1)
        if after['fine_face']>=0:
            assert min(after['fine_weight'])>=-1e-10 and abs(sum(after['fine_weight'])-1)<1e-10
    checks=0;max_error=0.0
    for panel,supports in result['panels'].items():
        selected=[]
        for row in result['points']:
            near=37.72<=row['lat']<=37.9 and -122.65<=row['lon']<=-122.4
            if panel=='all_Bay' or near and (panel=='near_Gate' or panel=='near_Gate_inside' and row['inside_gate'] or panel=='near_Gate_outside' and not row['inside_gate']):selected.append(row)
        for support,saved in supports.items():
            points=[r for r in selected if support=='all_fixed_grid_points' or r['radar_finite_at_hour']]
            common=[r for r in points if r['common']]
            assert saved['original_points']==len(points) and saved['common_points']==len(common)
            assert saved['native_missing_ids']==[r['radar_flat_id'] for r in points if r['fine_face']<0]
            assert saved['native_dry_ids']==[r['radar_flat_id'] for r in points if r['fine_face']>=0 and not r['fine_wet']]
            assert saved['coarse_dry_ids']==[r['radar_flat_id'] for r in points if not r['coarse_wet']]
            for key,a,b in [('remapping','coarse2m','fine2m'),('vertical_operator','fine2m','fineTop'),('combined','coarse2m','fineTop')]:
                ds=np.array([[r[a][j]-r[b][j] for j in range(2)] for r in common])
                magnitude=np.sqrt(np.sum(ds*ds,axis=1))
                actual=np.r_[np.sqrt(np.sum(ds*ds)/len(ds)),ds.sum(axis=0)/len(ds),np.quantile(magnitude,[.5,.95,1])]
                old=saved[key];expected=np.r_[old['vector_rms_mps'],old['mean_east_north_difference_mps'],old['vector_difference_mps_percentile_50_95_100']]
                error=float(np.max(abs(actual-expected)));assert error<1e-14
                checks+=len(actual);max_error=max(max_error,error)
    print(json.dumps({'success':True,'scope':'Offline support and arithmetic reproduction, not a second original-NetCDF decode or independent reviewer.','points':420,'scalar_checks':checks,'max_absolute_difference':max_error,'plan_sha256':hashlib.sha256((root/'one-hour-remap-plan.json').read_bytes()).hexdigest(),'results_sha256':hashlib.sha256((root/'one-hour-remap-results.json').read_bytes()).hexdigest()},indent=2))

if __name__=='__main__':main()
