"""Post-result, non-fitted constraints on the remaining observed budget gap.

Combines already frozen mainstem storage only on identical intervals. The
Tisdale energy envelope is conditional design hydraulics, not observed flow.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('river_attribution_diagnostic_runner', HERE / 'run.py')
runner = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = runner
spec.loader.exec_module(runner)
base, bypass, load_module, stage_series = runner.base, runner.bypass, runner.load_module, runner.stage_series

storage = load_module('attribution_storage_diagnostics', HERE.parent / 'river_storage/model.py')
G = 9.80665
CFS = .028316846592


def open_notch_envelope(total_head_m, width_m):
    """Maximum rectangular open-channel Q at fixed available specific energy.

    E = y + Q^2/(2*g*b^2*y^2), maximized over depth at y=2E/3.
    Zero losses, full opening, no tailwater or downstream sill restriction.
    Head includes approach velocity energy; river surface stage is not head.
    """
    if not np.isfinite([total_head_m, width_m]).all() or width_m <= 0:
        raise ValueError('Finite head and positive finite width required')
    return float(width_m * np.sqrt(G) * (2*max(total_head_m, 0.)/3)**1.5)


def required_notch_head(flow_m3s, width_m):
    if not np.isfinite([flow_m3s, width_m]).all() or flow_m3s < 0 or width_m <= 0:
        raise ValueError('Nonnegative finite flow and positive finite width required')
    return float(1.5*(flow_m3s/(width_m*np.sqrt(G)))**(2/3))


def combine_storage(attributed, prior_storage):
    """Never subtract storage integrated on a different observation mask."""
    row = attributed['budget']['all_cases_matched_to_bsl']['sutter_upstream_boundary']
    old = attributed['budget']['all_cases_matched_to_bsl']['colusa_big_notch']
    if (row['covered_intervals_utc_seconds'] != prior_storage['covered_intervals_utc_seconds']
            or row['covered_hours'] != prior_storage['covered_hours']):
        raise ValueError('Identical storage and flux interval masks required')
    for reach, v in old['changed_residual_m3'].items():
        if not np.isclose(v, prior_storage['flux_residual_before_storage_m3']['expanded'][reach], rtol=1e-12, atol=1e-6):
            raise ValueError('Prior expanded boundary volumes differ')
    if set(prior_storage['cases']) != {'zero_storage', 'width_p10', 'width_median', 'width_p90'}:
        raise ValueError('Preserve every original width case')
    seconds = row['covered_hours']*3600
    return {name: {'storage_mean_m3s': case['storage_mean_m3s'],
        'unresolved_mean_m3s': {reach: (v-case['storage_change_m3'][reach])/seconds
            for reach,v in row['changed_residual_m3'].items()},
        'meaning': 'Mainstem tangent storage only, original fixed gauge-width assumptions; excludes Sutter and other lateral storage.'}
        for name,case in prior_storage['cases'].items()}


def matched_stages(intervals, series):
    """Point-stage changes on exactly the flow mask, or explicitly missing.

    Refine each interval at all native stage knots, rejecting invalid interior
    knots instead of allowing two valid endpoints to bridge missing data.
    No effective area is inferred from these changes.
    """
    out = {}
    expected = float(np.diff(np.asarray(intervals), axis=1).sum()/3600)
    for name, s in series.items():
        covered, _, values = storage.shared_intervals(intervals, {}, {name:s})
        hours = float(np.diff(covered, axis=1).sum()/3600)
        exact = np.isclose(hours, expected, rtol=0, atol=1e-10)
        delta = np.diff(values[name], axis=1).ravel() if hours else np.array([])
        out[name] = {'covered_hours':hours, 'ledger_hours':expected,
            'complete_ledger_support':bool(exact),
            'signed_stage_change_on_ledger_mask_m':float(delta.sum()) if exact else None,
            'signed_stage_change_on_available_subset_m':float(delta.sum()) if len(delta) else None,
            'meaning':'Point-stage change only; no level-pool storage or residual-derived area.'}
    return out


def run(attribution, observations, prior_storage, output):
    attribution, observations, prior_storage, output = map(Path, (attribution, observations, prior_storage, output))
    if output.exists():
        raise FileExistsError('Keep diagnostics; choose a new output')
    data, old = json.loads(attribution.read_text()), json.loads(prior_storage.read_text())
    if base.sha(attribution) != '1e9c66a1adfd2a7d6f8c22e9d27eb3c5f34a847be23dc24d90a2f3c1f1ac8855':
        raise ValueError('Use the frozen observed attribution result')
    if base.sha(prior_storage) != '5a52a7d3453e980d9b20633b38b9fc2edac95312b1f2f2286c2410e84e9bff05':
        raise ValueError('Use the frozen prior mainstem storage result')
    raw, manifest = bypass.load_raw(observations)
    if manifest != data['new_observation_manifest']:
        raise ValueError('Stage observation manifest differs')
    windows = {}
    for name, event in data['windows'].items():
        b = event['budget']['all_cases_matched_to_bsl']['sutter_upstream_boundary']
        period = 'november' if name.startswith('november') else 'april'
        series = {site:stage_series(raw[period+':'+site+':1'],site,b['start'],b['end'])[0]
                  for site in ('BSL','TIS','LNB','SB1','SB2','SB3')}
        old_name = 'independent_november' if name=='november_full' else name
        windows[name] = {'matched_point_stage_changes':matched_stages(b['covered_intervals_utc_seconds'],series),
            'combined_mainstem_storage':combine_storage(event,old['windows'][old_name]) if old_name in old['windows'] else None}
    deficit = -data['windows']['november_transfer']['budget']['all_cases_matched_to_bsl']['sutter_upstream_boundary']['changed_mean_residual_m3s']['wilkins_verona']
    width = 33*.3048
    out = {'schema':1,'classification':'Post-result physical constraints, not independent validation or parameter fitting',
        'attribution_sha256':base.sha(attribution),'prior_storage_sha256':base.sha(prior_storage),
        'code_sha256':base.sha(__file__),'windows':windows,
        'tisdale_conditional_envelope':{
            'design_reference':'https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Flood-Management/Flood-Projects/Tisdale-Weir/Tisdale-Weir-DEIR-App-C_TUFLOW-CEQA-Impacts-Analysis_508.pdf#page=52',
            'width_ft':33,'invert_ft_NAVD88':33,
            'total_energy_elevation_NAVD88_ft_to_max_open_notch_m3s':{str(e):open_notch_envelope((e-33)*.3048,width)for e in (33,34,35,36,37,38,39,40,41,42,43,44.1)},
            'remaining_november_transfer_deficit_m3s':deficit,
            'minimum_total_energy_elevation_NAVD88_ft_for_that_flow':33+required_notch_head(deficit,width)/.3048,
            'limitations':['Later design geometry, not certified as-built dimensions. Earlier engineering alternatives used34ft invert.',
                'Energy head includes velocity; do not compare directly to stage without approach velocity/datum evidence.',
                'Lossless full-width open notch only. Gate closure, losses and submergence reduce flow; overtopping outside the notch is excluded.',
                'Approximately37ft NAVD88 downstream hinge controls eastward throughflow; a connected fish basin below that level can drain back toward the river.',
                'No valid November TIS stage, gate history or contemporary rating. Envelope is not observed discharge or a budget term.']},
        'karnak_nominal_capacity_check':{'source':'https://ceqanet.lci.ca.gov/2026060908/3',
            'pp1_cfs':1200,'pp3_cfs':700,'pp2':'not utilized',
            'combined_nominal_m3s':1900*CFS,'remaining_deficit_minus_nominal_m3s':deficit-1900*CFS,
            'meaning':'Approximate published capacities, not guaranteed hydraulic maxima or actual2026 pumping. Continuous simultaneous nameplate operation cannot be assumed; no source term is added.'},
        'natomas_cross_canal_scale_check':{
            'source':'https://www.placer.ca.gov/DocumentCenter/View/1253/Cross-Canal-Watershed-Flood-Control-Plan-Volume1-Archived-PDF?bidId=',
            'historical_watershed_area_square_miles':292,
            'equivalent_runoff_depth_mm_if_entire_covered_deficit_came_from_this_basin':deficit*246*3600/(292*1609.344**2)*1000,
            'meaning':'Post-result magnitude only, on246covered hours, not a runoff estimate or rainfall bound. Whole catchment area is historical; current rainfall, antecedent storage, imported water and channel exchange are not established.'}}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('attribution','observations','prior_storage','output'):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    run(a.attribution,a.observations,a.prior_storage,a.output)
