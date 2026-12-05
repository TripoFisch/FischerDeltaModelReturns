"""Complete matched replay accounting and paired repair diagnostics."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

LEDGER=['in_water','canal_in_water','canal_exported','network_to_sea','mesh_to_sea','exported','diverted','lost_at_join','unsupported_at_join']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def metrics(r):
    mass=r['released'];g=r['golden_gate']
    outside=r['meshes'][0]['in_water']-r['meshes'][0]['inside_mouth']+r['meshes'][1]['in_water']
    return {'current_outside_gate':outside/mass,'outside_or_exited_model':(outside+r['mesh_to_sea'])/mass,
            'ever_exited':g['ever_exited']/mass,'ever_returned':g['ever_returned']/mass,
            'coast_current':r['meshes'][1]['in_water']/mass,'outer_model_loss':r['mesh_to_sea']/mass,
            'coast_entry_gross_mass':r['meshes'][1]['released'],'coast_return_gross_mass':r['meshes'][1]['handed_on'],
            'suisun_carquinez_current':g['now_suisun_carquinez']/mass,'suisun_carquinez_ever':g['ever_suisun_carquinez']/mass,
            'san_pablo_current':g['now_san_pablo']/mass,'delta_current':r['networks'][0]['in_water']/mass,
            'lost_at_join':r['lost_at_join'],'unsupported_at_join':r['unsupported_at_join'],
            'diverted':r['diverted']/mass,'accounted_mass_error':sum(r[k] for k in LEDGER)-mass}


def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    first=json.loads((a.root/'specs-g2/receipt.json').read_text());amended=json.loads((a.root/'specs-g4/receipt.json').read_text())
    if not json.loads((a.root/'results/replays-g1/execution.json').read_text())['success'] or not json.loads((a.root/'results/replays-g2/execution.json').read_text())['success']:
        raise ValueError('Incomplete replay batch')
    cases=[];curves={};checks=0
    for case in first['cases']:
        folder='replays-g2' if case['branch']=='reconstructed' else 'replays-g1'
        path=a.root/'results'/folder/(case['name']+'.jsonl')
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        ages=[r['hours'] for r in rows]
        if ages!=list(range(1,int(case['duration_h'])+1)):
            raise ValueError('Case has missing, duplicate, or unexpected hourly support')
        values=[];previous=None
        for r in rows:
            m=metrics(r);checks+=1
            if abs(m['accounted_mass_error'])>1e-6 or m['lost_at_join']!=0 or m['unsupported_at_join']!=0:
                raise ValueError('Mass/handoff accounting failed')
            g=r['golden_gate'];checks+=3
            if not 0<=g['ever_returned']<=g['ever_exited']<=r['released'] or g['return_crossings']>g['exit_crossings'] or g['exit_crossings']<g['ever_exited']:
                raise ValueError('Invalid cumulative gate counts')
            if previous is not None:
                checks+=4
                if any(g[k]<previous[k] for k in ['ever_exited','ever_returned','exit_crossings','return_crossings']):
                    raise ValueError('Nonmonotone gate count')
            previous=g;values.append(m)
        panels={str(h):values[ages.index(h)] for h in [72,168,ages[-1]]}
        first_gate=next((r['hours'] for r in rows if r['golden_gate']['ever_exited']>0),None)
        first_coast=next((r['hours'] for r in rows if r['meshes'][1]['released']>0),None)
        cases.append({k:case[k] for k in ['name','site','phase_hour','mode','seed','branch','duration_h']}|{'panels':panels,'first_gate_exit_h':first_gate,'first_coast_entry_h':first_coast,'source_sha256':sha(path)})
        curves[case['name']]={'hours':ages,'values':values}
    lookup={r['name']:r for r in cases};paired=[]
    for r in cases:
        if r['branch']!='repaired':continue
        prefix=r['name'].removesuffix('repaired');base=lookup[prefix+'reconstructed'];old=lookup[prefix+'archived']
        if r['duration_h']!=base['duration_h']:raise ValueError('Unequal pair support')
        paired.append({k:r[k] for k in ['site','phase_hour','mode','seed','duration_h']}|{
            'repair_minus_symmetric_control':{h:{k:r['panels'][h][k]-base['panels'][h][k] for k in r['panels'][h]} for h in r['panels']},
            'symmetric_control_minus_archive':{h:{k:base['panels'][h][k]-old['panels'][h][k] for k in r['panels'][h]} for h in r['panels']}})
    grouped={}
    for site in ['chipps','delta','richmond_deep','gate_inside']:
        grouped[site]={}
        for mode in ['diffusive','advection']:
            selected=[r for r in cases if r['site']==site and r['mode']==mode]
            group={}
            for branch in ['archived','reconstructed','repaired']:
                group[branch]={}
                for h in ['72','168']:
                    data=[r['panels'][h] for r in selected if r['branch']==branch]
                    group[branch][h]={k:{'mean':float(np.mean([d[k] for d in data])),'min':min(d[k] for d in data),'max':max(d[k] for d in data)} for k in data[0]}
            group['paired_day7']={}
            pp=[r for r in paired if r['site']==site and r['mode']==mode]
            for k in pp[0]['repair_minus_symmetric_control']['168']:
                v=[r['repair_minus_symmetric_control']['168'][k] for r in pp]
                group['paired_day7'][k]={'mean':float(np.mean(v)),'min':min(v),'max':max(v),'positive':sum(x>0 for x in v),'negative':sum(x<0 for x in v),'zero':sum(x==0 for x in v)}
            grouped[site][mode]=group
    result={'plan_sha256':first['plan_sha256'],'amendment_sha256':amended['amendment_sha256'],'selected_cases':len(cases),'retained_asymmetric_controls':64,
            'audit_checks':checks,'mass_and_handoff_gates_pass':True,'source_receipt_sha256':sha(a.root/'specs-g2/receipt.json'),
            'symmetric_receipt_sha256':sha(a.root/'specs-g4/receipt.json'),'cases':cases,'paired':paired,'summary':grouped,
            'limitations':['Reused historical fields and locations; no independent environmental accuracy or as-issued forecast claim.',
                           'Current outside, ever exited, ever returned, coastal entry and outer-model loss are distinct; no permanent-export probability.',
                           'Unique equal-unit-mass tags sampled300s. Gross coast transfer mass can exceed release mass through repeated crossing; it is not unique-particle fraction.',
                           'Common3/7day ages complete; final endpointDec5 00Z gives336/330/324/318h by release phase.',
                           'Three Monte Carlo seeds show numerical variability; no confidence/significance claim. Existing node diffusivity is held, with source-derived coefficients only at new nodes.']}
    (a.out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (a.out/'curves.json').write_text(json.dumps(curves,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({site:{mode:{'day7_outside':{b:g[b]['168']['current_outside_gate']['mean'] for b in ['archived','reconstructed','repaired']},'paired':g['paired_day7']['current_outside_gate']} for mode,g in sg.items()} for site,sg in grouped.items()}))


if __name__=='__main__':main()
