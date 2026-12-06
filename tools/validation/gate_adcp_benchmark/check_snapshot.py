"""Independent scalar source-support/operator/score checks on public pairs."""
import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from itertools import pairwise
from pathlib import Path


def run(evidence):
    with gzip.open(evidence/'snapshot-profiles.json.gz','rt') as f:profiles=json.load(f)
    with (evidence/'snapshot-pairs.csv').open() as f:
        rows=[{k:(v if k in ('clock_utc','depth_group') else float(v)) for k,v in r.items()} for r in csv.DictReader(f)]
    expected=json.loads((evidence/'snapshot-results.json').read_text())
    checks=0;largest=0.
    def close(a,b,tol=1e-9):
        nonlocal checks,largest
        err=abs(a-b);largest=max(largest,err);checks+=1
        if err>tol:raise AssertionError((a,b,err))
    for p in profiles:
        assert all(math.isfinite(x) for x in p['depth_interfaces_m'])
        w=p['barycentric'];tri=p['triangle_lon_lat'];point=p['point_lon_lat']
        close(sum(w),1.)
        assert all(-1e-10<=x<=1+1e-10 for x in w)
        for j in (0,1):close(math.fsum(w[i]*tri[i][j] for i in range(3)),point[j])
        for layer,edge in enumerate(p['depth_interfaces_m']):
            direct=math.fsum(-w[i]*(p['h_nodes_m'][i]+p['zeta_nodes_m'][i])*p['siglev_nodes'][layer][i] for i in range(3))
            close(direct,edge)
    for r in rows:
        p=profiles[int(r['profile'])];edges=p['depth_interfaces_m'];lo=r['cell_low_m'];hi=r['cell_high_m'];weights=[]
        assert math.isfinite(lo) and math.isfinite(hi)
        for a,b in pairwise(edges):weights.append(max(0,min(hi,b)-max(lo,a)))
        close(math.fsum(weights),hi-lo)
        for component in ('u','v'):
            direct=math.fsum(w*vel for w,vel in zip(weights,p['native_layer_'+component]))/(hi-lo)
            close(direct,r['model_'+component])
    def metrics(group,zero):
        if not group:return {'pairs':0,'ensembles':0}
        errors=[];du=[];dv=[];ds=[];by=defaultdict(list)
        for row in group:
            u=0 if zero else row['model_u'];v=0 if zero else row['model_v']
            eu=u-row['obs_u'];ev=v-row['obs_v'];err=eu*eu+ev*ev
            errors.append(err);du.append(eu);dv.append(ev);ds.append(math.hypot(u,v)-math.hypot(row['obs_u'],row['obs_v']))
            by[row['ensemble']].append(err)
        n=len(group)
        return {'vector_rmse_m_s':math.sqrt(math.fsum(errors)/n),'east_bias_m_s':math.fsum(du)/n,'north_bias_m_s':math.fsum(dv)/n,
                'speed_bias_m_s':math.fsum(ds)/n,'ensemble_balanced_vector_rmse_m_s':math.sqrt(math.fsum(math.fsum(vals)/len(vals) for vals in by.values())/len(by))}
    for panel,accepted in [('all_finite_measured',rows),('percent_good_100',[r for r in rows if r['percent_good']==100])]:
        for name,group in [('all_depths',accepted)]+[(g,[r for r in accepted if r['depth_group']==g]) for g in ['0-2m','2-10m','10-30m','30-60m','60m+']]:
            target=expected['panels'][panel]['all_depths'] if name=='all_depths' else expected['panels'][panel]['depths'][name]
            assert len(group)==target['pairs'];assert len({r['ensemble'] for r in group})==target['ensembles']
            if not group:continue
            for branch,zero in [('raw_native_sfbofs',False),('zero',True)]:
                for key,value in metrics(group,zero).items():close(value,target[branch][key])
    result={'passed':True,'scalar_checks':checks,'maximum_absolute_difference':largest,'pairs':len(rows),'profiles':len(profiles),
            'scope':'No producer imports: scalar barycentric reconstruction, node-dependent depth interfaces, layer overlap and all panels/score branches. Full native source-file extraction is not reimplemented by this public check.'}
    return result


if __name__=='__main__':
    path=Path(sys.argv[1]);result=run(path)
    (path/'snapshot-independent-check.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
