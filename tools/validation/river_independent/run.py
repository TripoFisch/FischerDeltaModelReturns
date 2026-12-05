"""Score an already frozen independent selection; never choose dates by model skill."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from dataclasses import asdict

import numpy as np
from common import HERE, ROOT, causal, epoch, sha, sources

DAY = 86400


def godin(times, values):
    """Retrospective hourly24/24/25 filter, with no imputation across any gap.

    Hourly values are exact native knots. The71-hour symmetric kernel uses35
    future hours for a diagnostic timestamp, never for prediction initialization.
    """
    t, q = np.asarray(times, float), np.asarray(values, float)
    if len(t) < 2 or q.shape != t.shape or not np.all(np.diff(t) == 900):
        raise ValueError('Regular quarter-hour values required')
    # A missing native knot cannot disappear merely because it was between
    # hourly samples. Require every native knot since the preceding hour.
    indices = np.arange(0, len(t), 4)
    complete = np.array([np.isfinite(q[max(0,i-3):i+1]).all() for i in indices])
    t, q = t[indices], q[indices].copy()
    q[~complete] = np.nan
    kernel = np.convolve(np.convolve(np.ones(24)/24, np.ones(24)/24), np.ones(25)/25)
    if len(q) < len(kernel):
        return np.array([]), np.array([])
    filtered = np.convolve(np.nan_to_num(q), kernel, mode='valid')
    finite = np.convolve(np.isfinite(q).astype(int), np.ones(len(kernel), dtype=int), mode='valid') == len(kernel)
    filtered[~finite] = np.nan
    return t[35:-35], filtered


def alternatives(original, anchor):
    return {'persistence': original['persistence'],
        'old_zero_transit_anchored': original['existing_zero_transit_anchored'],
        'old_central_transit_anchored': original['existing_central_transit_anchored'],
        'old_central_transit_absolute': original['existing_central_transit_anchored'] - anchor,
        'new_translation_anchored': original['upstream_translation_absolute'] + anchor,
        'new_translation_absolute': original['upstream_translation_absolute'],
        'new_storage_anchored': original['upstream_storage_absolute'] + anchor,
        'new_storage_absolute': original['upstream_storage_absolute']}


def scores(times, observed, predictions, origin, end, baseline, step):
    t, obs = np.asarray(times), np.asarray(observed)
    available = (t >= origin) & (t < end) & np.isfinite(obs)
    common = available.copy()
    for q in predictions.values():
        common &= np.isfinite(q)
    tt, yy = t[common], obs[common]
    rows = {}
    for name, q in predictions.items():
        row = causal.base.old.metrics(tt, yy, q[common], baseline, 1.5*step, bounds=(origin, end-step))
        if common.any():
            err, dt = q[common] - yy, np.diff(tt)
            covered = dt <= 1.5*step
            row['signed_volume_error_covered_m3'] = float(np.sum(.5*(err[:-1]+err[1:])*dt*covered))
            threshold = max(20., .1*baseline)
            for kind, values in [('observed', yy), ('predicted', q[common])]:
                if float(np.max(values)) - baseline < threshold:
                    row[kind + '_peak_status'] = 'below_prespecified_prominence'
                    row[kind + '_peak_at'] = None
                    row[kind + '_recession_half_at'] = None
                    row['peak_error_hours'] = row['recession_half_error_hours'] = None
        rows[name] = row
    dt = np.diff(tt)
    return {'available_observation_samples': int(available.sum()), 'common_samples': int(common.sum()),
        'covered_hours': float(dt[dt <= 1.5*step].sum()/3600),
        'common_times_sha256': hashlib.sha256(tt.astype('<f8').tobytes()).hexdigest(),
        'candidate_available_samples': {n: int((available & np.isfinite(q)).sum()) for n,q in predictions.items()},
        'scores': rows}


def winter_geometry(april, plan, primary, transit):
    """Refit both old/new section rules before any winter target observation.

    Later rows may exist in the immutable archive but cannot enter either fit.
    Gridley's historical proxy is retained, not called a new lower-Feather survey.
    """
    from fdmr_plugins.river_routing import channel
    from fdmr_store import ChannelMeasurement
    start, cutoff = epoch(plan['geometry_measurement_start_utc']), epoch(plan['geometry_measurement_cutoff_utc'])
    shapes, counts = {}, {}
    with sqlite3.connect((april/'observations.sqlite').resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as db:
        for site in causal.STATIONS:
            rows = db.execute("SELECT t,flow,area,width,velocity FROM channel_measurements WHERE source='usgs' AND site=? AND t>=? AND t<? ORDER BY t",(site,start,cutoff)).fetchall()
            valid = [r for r in rows if all(v is not None and np.isfinite(v) for v in r) and min(r[1:])>0]
            shape = channel.fit([ChannelMeasurement(*r) for r in valid],since=start)
            if shape is None:
                raise ValueError('No prewinter legacy section fit: '+site)
            shapes[site] = asdict(shape)
            counts[site] = {'used_rows':len(valid),'last_measurement_utc':datetime.fromtimestamp(max(r[0] for r in valid),timezone.utc).isoformat()}
    evidence = json.loads((april/'tributary_measurements.json').read_text())
    trib = {}
    for name, station in evidence['stations'].items():
        rows = [r for r in station['measurements'] if r[0]<cutoff and (name=='gridley_historical' or r[0]>=start)]
        trib[name] = causal.transit.fit_area(rows)
    return primary | {'channel_shapes':shapes}, transit | {'fits':trib}, counts


def apparent_wave_lag(times, upstream, downstream, origin, end, upstream_base, downstream_base):
    mask = (times>=origin)&(times<end)&np.isfinite(upstream)&np.isfinite(downstream)
    t = times[mask]
    result = {'common_hourly_samples':int(mask.sum()),'meaning':'Corresponding whole-window hydrograph peaks, not tagged water or contaminant transit; tributaries can change peak identity.'}
    peaks = []
    for name, q, baseline in [('upstream',upstream,upstream_base),('downstream',downstream,downstream_base)]:
        timing = causal.base.old.event_timing(t,q[mask],baseline,5400,bounds=(origin,end-3600))
        if mask.any() and np.max(q[mask])-baseline<max(20.,.1*baseline):
            timing.update(peak_at=None,peak_status='below_prespecified_prominence',recession_half_at=None)
        result[name] = timing
        peaks.append(timing['peak_at'])
    result['apparent_peak_lag_hours'] = (peaks[1]-peaks[0])/3600 if all(p is not None for p in peaks) else None
    return result


def run(april, observations, selection_path, output, plan_path=HERE/'selection_plan.json'):
    april, observations, selection_path, output = map(Path, (april, observations, selection_path, output))
    if output.exists():
        raise FileExistsError('Use a new result directory')
    plan_path = Path(plan_path)
    plan = json.loads(plan_path.read_text())
    selection = json.loads(selection_path.read_text())
    series, quality, closure = sources(observations,plan_path)
    if selection['source_closure'] != closure:
        raise ValueError('Selected source closure differs from scoring inputs')
    for name, digest in selection['code_sha256'].items():
        if sha(HERE/name) != digest:
            raise ValueError('Selection code changed after dates were frozen')
    oldplan = json.loads((HERE.parent/'river_causal/plan.json').read_text())
    april_series, _, april_hashes = causal.bypass.original_april(april)
    april_means = {n: causal.base.baseline(s, origin=epoch(oldplan['periods']['april']['origin_utc']))
                   for n,s in april_series.items()}
    transit_path = HERE.parent/'river_budget/transit_plan.toml'
    transit = causal.transit.load_plan(transit_path, april,
        {n: april_means[n] for n in ('feather_below_yuba','bear','american')})
    geometry_plan = oldplan | {k:plan[k] for k in ('geometry_measurement_start_utc','geometry_measurement_cutoff_utc') if k in plan}
    fits = causal.historical_fits(april, geometry_plan)
    positions = json.loads((april/'river_geometry.json').read_text())['gauges_m']
    primary_path = HERE.parent/'river_budget/results/primary.json'
    primary = json.loads(primary_path.read_text())
    geometry_receipt = {'mode':'frozen_preApril2026','mainstem_fits':fits}
    if plan.get('geometry_mode')=='prewinter_refit':
        primary,transit,counts = winter_geometry(april,plan,primary,transit)
        geometry_receipt = {'mode':'preJanuary2026_refit','mainstem_fits':fits,'legacy_shape_measurements':counts,
                            'legacy_shapes':primary['channel_shapes'],'tributary_fits':transit['fits']}
    prepared, unavailable = {}, {}
    for stratum in selection['strata']:
        selected = stratum['selected']
        if selected is None:
            unavailable[stratum['stratum']] = 'no_selection_support'
            continue
        try:
            means = {n: causal.base.baseline(s, origin=selected['origin']) for n,s in series.items()}
            old = causal.existing_lags(primary, positions, means)
            pars = {mode: causal.parameters(fits, positions, means, transit['fits'], old, local=mode=='local')
                    for mode in ('through','local')}
        except ValueError as exc:
            unavailable[stratum['stratum']] = 'no_parameter_support: ' + str(exc)
            continue
        prepared[stratum['stratum']] = {'selected': selected, 'means': means, 'parameters': pars,
            'selection_status': stratum['selection_status']}
    code_paths = [HERE/n for n in ('common.py','select_events.py','run.py')]
    code_paths += [HERE.parent/'river_causal'/n for n in ('model.py','run.py')]
    code_paths += [HERE.parent/'river_budget'/n for n in ('run.py','transit.py','ledger.py')]
    code_paths += [HERE.parent/'river_operations'/n for n in ('run.py','bypass.py')]
    code_paths += [ROOT/'python/fdmr_plugins/river_routing'/n for n in ('model.py','causal.py','channel.py')]
    declaration = {'schema':1,'declared_before_scores_utc':datetime.now(timezone.utc).isoformat(),
        'plan':plan, 'source_closure':closure,'selection_sha256':sha(selection_path),'april_source_sha256':april_hashes,
        'historical_primary_sha256':sha(primary_path),'historical_transit_plan_sha256':sha(transit_path),
        'historical_causal_plan_sha256':sha(HERE.parent/'river_causal/plan.json'),
        'geometry_receipt':geometry_receipt,
        'code_sha256':{str(p.relative_to(ROOT)):sha(p) for p in code_paths},'prepared':prepared,'unavailable':unavailable}
    output.mkdir(parents=True)
    (output/'declaration.json').write_text(json.dumps(declaration,indent=2,allow_nan=False)+'\n')
    reports, arrays = {}, {}
    for name, event in prepared.items():
        origin,end = event['selected']['origin'],event['selected']['end']
        grid = np.arange(origin-plan['history_days']*DAY,end+plan['filter_padding_days']*DAY,900,dtype=float)
        predictions,diagnostics = {},{}
        for mode in ('through','local'):
            pred,diagnostics[mode] = causal.model.predict(grid,series,event['means'],event['parameters'][mode],local=mode=='local')
            for target, values in pred.items():
                station = '11425500' if target=='verona' else '11447650'
                inputs = ('11425500','american') if mode=='local' else ('11390500','feather_below_yuba','bear') + (() if target=='verona' else ('american',))
                anchor = event['means'][station]-sum(event['means'][n] for n in inputs)
                predictions[target] = alternatives(values,anchor)
        reports[name] = {'selection_status':event['selection_status'],'origin':origin,'end':end,
                         'targets':{},'exact_storage_budget':diagnostics}
        arrays[name+'_times'] = grid
        for target,pred in predictions.items():
            station = '11425500' if target=='verona' else '11447650'
            observed = causal.model.sample(series[station],grid)
            ft,fo = godin(grid,observed)
            filtered = {n:godin(grid,q)[1] for n,q in pred.items()}
            reports[name]['targets'][target] = {'native':scores(grid,observed,pred,origin,end,event['means'][station],900),
                'godin_hourly_retrospective':scores(ft,fo,filtered,origin,end,event['means'][station],3600)}
            arrays[name+'_'+target+'_observed'] = observed
            arrays.update({name+'_'+target+'_'+n:q for n,q in pred.items()})
            arrays[name+'_'+target+'_godin_times'] = ft
            arrays[name+'_'+target+'_godin_observed'] = fo
            arrays.update({name+'_'+target+'_godin_'+n:q for n,q in filtered.items()})
            if target=='freeport_local':
                ut,uq=godin(grid,causal.model.sample(series['11425500'],grid))
                assert np.array_equal(ut,ft)
                reports[name]['observed_local_wave_timing']=apparent_wave_lag(ft,uq,fo,origin,end,event['means']['11425500'],event['means'][station])
        print(json.dumps({'scored_stratum':name,'origin':origin,'end':end}),flush=True)
    _,_,after = sources(observations,plan_path)
    if after != closure or any(sha(ROOT/p)!=h for p,h in declaration['code_sha256'].items()):
        raise ValueError('Input or model source changed during scoring')
    np.savez_compressed(output/'trajectories.npz',**arrays)
    result = {'schema':1,'selection_sha256':sha(selection_path),'declaration_sha256':sha(output/'declaration.json'),
        'trajectories_sha256':sha(output/'trajectories.npz'),'source_quality':quality,'unavailable':unavailable,'events':reports,
        'limitations':['Conditional observed-boundary hindcasts, not as-issued forecasts; downloaded observations may be revised.',
            'Primary Verona-Freeport selection uses upstream pulses. Secondary through-Verona is selected using its target hydrograph and is not an independently selected upper-route timing test.',
            'Godin timing is retrospective with35hours of later support, not forecast availability. Compound tributary hydrograph peaks are not tagged-particle transit.',
            'Historical geometry and missing lateral/operation terms remain unchanged. Anchored cases add a pre-origin constant diagnostic offset; only the absolute storage chain has the stated conservative hydraulic accounting.',
            'Independent from April/November river comparisons, not guaranteed unseen during all historical development; no coefficient tuning or production promotion.']}
    (output/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('april','observations','selection','output'):p.add_argument(name,type=Path)
    p.add_argument('--plan',type=Path,default=HERE/'selection_plan.json')
    a=p.parse_args()
    run(a.april,a.observations,a.selection,a.output,a.plan)
