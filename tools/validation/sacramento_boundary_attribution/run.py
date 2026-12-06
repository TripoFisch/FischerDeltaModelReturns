"""Read immutable controls and publish every structural attribution case once."""
from datetime import datetime,timezone
import hashlib,json,math,resource,sys,time
from pathlib import Path
import model

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def main(root):
    root=Path(root);out=root/'run1'
    if out.exists():raise FileExistsError('Retain previous experiment')
    plan=json.loads((HERE/'plan.json').read_text());freeze=json.loads((HERE/'freeze.json').read_text())
    if sha(HERE/'plan.json')!=freeze['plan_sha256']:raise ValueError('Plan changed')
    mapping={'followup.json':'tools/validation/sacramento_budget_followup/evidence/run1/results.json',
             'measurement.json':'tools/validation/river_measurement_audit/results_summary.json'}
    for n,p in mapping.items():
        if sha(root/'prior'/n)!=freeze['prior_files'][p]:raise ValueError('Prior changed')
    old=json.loads((root/'prior/followup.json').read_text());measurement=json.loads((root/'prior/measurement.json').read_text())['results']
    out.mkdir();start=time.process_time();wall=time.time()
    dump(out/'declaration.json',{'started_utc':datetime.now(timezone.utc).isoformat(),'freeze':freeze,
        'source_hashes':{n:sha(HERE/n) for n in ('plan.json','freeze.json','model.py','run.py')},
        'prior_hashes':{n:sha(root/'prior'/n) for n in mapping}})
    reports={};harms=[];checks=0
    for name in plan['windows']:
        w=old['windows'][name];m=measurement['windows'][name];iv=w['covered_intervals_utc_seconds']
        if iv!=m['covered_intervals_utc_seconds']:raise ValueError('Exact masks differ')
        digest=hashlib.sha256(json.dumps(iv,separators=(',',':')).encode()).hexdigest()
        if digest!=w['mask_sha256'] or digest!=m['mask_sha256']:raise ValueError('Mask hash differs')
        sec=math.fsum(b-a for a,b in iv)
        if abs(sec-w['hours']*3600)>1e-7:raise ValueError('Support differs')
        volumes=w['aggregation_cases']['linear']['boundary_volumes_m3']
        absolute=m['absolute_boundary_volume_m3']
        for key,v in m['signed_boundary_volume_m3'].items():
            if abs(v-volumes[key])>1e-5:raise ValueError('Old source volume changed')
            checks+=1
        model.verify_observation_cut(list(m['signed_boundary_volume_m3']),model.UPPER)
        baseline={r:model.measured_residual(volumes,nodes) for r,nodes in model.CUTS.items()}
        zero=w['aggregation_cases']['linear']['storage_cases']['zero_storage']['residual_m3']
        if any(abs(baseline[r]-zero[r])>1e-5 for r in baseline):raise ValueError('Graph cut differs from old ledger')
        cases={}
        for sc,old_case in w['aggregation_cases']['linear']['storage_cases'].items():
            res=old_case['residual_m3'];cases[sc]={'original_residual_m3s':old_case['residual_m3s'],
                'storage_change_m3':{r:baseline[r]-res[r] for r in baseline},
                'shared_internal_gauge':model.shared_internal_test(res['wilkins_verona'],res['verona_freeport'],sec),
                'single_source':{k:model.required_change(res,k,volumes[k],absolute[k],sec) for k in absolute},
                'missing_terms':{'external_inflow_needed_m3':-res['wilkins_verona'],
                    'additional_storage_change_needed_m3':res['wilkins_verona'],
                    'withdrawal_only_can_remove_negative_deficit':res['wilkins_verona']>=0,
                    'internal_transfer_net_effect_m3':0.0}}
            for k,c in cases[sc]['single_source'].items():
                if c['lower_absolute_harm_m3s']>1e-9:harms.append({'window':name,'storage':sc,'source':k,'lower_absolute_harm_m3s':c['lower_absolute_harm_m3s']})
        reports[name]={'mask_sha256':digest,'covered_intervals_utc_seconds':iv,'hours':sec/3600,
            'observed_volume_m3':volumes,'absolute_volume_m3':absolute,'cases':cases}
    result={'classification':plan['classification'],'graph':{'edges':model.EDGES,'cuts':{r:model.cut(n) for r,n in model.CUTS.items()},
        'note':'Unknown edges remain unknown. Cut topology does not assert instantaneous transit or known lateral storage.'},
        'windows':reports,'diagnostic_harms':harms,'original_source_volume_checks':checks,'production_changed':False,
        'independent_event':'Not eligible or attempted; exposed controls only.',
        'resources':{'cpu_s':time.process_time()-start,'wall_s':time.time()-wall,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}}
    dump(out/'results.json',result)
    print(json.dumps({'windows':len(reports),'original_source_volume_checks':checks,'diagnostic_harms':len(harms),'resources':result['resources']}))

if __name__=='__main__':main(sys.argv[1])
