"""Retain every declared dye case and every complete hourly mass ledger."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nearshore_join'))
from score import metrics


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def stats(v):
    return {'mean':float(np.mean(v)),'min':float(min(v)),'max':float(max(v)),'positive':sum(x>0 for x in v),'negative':sum(x<0 for x in v),'zero':sum(x==0 for x in v)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    receipt=json.loads((a.root/'specs-h3/receipt.json').read_text())
    execution=json.loads((a.root/'results/replays-h3/execution.json').read_text())
    cases=[];curves={};failures=[];hours=0
    for c in receipt['cases']:
        folder='reused-controls-h3' if c['branch']=='control' else 'replays-h3'
        path=a.root/'results'/folder/(c['name']+'.jsonl')
        if not path.exists():
            failures.append({'case':c['name'],'failure':'missing output'});continue
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        ages=[r['hours'] for r in rows]
        if ages!=list(range(1,int(c['duration_h'])+1)):
            failures.append({'case':c['name'],'failure':'incomplete or non-hourly support','hours':len(ages)})
        values=[];previous=None
        for r in rows:
            m=metrics(r);hours+=1
            g=r['golden_gate']
            if abs(m['accounted_mass_error'])>1e-6 or m['lost_at_join']!=0 or m['unsupported_at_join']!=0:
                failures.append({'case':c['name'],'hour':r['hours'],'failure':'mass/handoff gate','metrics':m})
            if not 0<=g['ever_returned']<=g['ever_exited']<=r['released'] or g['return_crossings']>g['exit_crossings']:
                failures.append({'case':c['name'],'hour':r['hours'],'failure':'cumulative fate ordering'})
            if previous is not None and any(g[k]<previous[k] for k in ['ever_exited','ever_returned','exit_crossings','return_crossings']):
                failures.append({'case':c['name'],'hour':r['hours'],'failure':'nonmonotone cumulative counts'})
            previous=g;values.append(m)
        panels={str(h):values[ages.index(h)] for h in [72,168,int(c['duration_h'])] if h in ages}
        row={k:c[k] for k in ['name','site','phase_hour','mode','seed','branch','duration_h']}
        row.update(panels=panels,source_sha256=sha(path),first_gate_exit_h=next((r['hours'] for r in rows if r['golden_gate']['ever_exited']>0),None),first_coast_entry_h=next((r['hours'] for r in rows if r['meshes'][1]['released']>0),None))
        cases.append(row);curves[c['name']]={'hours':ages,'values':values}
    lookup={r['name']:r for r in cases};pairs=[]
    for r in cases:
        if r['branch']=='control':continue
        control=lookup[r['name'].removesuffix(r['branch'])+'control']
        pairs.append({k:r[k] for k in ['site','mode','phase_hour','seed','branch','duration_h']}|{'difference':{h:{k:r['panels'][h][k]-control['panels'][h][k] for k in r['panels'][h]} for h in r['panels'] if h in control['panels']}})
    summary={}
    for site in ['chipps','delta','richmond_deep','gate_inside']:
        summary[site]={}
        for mode in ['diffusive','advection']:
            selected=[c for c in cases if c['site']==site and c['mode']==mode]
            group={}
            for branch in ['control','E1','raw']:
                group[branch]={}
                for panel in ['72','168','tail']:
                    data=[c['panels'].get(str(int(c['duration_h'])) if panel=='tail' else panel) for c in selected if c['branch']==branch]
                    data=[d for d in data if d is not None]
                    group[branch][panel]={k:stats([d[k] for d in data]) for k in data[0]} if data else {}
            group['paired']={}
            for branch in ['E1','raw']:
                pp=[r for r in pairs if r['site']==site and r['mode']==mode and r['branch']==branch]
                group['paired'][branch]={}
                for panel in ['72','168','tail']:
                    data=[r['difference'].get(str(int(r['duration_h'])) if panel=='tail' else panel) for r in pp];data=[d for d in data if d is not None]
                    group['paired'][branch][panel]={k:stats([d[k] for d in data]) for k in data[0]} if data else {}
            summary[site][mode]=group
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),'metrics_source_sha256':sha(Path(__file__).resolve().parents[1]/'nearshore_join/score.py'),
            'receipt_sha256':sha(a.root/'specs-h3/receipt.json'),'execution_sha256':sha(a.root/'results/replays-h3/execution.json'),'declared_cases':192,'available_cases':len(cases),'hourly_ledgers':hours,
            'mass_handoff_gates_pass':not failures,'execution_success':execution['success'],'failures':failures,'cases':cases,'paired':pairs,'summary':summary,
            'scope':'All three branches share repaired geometry and fixed Bay/network/source fields. Raw coast is intentionally coupling-inconsistent diagnostic. Conservative dissolved dye is not an observed spill or forecast. Supported outside differs from cumulative exits/returns and censored exterior loss.'}
    (a.out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    (a.out/'curves.json').write_text(json.dumps(curves,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'available_cases':len(cases),'hourly_ledgers':hours,'failures':len(failures),'day7':{s:{b:summary[s]['diffusive'][b]['168'].get('current_outside_gate') for b in ['control','E1','raw']} for s in summary}}),flush=True)


if __name__=='__main__':main()
