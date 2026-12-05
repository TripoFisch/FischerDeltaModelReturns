"""Score every fresh paired native replay, retaining complete mass/fate curves."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import numpy as np

LEDGER=('in_water','canal_in_water','canal_exported','network_to_sea','mesh_to_sea','exported','diverted','lost_at_join','unsupported_at_join')
CUMULATIVE=('ever_exited','ever_returned','exit_crossings','return_crossings','ever_san_pablo','ever_suisun_carquinez')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def metrics(r):
    mass=r['released'];g=r['golden_gate'];bay,coast=r['meshes']
    outside=bay['in_water']-bay['inside_mouth']+coast['in_water']
    return {'current_outside_gate':outside/mass,'outside_or_exited_model':(outside+r['mesh_to_sea'])/mass,
            'ever_exited':g['ever_exited']/mass,'ever_returned':g['ever_returned']/mass,
            'exit_crossings':g['exit_crossings'],'return_crossings':g['return_crossings'],
            'coast_current':coast['in_water']/mass,'outer_model_loss':r['mesh_to_sea']/mass,
            'coast_entry_gross_mass':coast['released'],'coast_return_gross_mass':coast['handed_on'],
            'suisun_carquinez_current':g['now_suisun_carquinez']/mass,'suisun_carquinez_ever':g['ever_suisun_carquinez']/mass,
            'san_pablo_current':g['now_san_pablo']/mass,'san_pablo_ever':g['ever_san_pablo']/mass,
            'delta_current':r['networks'][0]['in_water']/mass,'lost_at_join':r['lost_at_join'],
            'unsupported_at_join':r['unsupported_at_join'],'diverted':r['diverted']/mass,
            'accounted_mass_error':sum(r[k] for k in LEDGER)-mass}


def audit(rows,duration,start):
    if [r['hours'] for r in rows]!=list(range(1,int(duration)+1)):
        raise ValueError('Missing, duplicate or truncated hourly support')
    previous=None
    for r in rows:
        if r['t']!=start+r['hours']*3600:raise ValueError('Absolute replay clock differs')
        if r['released']!=4096:raise ValueError('Declared equal-unit release mass changed')
        if not all(np.isfinite(r[k]) and r[k]>=0 for k in LEDGER):raise ValueError('Negative/nonfinite mass ledger')
        if abs(sum(r[k] for k in LEDGER)-4096)>1e-6 or abs(r['accounted']-4096)>1e-6:
            raise ValueError('Native and independent mass accounting failed')
        if r['lost_at_join']!=0 or r['unsupported_at_join']!=0:raise ValueError('Unsupported/lost join mass')
        g=r['golden_gate']
        for key in (*CUMULATIVE,'now_san_pablo','now_suisun_carquinez'):
            if not isinstance(g[key],int) or g[key]<0:raise ValueError('Invalid tag counts')
        if (not 0<=g['ever_returned']<=g['ever_exited']<=4096
                or g['return_crossings']>g['exit_crossings'] or g['exit_crossings']<g['ever_exited']
                or g['return_crossings']<g['ever_returned'] or g['sample_s']!=300):raise ValueError('Invalid cumulative fate ordering')
        for area in ['san_pablo','suisun_carquinez']:
            if not 0<=g['now_'+area]<=g['ever_'+area]<=4096:raise ValueError('Invalid regional tag counts')
        if previous is not None and any(g[k]<previous[k] for k in CUMULATIVE):raise ValueError('Nonmonotone cumulative fate')
        previous=g
        for mesh in r['meshes']:
            if not 0<=mesh['inside_mouth']<=mesh['in_water']<=4096:raise ValueError('Invalid mesh inventory')
        m=metrics(r)
        if not -1e-12<=m['current_outside_gate']<=1+1e-12:raise ValueError('Supported outside exceeds release inventory')


def stats(v):
    return {'mean':float(np.mean(v)),'min':float(min(v)),'max':float(max(v)),
            'positive':sum(x>0 for x in v),'negative':sum(x<0 for x in v),'zero':sum(x==0 for x in v)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--specs',type=Path,required=True);p.add_argument('--runs',type=Path,required=True)
    p.add_argument('--old-controls',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    receipt=json.loads((a.specs/'receipt.json').read_text());cases=receipt['cases']
    if len(cases)!=128 or len({c['name'] for c in cases})!=128:raise ValueError('All128 distinct cases required')
    if {c['branch'] for c in cases}!={'control','E3'}:raise ValueError('Incorrect paired branches')
    binary=Path(receipt['binary'])
    if sha(binary)!=receipt['binary_sha256']:raise ValueError('Frozen native binary changed')
    execution=json.loads((a.runs/'execution.json').read_text())
    if (execution.get('success') is not True or execution['spec_receipt_sha256']!=sha(a.specs/'receipt.json')
            or execution['binary_sha256']!=receipt['binary_sha256']):raise ValueError('Complete same-source execution proof required')
    executed={r['name']:r for r in execution['cases']}
    if len(executed)!=128:raise ValueError('All128 execution receipts required')
    a.out.mkdir(parents=True,exist_ok=False)
    scored=[];curves={};control_parity=[];hours=0
    for case in cases:
        specpath=Path(case['file'])
        if sha(specpath)!=case['sha256']:raise ValueError('Frozen release specification changed')
        spec=json.loads(specpath.read_text())
        path=a.runs/(case['name']+'.jsonl');rows=[json.loads(s) for s in path.read_text().splitlines()]
        if executed[case['name']]['exit_code']!=0 or executed[case['name']]['output_sha256']!=sha(path):raise ValueError('Executed output identity differs')
        audit(rows,case['duration_h'],spec['start']);hours+=len(rows)
        values=[metrics(r) for r in rows];ages=[r['hours'] for r in rows]
        panels={str(h):values[ages.index(h)] for h in [72,168,int(case['duration_h'])]}
        item={k:case[k] for k in ['name','branch','site','phase_hour','mode','seed','duration_h']}
        item.update(panels=panels,source_sha256=sha(path),
                    first_gate_exit_h=next((r['hours'] for r in rows if r['golden_gate']['ever_exited']>0),None),
                    first_coast_entry_h=next((r['hours'] for r in rows if r['meshes'][1]['released']>0),None))
        scored.append(item);curves[case['name']]={'hours':ages,'values':values}
        if case['branch']=='control':
            oldpath=a.old_controls/(case['name']+'.jsonl');old=[json.loads(s) for s in oldpath.read_text().splitlines()]
            control_parity.append({'name':case['name'],'exact_parsed_rows':rows==old,'prior_sha256':sha(oldpath),'new_sha256':sha(path)})
    if hours!=41856:raise ValueError('Declared hourly ledger count changed')
    keys=lambda r:(r['site'],r['phase_hour'],r['mode'],r['seed'])
    control={keys(r):r for r in scored if r['branch']=='control'};new={keys(r):r for r in scored if r['branch']=='E3'}
    if len(control)!=64 or control.keys()!=new.keys():raise ValueError('Incomplete matched release pairs')
    pairs=[]
    for key,c in control.items():
        r=new[key]
        pairs.append({k:r[k] for k in ['site','phase_hour','mode','seed','duration_h']}|
                     {'difference':{h:{k:r['panels'][h][k]-c['panels'][h][k] for k in c['panels'][h]} for h in c['panels']}})
    summary={}
    for site in ['chipps','delta','richmond_deep','gate_inside']:
        summary[site]={}
        for mode in ['diffusive','advection']:
            group={}
            for branch in ['control','E3','paired']:
                selected=[r for r in (pairs if branch=='paired' else scored) if r['site']==site and r['mode']==mode and (branch=='paired' or r['branch']==branch)]
                group[branch]={}
                for panel in ['72','168','tail']:
                    data=[r['difference' if branch=='paired' else 'panels'][str(int(r['duration_h'])) if panel=='tail' else panel] for r in selected]
                    group[branch][panel]={k:stats([r[k] for r in data]) for k in data[0]}
            summary[site][mode]=group
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),
            'evaluation_mode':receipt['evaluation_mode'],'promotion_forbidden':receipt['promotion_forbidden'],'native_candidate_eligible':receipt['native_candidate_eligible'],
            'spec_receipt_sha256':sha(a.specs/'receipt.json'),'binary_sha256':sha(binary),
            'execution_sha256':sha(a.runs/'execution.json'),
            'cases':scored,'paired':pairs,'summary':summary,'hourly_ledgers':hours,'mass_handoff_gates_pass':True,
            'all64_control_rows_exact_legacy':all(r['exact_parsed_rows'] for r in control_parity),'control_parity':control_parity,
            'limitations':['All128 cases freshly run on the same new native binary; all release/source dates reused.',
                           'Conservative dissolved numerical dye is not an observed spill or calibrated export probability.',
                           'Supported current outside excludes model-exterior censored mass. Gross seam transfers and cumulative exits/returns may exceed unique parcels.',
                           'All paired3/7day and fixed-end tail harms retained. Three seeds quantify numerical variation, not environmental confidence intervals.']}
    (a.out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (a.out/'curves.json').write_text(json.dumps(curves,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({'cases':len(scored),'hourly_ledgers':hours,'all64_control_rows_exact_legacy':result['all64_control_rows_exact_legacy']}))


if __name__=='__main__':main()
