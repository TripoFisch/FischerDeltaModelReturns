"""Score the declared sampling/initialization factorial without tuning."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import importlib.util


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


HERE=Path(__file__).resolve().parent
run=module(HERE/'run.py','operator_scoring_run')
metrics=module(HERE.parent/'salinity_matched_reference/score.py','operator_matched_metrics')


def pairs(plan):
    """Every fixed factorial contrast; no winning-branch selection."""
    result=[]
    for state in plan['states']:
        name=state['name']
        result.append((name+'_legacy',name+'_channel_end','output_only'))
    for output in plan['outputs']:
        for state in plan['states'][1:]:
            result.append(('free_'+output,state['name']+'_'+output,'initialization'))
        for length in (10,5):
            result.append((f'once_legacy_{length}km_'+output,f'once_channel_end_{length}km_'+output,'innovation_operator'))
        for mode in ('legacy','channel_end'):
            result.append((f'once_{mode}_10km_'+output,f'once_{mode}_5km_'+output,'localization'))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();decl=json.loads((args.out/'declaration.json').read_text());plan=decl['plan'];signature=run.digest(decl)
    run.prior.unchanged(decl['sha256'])
    physical=[s['name']+'_'+op for s in plan['states'] for op in plan['outputs']]
    names={'models':physical,'causal_baselines':physical+['persistence','preceding_25h_mean','previous_24h_repeat']}
    results={};masks={}
    for event in plan['events']:
        name=event['name'];receipt=json.loads((args.out/(name+'.json')).read_text())
        if receipt['signature']!=signature or run.sha(args.out/(name+'.npz'))!=receipt['trace_sha256']:
            raise ValueError('incomplete or changed event')
        if any(not r['exact'] for r in receipt['parity'].values()):raise ValueError('baseline parity failed')
        panels={}
        with np.load(args.out/(name+'.npz')) as arrays:
            times=arrays['times'];obs=arrays['observed']
            if not np.array_equal(times,np.arange(run.stamp(event['origin'])+900,run.stamp(event['end'])+1,900)):
                raise ValueError('time support differs')
            if any(not np.isfinite(arrays[k]).all() or (arrays[k]<0).any() for k in physical):
                raise ValueError('model coverage cannot censor observations')
            masks[name+'_times']=times
            for panel,branches in names.items():
                rows={};common=[]
                for j,station in enumerate(plan['stations']):
                    row,keep=metrics.evaluate(times,obs[:,j],{k:arrays[k][:,j] for k in branches},arrays['own_flow'][:,j])
                    rows[station]=row;common.append(keep)
                masks[name+'_'+panel]=np.column_stack(common)
                aggregate=metrics.aggregate(rows,plan['stations'],branches)
                regional={region:metrics.aggregate(rows,stations,branches) for region,stations in plan['fixed_groups'].items()}
                contrasts=[]
                for old,new,kind in pairs(plan):
                    contrast=metrics.harms(rows,old,new)
                    contrast['kind']=kind
                    contrast['aggregate_delta']=aggregate[new]['daily_mean']['mae']-aggregate[old]['daily_mean']['mae']
                    contrast['regional_delta']={r:v[new]['daily_mean']['mae']-v[old]['daily_mean']['mae'] for r,v in regional.items()}
                    contrasts.append(contrast)
                panels[panel]={'stations':rows,'all_stations':aggregate,'regions':regional,'contrasts':contrasts}
        results[name]={'event':event,'panels':panels,'budgets':receipt['branches'],'parity':receipt['parity']}
    np.savez_compressed(args.out/'common-support.npz',**masks)
    result={'schema':1,'classification':plan['classification'],'signature':signature,'events':results,
        'support_sha256':run.sha(args.out/'common-support.npz'),
        'postprocessing_sha256':{str(p):run.sha(p) for p in (Path(__file__),HERE.parent/'salinity_matched_reference/score.py',HERE.parent/'salinity_attribution/metrics.py')}}
    run.save(args.out/'results.json',result)
    print(json.dumps({k:v['panels']['models']['all_stations'] for k,v in results.items()},indent=2))


if __name__=='__main__':main()
