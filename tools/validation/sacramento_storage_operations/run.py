"""Measure unchanged mainstem storage and test managed-source availability."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import model
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


storage = load('sacramento_operations_storage', HERE.parent/'river_storage/model.py')


def load_stages(folder, expected_hash):
    if sha(folder/'data.json') != expected_hash:
        raise ValueError('Original stage preparation changed')
    data = json.loads((folder/'data.json').read_text())
    rows = {}
    for receipt in data['stage_manifest']:
        path = folder/'stage'/receipt['path']
        if sha(path) != receipt['sha256']:
            raise ValueError('Original stage bytes changed')
        for feature in json.loads(path.read_text())['features']:
            r = feature['properties']
            rows.setdefault((r['monitoring_location_id'].removeprefix('USGS-'),r['parameter_code']), []).append(r)
    return rows, data['stage_manifest']


def storage_result(intervals, stages, widths, lengths, old_budget):
    covered, _, sampled = storage.shared_intervals(intervals, {}, stages)
    original_seconds = sum(b-a for a,b in intervals)
    seconds = float(np.diff(covered, axis=1).sum())
    report = {'original_hours': original_seconds/3600, 'stage_supported_hours': seconds/3600,
              'original_mask_retained': abs(seconds-original_seconds)<1e-6,
              'cases': {}, 'covered_intervals_utc_seconds': covered.tolist()}
    if not report['original_mask_retained']:
        report['status'] = 'missing_stage_on_original_mask_no_storage_claim'
        return report
    dh = {k: np.diff(v,axis=1).ravel() for k,v in sampled.items()}
    report['stage_change_m'] = {k: {'signed_sum':float(v.sum()), 'absolute_sum':float(abs(v).sum())} for k,v in dh.items()}
    residual = old_budget['changed_residual_m3']
    for name, widths_case in {'zero_storage':None,**widths}.items():
        changes = {reach: float(storage.tangent_storage(lengths[reach],widths_case[storage.SITES[i]],
            widths_case[storage.SITES[i+1]],dh[storage.SITES[i]],dh[storage.SITES[i+1]]).sum())
            if widths_case else 0. for i,reach in enumerate(storage.REACHES)}
        changes['wilkins_freeport'] = changes['wilkins_verona']+changes['verona_freeport']
        corrected = {reach: residual[reach]-value for reach,value in changes.items()}
        report['cases'][name] = {'storage_change_m3':changes, 'unresolved_residual_m3':corrected,
            'unresolved_mean_m3s':{k:v/seconds for k,v in corrected.items()},
            'absolute_mean_residual_reduction_m3s':{k:(abs(residual[k])-abs(v))/seconds for k,v in corrected.items()},
            'exterior_cancellation_error_m3':corrected['wilkins_verona']+corrected['verona_freeport']-corrected['wilkins_freeport']}
        if abs(report['cases'][name]['exterior_cancellation_error_m3']) > 1e-5:
            raise ValueError('Adjacent-reach accounting failed')
    report['status'] = 'tangent_mainstem_only_unresolved_lateral_storage'
    return report


def run(prior_path, stage_folder, canal_folder, output):
    prior_path,stage_folder,canal_folder,output = map(Path,(prior_path,stage_folder,canal_folder,output))
    if output.exists():
        raise FileExistsError('Preserve previous output; choose a fresh directory')
    plan_path = HERE/'plan.json'
    plan = json.loads(plan_path.read_text())
    freeze = json.loads((HERE/'freeze.json').read_text())
    old_storage_path = HERE.parent/'river_storage/results/20261204-storage.json'
    if (sha(plan_path) != freeze['plan_sha256'] or sha(prior_path) != plan['prior_attribution_sha256']
            or sha(old_storage_path) != plan['prior_storage_sha256']):
        raise ValueError('Frozen plan or prior result changed')
    if json.loads((canal_folder/'declaration.json').read_text())['plan_sha256'] != sha(plan_path):
        raise ValueError('Source acquisition used a different plan')
    prior = json.loads(prior_path.read_text())
    old_storage = json.loads(old_storage_path.read_text())
    rows,stage_manifest = load_stages(stage_folder,old_storage['input_sha256']['data.json'])
    manifest = json.loads((canal_folder/'manifest.json').read_text())
    raw = {}
    for receipt in manifest:
        if 'error' in receipt:
            continue
        path = canal_folder/receipt['path']
        if sha(path) != receipt['sha256']:
            raise ValueError('Managed-source bytes changed')
        if path.suffix == '.json':
            name = receipt['logical_name']
            if name in raw:
                raise ValueError('Ambiguous managed-source response')
            raw[name] = json.loads(path.read_text())
    widths = {case: {site: old_storage['widths'][site]['fixed_widths_m'][case] for site in storage.SITES}
              for case in plan['storage_cases'] if case != 'zero_storage'}
    output.mkdir(parents=True)
    code = {str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'model.py',HERE/'fetch.py',
            HERE/'plan.json',HERE.parent/'river_storage/model.py',HERE.parent/'river_budget/ledger.py')}
    declaration = {'analysis_started_utc':datetime.now(UTC).isoformat(),'freeze':freeze,'code_sha256':code,
        'canal_manifest_sha256':sha(canal_folder/'manifest.json'),'prior_results_sha256':sha(prior_path)}
    (output/'declaration.json').write_text(json.dumps(declaration,indent=2)+'\n')
    windows = {}
    for name in plan['windows']:
        period = 'november' if name.startswith('november') else 'april'
        old = prior['windows'][name]['budget']['all_cases_matched_to_bsl']['sutter_upstream_boundary']
        intervals = old['covered_intervals_utc_seconds']
        start,end = map(storage.bypass.epoch,prior['plan']['windows_utc'][name])
        stages,quality = {},{}
        for site,source in old_storage['plan']['stage_sources'].items():
            stages[site],quality[site] = storage.stage_series(rows[site,source['parameter_code']],site,source,start,end)
        measured = storage_result(intervals,stages,widths,old_storage['lengths_m'],old)
        old_name = 'independent_november' if name == 'november_full' else name
        parity = None
        if old_name in old_storage['windows']:
            reference = old_storage['windows'][old_name]
            if reference['covered_intervals_utc_seconds'] != intervals:
                raise ValueError('Historical storage reference used a different mask')
            if not measured['original_mask_retained']:
                raise ValueError('Previously supported storage mask no longer supported')
            errors = [abs(measured['cases'][case]['storage_change_m3'][reach]-reference['cases'][case]['storage_change_m3'][reach])
                      for case in plan['storage_cases'] for reach in ('wilkins_verona','verona_freeport','wilkins_freeport')]
            parity = max(errors)
            if parity > 1e-5:
                raise ValueError('Old storage calculation no longer reproduces')
        daily,source_quality = {},{}
        for station in plan['canals']:
            daily[station],source_quality[station] = model.daily_series(raw.get(period+':'+station,[]),station)
        windows[name] = {'bounds_utc':prior['plan']['windows_utc'][name], 'covered_hours':old['covered_hours'],
            'original_mask_sha256':hashlib.sha256(json.dumps(intervals,separators=(',',':')).encode()).hexdigest(),
            'bslexpanded_residual_m3':old['changed_residual_m3'], 'storage':measured,
            'prior_storage_parity_max_abs_m3':parity,'stage_quality':quality,'canal_quality':source_quality,
            'canal_exact_mask':model.capacity(daily,intervals,plan['source_day_shift_cases']),
            'canal_nominal_window':model.capacity(daily,[[start,end]],plan['source_day_shift_cases']),
            'canal_antecedents':{str(days):model.capacity(daily,[[start-days*86400,start]],plan['source_day_shift_cases'])
                                for days in plan['antecedent_days']}}
    result = {'schema':1,'plan':plan,'declaration':declaration,'stage_manifest':stage_manifest,
        'canal_manifest':manifest,'windows':windows,'lengths_m':old_storage['lengths_m'],'widths_m':widths,
        'sutter_absolute_storage_gate':'failed_no_verified_stage_datum_and_connected_hypsometry',
        'unknown_new_return_not_inserted':True,'production_changes':False,
        'classification':'Measured-stage sensitivity plus source-availability audit; no measured managed outlet inflow or forecast skill'}
    if any(sha(ROOT/path)!=value for path,value in code.items()):
        raise ValueError('Code changed during run')
    (output/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({name:{'hours':w['covered_hours'],'storage_status':w['storage']['status'],
        'upper_median_m3s':w['storage']['cases'].get('width_median',{}).get('unresolved_mean_m3s',{}).get('wilkins_verona'),
        'canal_support':w['canal_exact_mask']['all_clock_cases_supported']} for name,w in windows.items()},indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('prior_path','stage_folder','canal_folder','output'):
        parser.add_argument(argument,type=Path)
    run(**vars(parser.parse_args()))
