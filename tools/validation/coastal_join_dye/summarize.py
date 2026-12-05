"""Reproduce support-aware baseline summaries from retained hourly/tag ledgers."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import statistics


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(root):
    receipt = json.loads((root/'execution.json').read_text())
    assert receipt['success'] is True and len(receipt['cases']) == 8
    result = {'execution_sha256': sha(root/'execution.json'), 'cases': [],
              'scope': 'Existing control only; no candidate, observed-dye validation or improvement claim.',
              'cadence_seconds': 300, 'record_hours': 336,
              'limits': ['A sampled supported in-to-out transition brackets a detected exit, not necessarily the true first exit: shorter excursions can be missed.',
                         'Left-endpoint occupation is a sampled exposure approximation, not exact continuous residence.',
                         'Known terminal fates (withdrawal/export/model exterior) are censored for in-water residence, distinct from active supported outside-Gate occupancy; absent tags are unknown. Aggregate fate ledgers distinguish these terminal causes.',
                         'Unconditional first-exit quantiles are unavailable when the requested fraction has not been detected exiting. Conditional medians describe detected exits only.',
                         'All forcing dates are exposed retrospective development data; these numerical pulses have no matched observed dye curve.']}
    for case in sorted(receipt['cases'], key=lambda c:c['name']):
        name = case['name']
        raw, tagpath = root/'runs'/(name+'.jsonl'), root/'runs'/(name+'.jsonl.support.json')
        assert sha(raw) == case['output_sha256'] and sha(tagpath) == case['support_tags_sha256']
        rows = [json.loads(line) for line in raw.read_text().splitlines()]
        tags = json.loads(tagpath.read_text())
        assert len(rows) == 336 and len(tags['rows']) == 4096
        final = rows[-1]['dye_support']
        start = tags['start']
        windows = [r[1] for r in tags['rows'] if r[1] is not None]
        earliest = [min(w[0] for w in windows)-start, min(w[1] for w in windows)-start] if windows else None
        median = [(statistics.median(w[j] for w in windows)-start)/3600 for j in (0,1)] if windows else None
        row = {'name':name, 'site':case['site'], 'mode':case['mode'], 'seed':case['seed'],
               'legacy_parity':case['legacy_parity'], 'source_hashes':{'raw':sha(raw),'tags':sha(tagpath)},
               'maximum_absolute_mass_error_kg':max(abs(r['accounted']-r['released']) for r in rows),
               'maximum_censored_parcels':max(r['dye_support']['censored_terminal'] for r in rows),
               'maximum_unknown_parcels':max(r['dye_support']['unknown_unseen'] for r in rows),
               'maximum_hourly_supported_coast_mass_kg':max(r['meshes'][1]['in_water'] for r in rows),
               'legacy_vs_supported_first_exit_max_difference_parcels':max(abs(r['golden_gate']['ever_exited']-r['dye_support']['first_detected_exit']) for r in rows),
               'legacy_vs_supported_first_return_max_difference_parcels':max(abs(r['golden_gate']['ever_returned']-r['dye_support']['first_detected_return']) for r in rows),
               'earliest_detected_exit_seconds_after_release_window':earliest,
               'conditional_median_detected_exit_hours_window':median,
               'final':final,
               'final_fate_kg':{k:rows[-1][k] for k in ['in_water','canal_in_water','canal_exported','exported','diverted','mesh_to_sea','network_to_sea','lost_at_join','unsupported_at_join']},
               'final_reach_in_water_kg':{'bay':rows[-1]['meshes'][0]['in_water'],'coast':rows[-1]['meshes'][1]['in_water'],'delta':rows[-1]['networks'][0]['in_water'],'canals':rows[-1]['networks'][1]['in_water']},
               'final_percent':{k:100*final[k]/4096 for k in ['inside_supported','outside_supported','censored_terminal','unknown_unseen','first_detected_exit','first_detected_return','ever_supported_outside']},
               'mean_sampled_exposure_hours_per_released_parcel':{k:final[key]/4096/3600 for k,key in [('inside','sampled_inside_exposure_parcel_s'),('outside','sampled_outside_exposure_parcel_s'),('unsupported','unsupported_exposure_parcel_s')]},
               'snapshots':[{ 'hour':r['hours'], **r['dye_support'], 'supported_coast_mass_kg':r['meshes'][1]['in_water'], **{k+'_kg':r[k] for k in ['mesh_to_sea','network_to_sea','diverted','exported','canal_exported']} } for r in rows if r['hours'] in [24,48,72,96,168,336]]}
        result['cases'].append(row)
    result['all_exact_legacy_parity'] = all(c['legacy_parity'] for c in result['cases'])
    result['total_hourly_ledgers'] = 8*336
    result['maximum_absolute_mass_error_kg'] = max(c['maximum_absolute_mass_error_kg'] for c in result['cases'])
    result['maximum_censored_parcels'] = max(c['maximum_censored_parcels'] for c in result['cases'])
    result['maximum_unknown_parcels'] = max(c['maximum_unknown_parcels'] for c in result['cases'])
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    result = summarize(a.root)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['cases','limits']}))


if __name__ == '__main__':
    main()
