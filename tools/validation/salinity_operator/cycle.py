"""Separately declared pre-origin cycling experiment; no parameter selection."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('operator_cycle_base',HERE/'run.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)


def run_event(args,decl,event):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation,snapshot
    from fdmr_runner import assimilation as a,delta
    exp=base.module(base.CODE/'tools/validation/assimilation/forecast_origin.py','operator_cycle_forecast')
    name=event['name'];path=args.out/(name+'.json');signature=base.digest(decl)
    if path.exists():
        r=json.loads(path.read_text())
        if r['signature']!=signature or base.sha(path.with_suffix('.npz'))!=r['trace_sha256']:
            raise ValueError('existing cycle case differs')
        return
    cpu,wall=time.process_time(),time.monotonic()
    reference=json.loads((args.reference/(name+'.json')).read_text())
    if reference['signature']!=decl['reference_signature'] or base.sha(args.reference/(name+'.npz'))!=reference['trace_sha256']:
        raise ValueError('factorial control reference changed')
    plan=decl['plan'];origin,end=base.stamp(event['origin']),base.stamp(event['end']);main=args.frozen/'run/qual_ec.inp'
    cfg=a.settings(delta.load(args.frozen/'region'))
    for key in ('window_h','base','space','error_ratio','max_factor','min_share'):
        if cfg[key]!=plan['initialization'][key]:raise ValueError('declared analysis settings changed')
    water,src,g,first,last,initial,prep=exp.own_water(args.frozen/'region',args.frozen/'run',main,21,
        origin,end=end,warmup_days=7,dsstool=args.frozen/'runtime/dsstool')
    hashes=base.water_hashes(water,exp)
    if hashes!=reference['water_sha256']:raise ValueError('factorial water does not reproduce')
    given,ge,missing=a.points(cfg['stations'],g,main);held,he,missing_h=a.points(cfg['held_out'],g,main)
    a.check_apart(given,ge,held,he)
    if missing_h or [p[0] for p in held]!=plan['stations']:raise ValueError('held station support differs')
    given_cell=base.endpoint_points(given,g.net);held_cell=base.endpoint_points(held,g.net)
    issue=qd.record_of(g,origin);every=900//g.dt;window=int(25*3600//g.dt)
    at=[issue+int(h*3600//g.dt) for h in plan['analysis_offsets_hours']]
    branch=at[0]-window-every
    if g.dt!=300 or branch<first or g.t0+issue*g.dt!=origin:raise ValueError('clock or pre-cycle support differs')
    store=exp.Readings(sqlite3.connect((args.frozen/'gauges.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True))
    try:
        obs=a.observed(store,ge,g,last,through=origin);verification=a.observed(store,he,g,last)
    finally:store.db.close()
    obs[issue+1:]=np.nan
    _,_,saved,warmup=qd.run(water,src,g,first,branch,[],start=initial)
    _,_,free_origin,_=qd.run(water,src,g,branch,issue,[],start=snapshot(saved))
    if exp.state_digest(free_origin)!=reference['free_origin_state_sha256']:raise ValueError('free origin does not reproduce')
    saved_hash=exp.state_digest(saved);points=given+held+held_cell
    arrays={};receipts={};parity={}
    with np.load(args.reference/(name+'.npz')) as old:
        for key in ('times','observed','own_flow','station_names','persistence','preceding_25h_mean','previous_24h_repeat'):
            arrays[key]=old[key].copy()
        for state in ('free','once_legacy_10km','once_channel_end_10km'):
            for op in ('legacy','channel_end','given'):arrays[state+'_'+op]=old[state+'_'+op].copy()
            receipts[state]={'reused_reference':str(args.reference/(name+'.json')),**reference['branches'][state]}
    for name_state,mode,schedule in [('once_legacy_10km','legacy',[issue]),
            ('cycled_legacy_10km','legacy',at),('cycled_channel_end_10km','channel_end',at)]:
        pts=given if mode=='legacy' else given_cell
        analysis=Assimilation(g.net,pts,obs,schedule,window,10000.,cfg['error_ratio'],cfg['space'],
            cfg['min_share'],np.log(cfg['max_factor']),base=cfg['base'])
        _,_,state,analysis_check=qd.run(water,src,g,branch,issue,[],start=snapshot(saved),assimilate=analysis)
        base.gate(analysis_check,state,np.array([]))
        if [row['record'] for row in analysis.log]!=schedule:
            raise ValueError('analysis clock changed')
        actual_added=float(sum(row['salt_added'] for row in analysis.log))
        if abs(actual_added-analysis_check.get('assimilated',0.))>1e-12*max(1.,abs(actual_added)):
            raise ValueError('analysis increments do not match interval ledger')
        increment=state.mass()-free_origin.mass();start_hash=exp.state_digest(state)
        print(event['name']+' '+name_state,flush=True)
        rec,values,final,check=qd.run(water,src,g,issue,last,points,start=state,every=every)
        normalized=base.gate(check,final,values)
        if not np.array_equal(g.t0+rec*g.dt,arrays['times']):raise ValueError('cycle output support differs')
        if not np.array_equal(verification[rec],arrays['observed'],equal_nan=True):raise ValueError('target observations changed')
        pieces={'legacy':values[:,len(given):len(given)+len(held)],'channel_end':values[:,len(given)+len(held):],
                'given':values[:,:len(given)]}
        if name_state=='once_legacy_10km':
            for op,v in pieces.items():
                exact=np.array_equal(v,arrays[name_state+'_'+op]);parity[op]={'exact':exact}
                if not exact:raise ValueError('rerun once control differs')
        else:
            for op,v in pieces.items():arrays[name_state+'_'+op]=v
            receipts[name_state]={'check':check,'normalized_residual':normalized,'analysis':analysis.log,
                'analysis_window_check':analysis_check,'net_origin_inventory_difference_from_free':increment,
                'analysis_inventory_increments_sum':float(sum(row['salt_added'] for row in analysis.log)),
                'origin_state_sha256':start_hash,'final_state_sha256':exp.state_digest(final)}
    if base.water_hashes(water,exp)!=hashes or exp.state_digest(saved)!=saved_hash:raise ValueError('shared state changed')
    base.prior.unchanged(decl['sha256'])
    np.savez_compressed(path.with_suffix('.npz'),**arrays)
    base.save(path,{'signature':signature,'event':event,'trace_sha256':base.sha(path.with_suffix('.npz')),
        'branches':receipts,'parity':parity,'water_sha256':hashes,'free_origin_state_sha256':reference['free_origin_state_sha256'],
        'analysis_cutoff_utc':origin,'analyses_utc':[int(g.t0+r*g.dt) for r in at],'preparation':prep,
        'given_missing':missing,'warmup':warmup,'cpu_s':time.process_time()-cpu,'wall_s':time.monotonic()-wall})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('frozen','consistent','reference','out'):parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--plan',type=Path,default=HERE/'cycle-plan.json');parser.add_argument('--event');parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    for key in ('frozen','consistent','reference','out','plan'):setattr(args,key,getattr(args,key).resolve())
    sys.path.insert(0,str(base.CODE/'python'));args.out.mkdir(parents=True,exist_ok=True)
    plan=json.loads(args.plan.read_text());decl=base.declaration(args,plan)
    refdecl=json.loads((args.reference/'declaration.json').read_text());decl['reference_signature']=base.digest(refdecl)
    extra=[Path(__file__),args.reference/'declaration.json']+[args.reference/(e['name']+suffix) for e in plan['events'] for suffix in ('.npz','.json')]
    decl['sha256'].update({str(p.resolve()):base.sha(p) for p in extra})
    decl['inputs']['reference']=str(args.reference);path=args.out/'declaration.json'
    if path.exists() and base.digest(json.loads(path.read_text()))!=base.digest(decl):raise ValueError('cycle declaration changed')
    if not path.exists():base.save(path,decl)
    print('signature='+base.digest(decl),flush=True)
    if args.prepare_only:return
    selected=[e for e in plan['events'] if args.event is None or e['name']==args.event]
    if not selected:raise ValueError('unknown cycle event')
    for event in selected:run_event(args,decl,event)


if __name__=='__main__':main()
