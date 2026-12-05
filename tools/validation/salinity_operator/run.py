"""Frozen output/innovation/localization factorial on existing own-water cases."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[2]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


prior = module(HERE.parent/'salinity_attribution/run.py', 'operator_prior')
sha, digest, save, stamp = prior.sha, prior.digest, prior.save, prior.stamp


def endpoint_points(points, net):
    """Change only endpoints, retaining all interior output interpolation."""
    result = []
    for name, c, x in points:
        length = float(net.length[c])
        if abs(x) <= 1e-6:
            result.append((name, c, 0., 'channel_cell'))
        elif abs(x-length) <= 1e-6:
            result.append((name, c, length, 'channel_cell'))
        else:
            result.append((name, c, x))
    return result


def water_hashes(water, exp):
    result = {k: exp.array_digest(getattr(water,k)) for k in ('flow','volume','pool_volume','opening_flow','qext')}
    return {**result, **{k:[exp.array_digest(v) for v in getattr(water,k)] for k in ('basin_volume','basin_flow')}}


def gate(check, state, output):
    scale = max(1., abs(check['mass_start'])+abs(check['in'])+abs(check['out'])+abs(check.get('assimilated',0.)))
    residual = abs(check['unaccounted'])/scale
    if residual > 1e-6 or any(not np.isfinite(v).all() or (v < -1e-8).any()
        for v in [state.c,state.cn,state.cp,*state.cb,output]):
        raise ValueError('inventory, finite-state or positivity gate failed')
    return residual


def baseline_arrays(observed, issue, step):
    """Causal controls from original pre-origin target rows only."""
    out = {}
    n, columns = 14*86400//900, observed.shape[1]
    for kind in ('persistence','preceding_25h_mean','previous_24h_repeat'):
        values = np.full((n,columns),np.nan)
        for j in range(columns):
            past = observed[:issue+1,j]
            good = np.where(np.isfinite(past)&(past>=0))[0]
            if kind == 'persistence' and len(good) and (issue-good[-1])*step <= 3600:
                values[:,j] = past[good[-1]]
            elif kind == 'preceding_25h_mean':
                window = observed[max(0,issue-25*3600//step+900//step):issue+1:900//step,j]
                valid = np.isfinite(window)&(window>=0)
                if valid.sum() >= 50:
                    values[:,j] = window[valid].mean()
            elif kind == 'previous_24h_repeat':
                indices = issue-86400//step+(np.arange(n)%96+1)*(900//step)
                if indices.min() >= 0:
                    values[:,j] = observed[indices,j]
        out[kind] = values
    return out


def declaration(args, plan):
    paths = {args.plan,Path(__file__),HERE.parent/'salinity_attribution/run.py'}
    for package in ('fdmr_plugins','fdmr_runner','fdmr_adapters','fdmr_store'):
        paths.update((CODE/'python'/package).rglob('*.py'))
    paths.update((CODE/'tools/validation/assimilation').glob('*.py'))
    paths.update(p for p in args.frozen.rglob('*') if p.is_file())
    paths.add(Path(importlib.util.find_spec('fdmr_py').origin))
    for event in plan['events']:
        for suffix in ('.json','.npz'):
            p = args.consistent/(event['name']+suffix)
            if p.exists(): paths.add(p)
    return {'plan':plan,'sha256':{str(p.resolve()):sha(p) for p in sorted(paths)},
        'python':sys.version,'numpy':np.__version__,'inputs':{k:str(getattr(args,k)) for k in ('frozen','consistent')}}


def event_run(args, decl, event):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation, snapshot
    from fdmr_runner import assimilation as a, delta
    exp = module(CODE/'tools/validation/assimilation/forecast_origin.py','operator_forecast')
    name, signature = event['name'],digest(decl)
    receipt_path = args.out/(name+'.json')
    if receipt_path.exists():
        old=json.loads(receipt_path.read_text())
        if old['signature']!=signature or sha(receipt_path.with_suffix('.npz'))!=old['trace_sha256']:
            raise ValueError('existing case differs from frozen declaration')
        return
    cpu,wall=time.process_time(),time.monotonic()
    plan=decl['plan'];origin,end=stamp(event['origin']),stamp(event['end'])
    main=args.frozen/'run/qual_ec.inp'
    cfg=a.settings(delta.load(args.frozen/'region'))
    for key in ('window_h','base','space','error_ratio','max_factor','min_share'):
        if cfg[key]!=plan['initialization'][key]:raise ValueError('declared assimilation settings changed')
    water,src,g,first,last,initial,preparation=exp.own_water(args.frozen/'region',args.frozen/'run',main,
        21,origin,end=end,warmup_days=7,dsstool=args.frozen/'runtime/dsstool')
    hashes=water_hashes(water,exp)
    given,ge,miss=a.points(cfg['stations'],g,main)
    held,he,miss_h=a.points(cfg['held_out'],g,main)
    if miss_h or [p[0] for p in held]!=plan['stations']:raise ValueError('fixed station support differs')
    a.check_apart(given,ge,held,he)
    given_cell,held_cell=endpoint_points(given,g.net),endpoint_points(held,g.net)
    issue=qd.record_of(g,origin);every=900//g.dt;window=int(25*3600//g.dt)
    if g.dt!=300 or g.t0+g.dt*issue!=origin:raise ValueError('declared model clock differs')
    branch=issue-window-every
    if branch<first:raise ValueError('insufficient pre-analysis water')
    store=exp.Readings(sqlite3.connect((args.frozen/'gauges.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True))
    try:
        obs=a.observed(store,ge,g,last,through=origin)
        target=a.observed(store,he,g,last)
    finally:store.db.close()
    obs[issue+1:]=np.nan
    _,_,before,warmup=qd.run(water,src,g,first,branch,[],start=initial)
    _,_,free_origin,_=qd.run(water,src,g,branch,issue,[],start=snapshot(before))
    original_hash=exp.state_digest(before);free_hash=exp.state_digest(free_origin)
    points=given+held+held_cell
    arrays=baseline_arrays(target,issue,g.dt);receipts={};parity={}
    reference_path=args.consistent/(name+'.json')
    reference=json.loads(reference_path.read_text()) if reference_path.exists() else None
    if reference:
        if sha(reference_path.with_suffix('.npz'))!=reference['trace_sha256']:raise ValueError('reference trace hash differs')
        if any(hashes[k]!=v for k,v in reference['own_water_sha256'].items()):raise ValueError('reference water differs')
    for state_spec in plan['states']:
        key=state_spec['name'];analysis=None;before_analysis=[]
        if key=='free':state=snapshot(free_origin);analysis_check={};analysis_log=[]
        else:
            pts=given if state_spec['analysis_operator']=='legacy' else given_cell
            analysis=Assimilation(g.net,pts,obs,[issue],window,state_spec['length_m'],cfg['error_ratio'],
                cfg['space'],cfg['min_share'],np.log(cfg['max_factor']),base=cfg['base'])
            def apply(r,tr):
                if r==issue:before_analysis.append(exp.state_digest(tr))
                analysis(r,tr)
            _,_,state,analysis_check=qd.run(water,src,g,branch,issue,[],start=snapshot(before),assimilate=apply)
            if before_analysis!=[free_hash]:raise ValueError('physical state differed before analysis')
            analysis_log=analysis.log
            gate(analysis_check,state,np.array([]))
        initial_inventory=state.mass()-free_origin.mass()
        start_hash=exp.state_digest(state)
        print(name+' '+key,flush=True)
        records,values,final,check=qd.run(water,src,g,issue,last,points,start=state,every=every)
        normalized=gate(check,final,values)
        expected=np.arange(origin+900,end+1,900)
        if not np.array_equal(g.t0+records*g.dt,expected):raise ValueError('output support differs')
        arrays[key+'_legacy']=values[:,len(given):len(given)+len(held)]
        arrays[key+'_channel_end']=values[:,len(given)+len(held):]
        arrays[key+'_given']=values[:,:len(given)]
        if reference and key in ('free','once_legacy_10km'):
            with np.load(reference_path.with_suffix('.npz')) as ref:
                oldkey='ec_free' if key=='free' else 'ec_once'
                if oldkey in ref:
                    exact=np.array_equal(values[:,:len(given)+len(held)],ref[oldkey])
                    parity[key]={'exact':exact,'maximum_difference':float(np.max(abs(values[:,:len(given)+len(held)]-ref[oldkey])))}
                    if not exact:raise ValueError('prior control does not reproduce exactly')
                if not np.array_equal(target[records],ref['verification'][:,len(given):],equal_nan=True):
                    raise ValueError('prior target observations differ')
        receipts[key]={'check':check,'normalized_residual':normalized,'initial_inventory_increment':initial_inventory,
            'origin_state_sha256':start_hash,'final_state_sha256':exp.state_digest(final),
            'analysis':analysis_log,'analysis_window_check':analysis_check}
    if water_hashes(water,exp)!=hashes or exp.state_digest(before)!=original_hash:raise ValueError('shared state changed')
    arrays['times']=expected;arrays['observed']=target[records]
    arrays['own_flow']=np.mean(water.flow[records][:,[p[1] for p in held],:],axis=2)
    arrays['station_names']=np.asarray(plan['stations'])
    prior.unchanged(decl['sha256'])
    np.savez_compressed(receipt_path.with_suffix('.npz'),**arrays)
    save(receipt_path,{'signature':signature,'event':event,'trace_sha256':sha(receipt_path.with_suffix('.npz')),
        'branches':receipts,'parity':parity,'free_origin_state_sha256':free_hash,'water_sha256':hashes,
        'given_points':given,'given_endpoint_points':given_cell,'held_points':held,'held_endpoint_points':held_cell,
        'analysis_cutoff_utc':origin,'given_missing':miss,'preparation':preparation,'warmup':warmup,
        'cpu_s':time.process_time()-cpu,'wall_s':time.monotonic()-wall})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('frozen','consistent','out'):parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--plan',type=Path,default=HERE/'plan.json')
    parser.add_argument('--prepare-only',action='store_true');parser.add_argument('--event')
    args=parser.parse_args()
    for key in ('frozen','consistent','out','plan'):setattr(args,key,getattr(args,key).resolve())
    sys.path.insert(0,str(CODE/'python'));args.out.mkdir(parents=True,exist_ok=True)
    plan=json.loads(args.plan.read_text());decl=declaration(args,plan);path=args.out/'declaration.json'
    if path.exists() and digest(json.loads(path.read_text()))!=digest(decl):raise ValueError('declaration changed')
    if not path.exists():save(path,decl)
    print('signature='+digest(decl),flush=True)
    if args.prepare_only:return
    selected=[e for e in plan['events'] if args.event is None or args.event==e['name']]
    if not selected:raise ValueError('unknown event')
    for event in selected:event_run(args,decl,event)


if __name__=='__main__':main()
