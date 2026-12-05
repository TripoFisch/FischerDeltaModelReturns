"""Audit fixed measured river ledgers without fitting a missing-flow correction."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import UTC, datetime
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[name]=mod
    spec.loader.exec_module(mod)
    return mod


attribution=load('measurement_attribution',HERE.parent/'river_budget_attribution/run.py')
bypass=attribution.bypass
sha=attribution.base.sha
CFS=0.028316846592


def digest(value):
    return hashlib.sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()


def rows_from_cache(folder,manifest):
    rows={}
    for receipt in manifest:
        if 'error' in receipt:
            continue
        path=folder/receipt['path']
        if sha(path)!=receipt['sha256']:
            raise ValueError('Source bytes changed: '+str(path))
        if not receipt['path'].endswith('.json'):
            continue
        raw=json.loads(path.read_bytes())
        rows.setdefault(receipt.get('logical_name',''),[]).extend(
            f['properties'] for f in raw.get('features',[]))
    return rows


def integrated(series,intervals,shift=0):
    return model.integrate(series.times,series.values,series.max_gap_s,intervals,shift)


def totals(rows):
    if any(r['signed_m3'] is None for r in rows):
        raise ValueError('Unsupported interval cannot become zero')
    return {key:math.fsum(r[key] for r in rows) for key in ('signed_m3','absolute_m3')}


def clock_report(series,all_rows,intervals,coefficients,site,shifts):
    variants={str(s):integrated(series[site],intervals,s) for s in shifts}
    common=[i for i in range(len(intervals)) if all(rows[i]['signed_m3'] is not None for rows in variants.values())]
    selected=[intervals[i] for i in common]
    seconds=sum(b-a for a,b in selected)
    fixed=sum(coefficients[k]*math.fsum(rows[i]['signed_m3'] for i in common)
              for k,rows in all_rows.items() if k!=site)
    cases={}
    for shift,rows in variants.items():
        residual=fixed+coefficients[site]*math.fsum(rows[i]['signed_m3'] for i in common)
        full=all(r['signed_m3'] is not None for r in rows)
        cases[shift]={'old_mask_fully_supported':full,
            'old_mask_source_volume_m3':totals(rows)['signed_m3'] if full else None,
            'common_residual_m3':residual if seconds else None,
            'common_mean_residual_m3s':residual/seconds if seconds else None}
    zero=cases['0']['common_residual_m3']
    for row in cases.values():
        row['common_change_from_zero_shift_m3']=row['common_residual_m3']-zero if seconds else None
    return {'source':site,'covered_intervals_utc_seconds':selected,'mask_sha256':digest(selected),
            'common_hours':seconds/3600,'original_hours':sum(b-a for a,b in intervals)/3600,
            'cases':cases,'meaning':'Timestamp sensitivity, not fitted travel lag or corrected budget.'}


def visits_report(rows,site,period_series):
    records=rows.get('field-measurements:'+site,[])
    channels=rows.get('channel-measurements:'+site,[])
    discharges=[r for r in records if r.get('parameter_code')=='00060']
    counts=model.discharge_identity_counts(discharges)
    result=[]
    for row in sorted(discharges,key=lambda r:r.get('time','')):
        record={'field_record':row,'channel_records_same_visit':[c for c in channels if c.get('field_visit_id')==row.get('field_visit_id')],
                'channel_records_same_visit_and_time':[c for c in channels if c.get('field_visit_id')==row.get('field_visit_id') and c.get('time')==row.get('time')],
                'stage_records_same_visit':[r for r in records if r.get('parameter_code')=='00065' and r.get('field_visit_id')==row.get('field_visit_id')],
                'field_stage_pair_status':'No independently established field-to-continuous datum tie; stage records retained without an absolute-level comparison.'}
        reason=model.visit_gate(row,site)
        if not reason and counts[row['field_visit_id'],row['time']]!=1:
            reason='multiple_discharge_measurements_same_visit_and_time_no_unique_pair'
        if not reason:
            try:
                parsed=datetime.fromisoformat(row['time'].replace('Z','+00:00'))
                if parsed.tzinfo is None:
                    raise ValueError('No explicit timezone')
                stamp=parsed.timestamp()
                if not row.get('time_of_day') or parsed.date().isoformat()!=f"{row['year']:04d}-{row['month']:02d}-{row['day']:02d}":
                    raise ValueError('Inconsistent explicit field date')
            except (ValueError,KeyError,TypeError):
                reason='unsupported_or_inconsistent_field_clock'
        paired=[]
        if not reason:
            for period,sources in period_series.items():
                if site not in sources:
                    continue
                series=sources[site]
                value=model.sampled(list(series.times),list(series.values),stamp,series.max_gap_s)
                if math.isfinite(value):
                    measured=float(row['value'])*CFS
                    paired.append({'period':period,'field_m3s':measured,'continuous_m3s':value,
                        'continuous_minus_field_m3s':value-measured,
                        'relative_continuous_minus_field':(value-measured)/abs(measured) if measured else None})
        if not reason and len(paired)!=1:
            reason='no_unique_existing_continuous_support'
        record.update(status=reason or 'paired_rating_corroboration',paired=paired,
            independence='Field visits may calibrate this continuous rating; not independent withheld truth. Visit duration is unavailable; instantaneous comparison is diagnostic.')
        result.append(record)
    return {'discharge_visits':result,'quality_counts':dict(Counter(r.get('measurement_rated') or 'unspecified' for r in discharges)),
        'record_count':len(records),'channel_record_count':len(channels)}


def stage_offsets(stage_folder,prior_storage,windows):
    data_path=stage_folder/'data.json'
    if sha(data_path)!=prior_storage['input_sha256']['data.json']:
        raise ValueError('Prior stage cache changed')
    data=json.loads(data_path.read_text())
    values={}
    for receipt in data['stage_manifest']:
        path=stage_folder/'stage'/receipt['path']
        if sha(path)!=receipt['sha256']:
            raise ValueError('Prior stage source changed')
        for feature in json.loads(path.read_text())['features']:
            r=feature['properties']
            if r.get('parameter_code') not in ('00065','63160') or r.get('qualifier') not in (None,'') or r.get('unit_of_measure')!='ft':
                continue
            try:
                value=float(r['value']);t=bypass.epoch(r['time'])
            except (ValueError,TypeError):
                continue
            if not math.isfinite(value):
                continue
            key=(r['monitoring_location_id'].removeprefix('USGS-'),r['parameter_code'],t)
            if key in values and values[key]!=value:
                raise ValueError('Conflicting stage records')
            values[key]=value
    out={}
    for name,window in windows.items():
        intervals=window['covered_intervals_utc_seconds']
        endpoints=sorted({t for pair in intervals for t in pair})
        out[name]={}
        for site in ('11390500','11425500'):
            differences=[values[(site,'63160',t)]-values[(site,'00065',t)] for t in endpoints
                         if (site,'63160',t) in values and (site,'00065',t) in values]
            out[name][site]={'paired_endpoints':len(differences),'requested_endpoints':len(endpoints),
                'offset_range_ft':[min(differences),max(differences)] if differences else None,
                'constant_offset_spread_ft':max(differences)-min(differences) if differences else None,
                'meaning':'Same-sensor datum consistency check; constant offsets cancel temporal changes, not independent water-level truth.'}
    return out


def run(april,bypass_folder,attribution_folder,prior_path,field_folder,stage_folder,output):
    april,bypass_folder,attribution_folder,prior_path,field_folder,stage_folder,output=map(Path,
        (april,bypass_folder,attribution_folder,prior_path,field_folder,stage_folder,output))
    if output.exists():
        raise FileExistsError('Preserve earlier experiment outputs')
    plan_path=HERE/'plan.json';plan=json.loads(plan_path.read_text())
    if sha(prior_path)!=plan['prior_attribution_results_sha256']:
        raise ValueError('Original attribution result changed')
    if json.loads((field_folder/'declaration.json').read_text())['plan_sha256']!=sha(plan_path):
        raise ValueError('Plan changed after field retrieval')
    prior=json.loads(prior_path.read_text())
    original,_,april_hashes=bypass.original_april(april)
    raw,old_manifest=bypass.load_raw(bypass_folder)
    extra_raw,extra_manifest=bypass.load_raw(attribution_folder)
    if old_manifest!=prior['prior_bypass_manifest'] or extra_manifest!=prior['new_observation_manifest']:
        raise ValueError('Original source manifests changed')
    manifest=json.loads((field_folder/'manifest.json').read_text())
    field_rows=rows_from_cache(field_folder,manifest)
    periods={'april':dict(original)}
    periods['november'],_=attribution.causal.raw_period(raw,'november',bypass.epoch('2026-11-13T08:00:00Z'),bypass.epoch('2026-12-04T08:00:00Z'))
    # Colusa is a contextual field-measurement comparison, never a new budget term.
    flags=attribution.base.qualifiers([april/'discharge.csv',april/'bear/discharge.csv'])
    try:
        periods['april']['11389500'],_=attribution.base.read_series(april/'observations.sqlite','usgs','11389500',flags)
    except ValueError as exc:
        if not str(exc).startswith('Missing source '):
            raise
    for period,sources in periods.items():
        start,end=(bypass.epoch(day+'T08:00:00Z') for day in prior['plan']['fetch_periods_cdec_pst'][period])
        for site in ('CDR','RCS','FWB'):
            sources[site],_=bypass.source_series(raw[period+':'+site],'cdec',site,start,end)
        sources['BSL'],_=bypass.source_series(extra_raw[period+':BSL:20'],'cdec','BSL',start,end)
    output.mkdir(parents=True)
    code={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),HERE/'model.py',HERE/'fetch.py',HERE/'plan.json']}
    (output/'declaration.json').write_text(json.dumps({'before_analysis_utc':datetime.now(UTC).isoformat(),
        'plan_sha256':sha(plan_path),'prior_results_sha256':sha(prior_path),
        'field_manifest_sha256':sha(field_folder/'manifest.json'),'code_sha256':code},indent=2)+'\n')
    windows={}
    for name in plan['windows']:
        old=prior['windows'][name]['budget']['all_cases_matched_to_bsl']['sutter_upstream_boundary']
        intervals=old['covered_intervals_utc_seconds']
        sources=periods['november' if name.startswith('november') else 'april']
        all_rows={k:integrated(sources[k],intervals) for k in plan['upper_coefficients']}
        sums={k:totals(v) for k,v in all_rows.items()}
        for key,value in sums.items():
            if not math.isclose(value['signed_m3'],old['boundary_volume_covered_m3'][key],rel_tol=1e-11,abs_tol=1e-5):
                raise ValueError('Exact original volume mismatch: '+name+':'+key)
        signed={k:v['signed_m3'] for k,v in sums.items()}
        absolute={k:v['absolute_m3'] for k,v in sums.items()}
        error=model.error_envelopes(signed,absolute,plan['upper_coefficients'],plan['fractional_error_cases'])
        if not math.isclose(error['residual_m3'],old['changed_residual_m3']['wilkins_verona'],rel_tol=1e-11,abs_tol=1e-5):
            raise ValueError('Original residual mismatch')
        windows[name]={'covered_hours':old['covered_hours'],'window_hours':old['window_hours'],
            'covered_intervals_utc_seconds':intervals,'mask_sha256':digest(intervals),
            'signed_boundary_volume_m3':signed,'absolute_boundary_volume_m3':absolute,
            'sensitivity':error,'clock':{site:clock_report(sources,all_rows,intervals,
            plan['upper_coefficients'],site,plan['clock_shift_seconds']) for site in plan['clock_sites']}}
    result={'schema':1,'plan':plan,'plan_sha256':sha(plan_path),'code_sha256':code,
        'prior_results_sha256':sha(prior_path),'april_source_sha256':april_hashes,
        'field_manifest':manifest,'windows':windows,
        'field_visits':{site:visits_report(field_rows,site,periods) for site in plan['measurement_sites']},
        'datum_offsets':stage_offsets(stage_folder,json.loads((HERE.parent/'river_storage/results/20261204-storage.json').read_text()),windows),
        'timing_verdict':'No independent timing outcome: reused ledgers and rating visits do not repair the earlier strict upper timing failure.',
        'classification':'Measurement corroboration and deterministic sensitivity; no fitted correction or production change.'}
    if any(sha(ROOT/p)!=v for p,v in code.items()):
        raise ValueError('Source changed during analysis')
    (output/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'windows':len(windows),'output':str(output),'result_sha256':sha(output/'results.json')}))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('april','bypass_folder','attribution_folder','prior_path','field_folder','stage_folder','output'):
        parser.add_argument(name,type=Path)
    run(**vars(parser.parse_args()))
