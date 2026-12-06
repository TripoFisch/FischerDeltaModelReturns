"""Frozen August conditional replay, with three separately attributed branches."""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import time

import h5py
import numpy as np

HERE=Path(__file__).resolve().parent
CODE=HERE.parents[2]
sys.path.insert(0,str(CODE/'python'))
from methods import accepted,baselines,qa,score

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

base=module(HERE.parent/'salinity_operator/run.py','contest_operator')
boundary=module(HERE.parent/'martinez_filtering/boundary.py','contest_boundary')

def read_rows(db,site,start,end):
    cols={r[1] for r in db.execute('PRAGMA table_info(obs)')}
    fetched='o.fetched_at' if 'fetched_at' in cols else 'NULL'
    return [list(r) for r in db.execute(f"SELECT o.t,o.value,o.qualifier,{fetched} FROM obs o JOIN series s ON s.id=o.series_id WHERE s.source='cdec' AND s.site=? AND s.parameter='specific_conductance' AND o.t>=? AND o.t<=? ORDER BY o.t",(site,int(start),int(end)))]

def select(args,plan):
    from fdmr_plugins.dsm2.fields import tidefile_start,interval_s
    with h5py.File(args.frozen/'run/output/hist_fc_mss.h5','r') as h:
        f=h['hydro/data/channel flow'];t0=tidefile_start(f.attrs['start_time'][0]);dt=int(interval_s(f.attrs['interval'][0]));last=t0+(f.shape[0]-1)*dt
    db=sqlite3.connect((args.frozen/'gauges.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
    candidates=[];selected=None
    for origin in range(base.stamp('2026-08-18T08:00:00Z'),base.stamp('2026-09-03T08:00:00Z'),86400):
        end=origin+14*86400
        coverage={s:sum(qa(r) for r in read_rows(db,s,origin+1,end)) for s in plan['held_sites']}
        ok=origin-7*86400>t0 and end<=last and min(coverage.values())>0
        row={'origin':origin,'end':end,'hydraulic_support':origin-7*86400>t0 and end<=last,'QA_target_counts_only':coverage,'eligible':ok}
        candidates.append(row)
        if ok:selected=row;break
    db.close()
    return {'selected':selected,'candidates':candidates,'hydro_start':t0,'hydro_end':last,'selection_has_no_model_values':True,'scope':'New fixed August window; historical revised inputs. Broad prior rolling validation can expose this month, so independent untouched status is not asserted.'}

def execute(args,plan,selection):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation,snapshot
    from fdmr_runner import assimilation as a,delta
    exp=module(CODE/'tools/validation/assimilation/forecast_origin.py','contest_forecast')
    selected=selection['selected']
    if selected is None:raise ValueError('no eligible fixed-calendar event')
    origin,end=selected['origin'],selected['end'];main=args.frozen/'run/qual_ec.inp'
    cpu,wall=time.process_time(),time.monotonic()
    water,source,g,first,last,initial,prep=exp.own_water(args.frozen/'region',args.frozen/'run',main,21,origin,end=end,warmup_days=7,dsstool=args.frozen/'runtime/dsstool')
    cfg=a.settings(delta.load(args.frozen/'region'))
    for key in ('window_h','length_m','base','space','error_ratio','max_factor','min_share'):
        if cfg[key]!=plan['initialization'][key]:raise ValueError('initialization settings differ: '+key)
    given,ge,missing=a.points(cfg['stations'],g,main);held,he,missing_h=a.points(cfg['held_out'],g,main)
    a.check_apart(given,ge,held,he)
    sites=[e['site'] for e in he]
    if sites!=plan['held_sites'] or missing_h:raise ValueError('fixed held station identity/order mismatch')
    issue=qd.record_of(g,origin);window=25*3600//g.dt;every=900//g.dt;branch=issue-window-every
    if branch<first or g.t0+issue*g.dt!=origin:raise ValueError('preanalysis/clock mismatch')
    db=sqlite3.connect((args.frozen/'gauges.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
    observed=np.full((last+1,len(held)),np.nan);analysis_obs=np.full((last+1,len(given)),np.nan)
    raw={};decisions={};targets=np.arange(origin+900,end+1,900);arrays={}
    for group,entries,values in [('given',ge,analysis_obs),('held',he,observed)]:
        for j,e in enumerate(entries):
            rows=read_rows(db,e['site'],origin-26*3600,end if group=='held' else origin)
            raw[e['site']]=rows
            valid,rejected=accepted(rows,origin if group=='given' else None,getattr(args,'available_by',None),1800)
            latest=max((r[0] for r in valid if r[0]<=origin-1800),default=None)
            if group=='given' and (latest is None or origin-latest>3600):
                rejected['stale_station']=len(valid);valid=[]
            for r in valid:
                record=(r[0]-g.t0)//g.dt
                if 0<=record<=last and r[0]==g.t0+record*g.dt:values[record,j]=r[1]
            decisions[e['site']]={'group':group,'rejections':rejected,'accepted':len(valid),'latest_preorigin':latest,'historical_rows_fetched_after_origin':sum(r[3] is None or r[3]>origin for r in rows)}
            if group=='held':
                b,receipt=baselines(rows,origin,targets,getattr(args,'available_by',None))
                decisions[e['site']]['baseline']=receipt
                for key,v in b.items():
                    if key not in arrays:arrays[key]=np.full((len(targets),len(held)),np.nan)
                    arrays[key][:,j]=v
    db.close();base.save(args.out/'observation-rows.json',raw);base.save(args.out/'observation-decisions.json',decisions)
    if getattr(args,'native_forecast',None):
        with np.load(args.native_forecast) as native:bt,bv=native['times'],native['values']
        bqa=json.loads(args.native_forecast.with_suffix('.json').read_text())
        primary_receipts=bqa['primary_receipts']
        if bqa['capture_completed']>origin or bqa['latest_input_time']>origin-1800:raise ValueError('prospective native source not available before origin')
    else:
        groups,primary_receipts=boundary.load_primary(args.primary,boundary.sha(args.primary/'manifest.json'))
        # Only native rows within the replay plus a six-hour guard are consulted.
        native_rows={t:r for t,r in groups['E'].items() if origin-21600<=t<=end+900}
        bt,bv,bqa=boundary.prepare(native_rows,900,'gap-aware')
    relevant_fills=[r for r in bqa['filled_slots'] if origin<r['utc']<=end]
    if any(r['age_s']>21600 or r['method']=='backfill_first' for r in relevant_fills):raise ValueError('native boundary exceeds fixed6h staleness gate')
    base.save(args.out/'native-boundary-QA.json',bqa)
    base.save(args.out/'native-primary-receipts.json',primary_receipts)
    _,_,before,warmup=qd.run(water,source,g,first,branch,[],start=initial)
    _,_,free_origin,_=qd.run(water,source,g,branch,issue,[],start=snapshot(before))
    original_hash=exp.state_digest(before);wh=base.water_hashes(water,exp)
    node=g.node_ids.index(361);solver_times=g.t0+np.arange(last+1)*g.dt
    # Preserve the complete pre-origin boundary; overwrite only declared future records.
    native_values=np.asarray(source.boundary[node]).copy()
    native_values[issue+1:]=boundary.held_on_steps(bt,bv,solver_times[issue+1:])
    native_source=boundary.replace_after_origin(source,node,native_values,issue)
    receipts={}
    for name in plan['retrospective']['branches']:
        analysis_check={};analysis_log=[];src=native_source if name=='native_cadence' else source
        if name=='once_initialized':
            analysis=Assimilation(g.net,given,analysis_obs,[issue],window,cfg['length_m'],cfg['error_ratio'],cfg['space'],cfg['min_share'],np.log(cfg['max_factor']),base=cfg['base'])
            _,_,state,analysis_check=qd.run(water,source,g,branch,issue,[],start=snapshot(before),assimilate=analysis)
            analysis_log=analysis.log
            base.gate(analysis_check,state,np.array([]))
        else:state=snapshot(free_origin)
        initial_mass=state.mass();initial_hash=exp.state_digest(state)
        print('branch '+name,flush=True)
        records,values,final,check=qd.run(water,src,g,issue,last,held,start=state,every=every)
        residual=base.gate(check,final,values)
        if not np.array_equal(g.t0+records*g.dt,targets):raise ValueError('target support mismatch')
        arrays[name]=values
        receipts[name]={'origin_state_sha256':initial_hash,'final_state_sha256':exp.state_digest(final),'origin_inventory_difference_from_free':initial_mass-free_origin.mass(),'check':check,'normalized_residual':residual,'analysis':analysis_log,'analysis_window_check':analysis_check,'boundary_sha256':exp.array_digest(src.boundary[node])}
    if base.water_hashes(water,exp)!=wh or exp.state_digest(before)!=original_hash:raise ValueError('shared inputs changed')
    arrays.update(times=targets,observed=observed[records],station_sites=np.asarray(sites),station_names=np.asarray([p[0] for p in held]),native_boundary_times=bt,native_boundary_values=bv)
    np.savez_compressed(args.out/'retrospective.npz',**arrays)
    result,mask=score(targets,arrays['observed'],{k:arrays[k] for k in [*plan['retrospective']['branches'],*('persistence','previous_24h_repeat','preceding_25h_mean')]},sites,origin,min(end,getattr(args,'available_by',end)))
    np.savez_compressed(args.out/'support.npz',common=mask)
    base.save(args.out/'scores.json',result)
    base.save(args.out/'retrospective-receipt.json',{'origin':origin,'end':end,'classification':plan['retrospective']['classification'],'selected_event':selection,'trace_sha256':base.sha(args.out/'retrospective.npz'),'source_declaration_sha256':base.sha(args.out/'declaration.json'),'branches':receipts,'water_sha256':wh,'given_points':given,'held_points':held,'given_entries':ge,'held_entries':he,'given_missing':missing,'preparation':prep,'warmup':warmup,'cpu_s':time.process_time()-cpu,'wall_s':time.monotonic()-wall,'storm_panel':'not_a_storm_event; separate prospective storm cohort pending; previously exposed November storm not silently reused'})

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frozen',type=Path,required=True);p.add_argument('--primary',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--prepare-only',action='store_true');args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True);plan=json.loads((HERE/'plan.json').read_text())
    paths=[p for p in args.frozen.rglob('*') if p.is_file()]+[p for p in args.primary.iterdir() if p.is_file()]
    paths += list((CODE/'python').rglob('*.py'))+list((HERE.parent/'assimilation').glob('*.py'))+list(HERE.glob('*.py'))+[HERE/'plan.json',HERE.parent/'salinity_operator/run.py',HERE.parent/'salinity_attribution/run.py',HERE.parent/'martinez_filtering/boundary.py']
    import fdmr_py
    paths+=list(Path(fdmr_py.__file__).parent.glob('*.so'))
    declaration={'plan':plan,'files':{str(p):base.sha(p) for p in sorted(set(paths))},'created_at':int(time.time()),'python':sys.version,'numpy':np.__version__}
    path=args.out/'declaration.json'
    if path.exists():
        old=json.loads(path.read_text())
        if old['files']!=declaration['files']:raise ValueError('frozen sources changed')
    else:base.save(path,declaration)
    selection=select(args,plan);base.save(args.out/'selection.json',selection)
    print(json.dumps(selection),flush=True)
    if not args.prepare_only:execute(args,plan,selection)

if __name__=='__main__':main()
