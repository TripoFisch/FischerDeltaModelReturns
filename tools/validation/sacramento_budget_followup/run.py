"""Evaluate frozen temporal representations and gate support without closure tuning."""
from bisect import bisect_left, bisect_right
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import resource
import sys
import time
import model

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')

def cdec_rows(rows,station,sensor,unit):
    values={};conflicts=set();invalid=0
    for r in rows:
        if (r['stationId'],r['SENSOR_NUM'],r['durCode'],r['units'])!=(station,sensor,'E',unit):
            raise ValueError('Unexpected native channel identity/units')
        t=int(datetime.strptime(r['date'].strip(),'%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp())+28800
        try:v=float(r['value'])
        except (TypeError,ValueError):v=None
        if (v is None or not math.isfinite(v) or v in (-9999,-9998,-9997) or str(r.get('dataFlag') or '').strip()
                or unit=='%' and not 0<=v<=100):v=None;invalid+=1
        if t in values and values[t]!=v:conflicts.add(t)
        values[t]=v
    for t in conflicts:values[t]=None
    ts=sorted(values);vs=[values[t] for t in ts];good=[v for v in vs if v is not None]
    return {'times':ts,'values':vs,'max_gap_s':1350}, {'rows':len(rows),'finite':len(good),'invalid':invalid,
        'conflicting_times':len(conflicts),'minimum':min(good) if good else None,'maximum':max(good) if good else None,
        'changes_between_adjacent_valid_rows':sum(a is not None and b is not None and a!=b for a,b in zip(vs,vs[1:]))}

def at(s,t):
    ts=s['times'];q=s['values'];j=bisect_left(ts,t)
    if j<len(ts) and ts[j]==t:return q[j]
    if j==0 or j==len(ts) or ts[j]-ts[j-1]>s['max_gap_s'] or q[j] is None or q[j-1] is None:return None
    return q[j-1]+(q[j]-q[j-1])*(t-ts[j-1])/(ts[j]-ts[j-1])

def gate_report(sensors,intervals):
    hours={k:0. for k in ('all_ten_zero','at_least_one_positive','unknown','transition')}
    for a,b in intervals:
        knots=sorted({a,b,*[t for s in sensors.values() for t in s['times'][bisect_right(s['times'],a):bisect_left(s['times'],b)]]})
        for lo,hi in zip(knots,knots[1:]):
            supported=all(model.total(model.integrate(s,[[lo,hi]])) is not None for s in sensors.values())
            first=model.gate_state([at(s,lo) for s in sensors.values()]);last=model.gate_state([at(s,hi) for s in sensors.values()])
            state='unknown' if not supported or 'unknown' in (first,last) else first if first==last else 'transition'
            hours[state]+=(hi-lo)/3600
    return {'hours':hours,'original_hours':sum(b-a for a,b in intervals)/3600,
            'meaning':'Telemetry states only. No asserted flap position, head, watertight zero or discharge; no subset residual scored.'}

def main(root):
    root=Path(root);out=root/'run1'
    if out.exists():raise FileExistsError('Preserve previous run')
    freeze=json.loads((HERE/'freeze.json').read_text());plan=json.loads((HERE/'plan.json').read_text())
    if sha(HERE/'plan.json')!=freeze['plan_sha256']:raise ValueError('Plan changed')
    old=json.loads((root/'prior/measurement.json').read_text())['results']
    storage=json.loads(gzip.decompress((root/'prior/storage.json.gz').read_bytes()))
    if sha(root/'prior/measurement.json')!=freeze['prior_files']['tools/validation/river_measurement_audit/results_summary.json']:raise ValueError('Prior audit changed')
    if sha(root/'prior/storage.json.gz')!=freeze['prior_files']['tools/validation/sacramento_storage_operations/results/20261204-full-results.json.gz']:raise ValueError('Prior storage changed')
    prepared=json.loads(gzip.decompress((root/'prepared.json.gz').read_bytes()))
    raw={}
    for entry in json.loads((root/'raw-extra/manifest.json').read_text()):
        if 'error' not in entry and entry['path'].endswith('.json'):
            p=root/'raw-extra'/entry['path']
            if sha(p)!=entry['sha256']:raise ValueError('Raw channel reply changed')
            raw[entry['name']]=json.loads(p.read_text())
    out.mkdir();cpu=time.process_time();started=time.time()
    source_paths=[HERE/n for n in ('run.py','model.py','prepare.py','plan.json','freeze.json','gate-protocol.json')]
    declaration={'started_utc':datetime.now(timezone.utc).isoformat(),'freeze':freeze,'prepared_sha256':sha(root/'prepared.json.gz'),
                 'gate_source_freeze_sha256':sha(root/'gate-source-freeze.json'),'source_sha256':{p.name:sha(p) for p in source_paths}}
    dump(out/'declaration.json',declaration)
    gates={};gqa={};stages={}
    for period in ('april','november'):
        gates[period]={};gqa[period]={};rs=raw[period+'_gates']
        for sn in range(211,221):
            gates[period][str(sn)],gqa[period][str(sn)]=cdec_rows([r for r in rs if r['SENSOR_NUM']==sn],'KLG',sn,'%')
        stages[period]={}
        for station in ('KLG','KNL'):
            _,stages[period][station]=cdec_rows(raw[period+'_'+station+'_stage'],station,1,'FEET')
    reports={};parity=[];harms=[]
    for name in plan['windows']:
        period='november' if name.startswith('november') else 'april';series=prepared['periods'][period]
        w=old['windows'][name];intervals=w['covered_intervals_utc_seconds'];seconds=sum(b-a for a,b in intervals)
        if digest(intervals)!=w['mask_sha256']:raise ValueError('Prior mask changed')
        linear={k:model.total(model.integrate(s,intervals)) for k,s in series.items()}
        if any(v is None for v in linear.values()):raise ValueError('Original source support lost')
        for k,v in w['signed_boundary_volume_m3'].items():
            error=abs(linear[k]-v);parity.append(error)
            if error>1e-5:raise ValueError('Prior source volume mismatch')
        before=model.residuals(linear);old_s=storage['windows'][name]['storage']['cases']
        if intervals!=storage['windows'][name]['storage']['covered_intervals_utc_seconds']:raise ValueError('Storage mask differs')
        for reach,v in before.items():
            if abs(v-old_s['zero_storage']['unresolved_residual_m3'][reach])>1e-5:raise ValueError('Exterior parity mismatch')
        cases={}
        for op in ('linear','left','right'):
            volumes={k:model.total(model.integrate(s,intervals,op)) for k,s in series.items()};base=model.residuals(volumes)
            cases[op]={'boundary_volumes_m3':volumes,'storage_cases':{}}
            for sc,sv in old_s.items():
                adjusted={r:v-sv['storage_change_m3'][r] for r,v in base.items()}
                gain={r:(abs(sv['unresolved_residual_m3'][r])-abs(v))/seconds for r,v in adjusted.items()}
                cases[op]['storage_cases'][sc]={'residual_m3':adjusted,'residual_m3s':{r:v/seconds for r,v in adjusted.items()},
                                               'absolute_mean_reduction_from_old_m3s':gain}
                for reach,g in gain.items():
                    if g < -1e-9:harms.append({'window':name,'operator':op,'storage':sc,'reach':reach,'worsening_m3s':-g})
                if abs(adjusted['wilkins_verona']+adjusted['verona_freeport']-adjusted['wilkins_freeport'])>1e-5:raise ValueError('Internal cancellation failed')
        single={k:{op:(model.total(model.integrate(series[k],intervals,op))-linear[k])*coef/seconds for op in ('left','right')}
                for k,coef in model.COEFFICIENTS.items()}
        clocks={}
        for k in ('feather_below_yuba','CDR','RCS','FWB','BSL'):
            clocks[k]={}
            for shift in (-3600,-900,0,900,3600):
                rows=model.integrate(series[k],intervals,shift=shift);v=model.total(rows)
                clocks[k][str(shift)]={'full_original_mask_supported':v is not None,'unsupported_intervals':sum(x is None for x in rows),
                    'source_volume_m3':v,'upper_change_m3s':(v-linear[k])*model.COEFFICIENTS[k]/seconds if v is not None else None}
        reports[name]={'mask_sha256':w['mask_sha256'],'covered_intervals_utc_seconds':intervals,'hours':seconds/3600,'aggregation_cases':cases,
                       'single_source_upper_representation_change_m3s':single,'clocks':clocks,'gate_telemetry':gate_report(gates[period],intervals)}
    result={'classification':plan['classification'],'windows':reports,'all_harms':harms,'prior_signed_volume_parity_max_m3':max(parity),
            'gate_quality':gqa,'stage_quality':stages,'direct_boundary_alternatives':'Ineligible: current public direct-flow coverage absent; historical KLG flow is gate/head calculation, not independent discharge.',
            'independent_event':'Unavailable; original events already exposed and no qualified new direct flux/storage package.',
            'production_changed':False,'resources':{'cpu_s':time.process_time()-cpu,'wall_s':time.time()-started,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}}
    dump(out/'results.json',result)
    print(json.dumps({'windows':{k:{'hours':v['hours'],'upper_median':{op:r['storage_cases']['width_median']['residual_m3s']['wilkins_verona'] for op,r in v['aggregation_cases'].items()},'gate_hours':v['gate_telemetry']['hours']} for k,v in reports.items()},'max_parity_m3':max(parity),'resources':result['resources']}),flush=True)

if __name__=='__main__':main(sys.argv[1])
