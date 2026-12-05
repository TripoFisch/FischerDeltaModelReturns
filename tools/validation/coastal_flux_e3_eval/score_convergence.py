"""Fixed native temporal-resolution screen; full curves and harms retained."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import numpy as np

_spec=importlib.util.spec_from_file_location('coastal_e3_replay_accounting',Path(__file__).with_name('score_replays.py'))
_replay=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_replay)
FRACTIONS=('current_outside_gate','coast_current','delta_current','san_pablo_current','san_pablo_ever',
           'suisun_carquinez_current','suisun_carquinez_ever','ever_exited','ever_returned')


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def difference(coarse,fine):
    d=np.asarray(coarse)-np.asarray(fine)
    return {'time_mean_absolute':float(np.mean(abs(d))),'maximum_absolute':float(np.max(abs(d))),
            'mean_signed':float(np.mean(d)),'panels_signed':{str(h):float(d[h-1]) for h in [72,168,len(d)]}}


def passes(coarse_difference,fine_difference):
    return bool(fine_difference<=.005 and fine_difference<=coarse_difference+1/4096)


def main():
    p=argparse.ArgumentParser();p.add_argument('--specs',type=Path,required=True);p.add_argument('--runs',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    receipt=json.loads((a.specs/'receipt.json').read_text());execution=json.loads((a.runs/'execution.json').read_text())
    if (len(receipt['cases'])!=24 or execution.get('success') is not True
            or execution['spec_receipt_sha256']!=sha(a.specs/'receipt.json')
            or execution['binary_sha256']!=receipt['binary_sha256']):raise ValueError('Complete frozen24-case execution required')
    executed={r['name']:r for r in execution['cases']};lookup={};curves={};cases=[];hours=0
    for c in receipt['cases']:
        path=a.runs/(c['name']+'.jsonl');specpath=Path(c['file']);spec=json.loads(specpath.read_text())
        if (sha(specpath)!=c['sha256'] or executed[c['name']]['output_sha256']!=sha(path)
                or executed[c['name']]['exit_code']!=0 or spec['integration_step_s']!=c['integration_step_s']):raise ValueError('Convergence execution identity changed')
        rows=[json.loads(s) for s in path.read_text().splitlines()];_replay.audit(rows,336,spec['start']);hours+=len(rows)
        values=[_replay.metrics(r) for r in rows];key=(c['site'],c['branch'],c['integration_step_s'])
        if key in lookup:raise ValueError('Duplicate convergence case')
        lookup[key]=values;curves[c['name']]={'hours':[r['hours'] for r in rows],'values':values}
        cases.append({k:c[k] for k in ['name','site','branch','integration_step_s']}|
                     {'source_sha256':sha(path),'first_hourly_detected_exit_h':next((r['hours'] for r in rows if r['golden_gate']['ever_exited']),None),
                      'first_hourly_detected_return_h':next((r['hours'] for r in rows if r['golden_gate']['ever_returned']),None)})
    expected={(s,b,h) for s in ['chipps','delta','richmond_deep','gate_inside'] for b in ['control','E3'] for h in [60,30,15]}
    if set(lookup)!=expected or hours!=8064:raise ValueError('Convergence cohort/support differs')
    comparisons=[];allpass=True
    for site in ['chipps','delta','richmond_deep','gate_inside']:
        for branch in ['control','E3']:
            records={}
            for metric in lookup[(site,branch,60)][0]:
                series={h:np.array([r[metric] for r in lookup[(site,branch,h)]]) for h in [60,30,15]}
                coarse=difference(series[60],series[30]);fine=difference(series[30],series[15])
                gate=passes(coarse['time_mean_absolute'],fine['time_mean_absolute']) if metric in FRACTIONS else None
                if gate is False:allpass=False
                records[metric]={'60_minus30':coarse,'30_minus15':fine,'engineering_fraction_gate':gate}
            comparisons.append({'site':site,'branch':branch,'metrics':records})
    a.out.mkdir(parents=True,exist_ok=False)
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),
            'evaluation_mode':receipt['evaluation_mode'],'promotion_forbidden':receipt['promotion_forbidden'],'native_candidate_eligible':receipt['native_candidate_eligible'],
            'amendment_sha256':sha(Path(__file__).with_name('convergence-amendment.json')),
            'spec_receipt_sha256':sha(a.specs/'receipt.json'),'execution_sha256':sha(a.runs/'execution.json'),
            'binary_sha256':execution['binary_sha256'],'cases':cases,'comparisons':comparisons,'hourly_ledgers':hours,
            'mass_handoff_gates_pass':True,'numerical_screen_pass':allpass,
            'scope':'Pure-advection engineering convergence only; no observed accuracy or calibration. Same300s fate cadence; maximum hourly and first-hourly-detected timing retained separately. All reused dates/sites, coarse coastal carrier and unchanged network source.'}
    (a.out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (a.out/'curves.json').write_text(json.dumps(curves,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({'cases':24,'hourly_ledgers':hours,'numerical_screen_pass':allpass}))


if __name__=='__main__':main()
