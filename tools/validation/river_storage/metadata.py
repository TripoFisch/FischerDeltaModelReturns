"""Add independently retained field-stage context, without changing storage cases."""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np


def summarize(source, observations, results):
    data = json.loads((observations / 'data.json').read_text())
    rows = {}
    receipts = []
    for path in sorted(source.glob('*.receipt.json')):
        receipt = json.loads(path.read_text())
        raw = path.with_name(path.name.removesuffix('.receipt.json'))
        if 'sha256' in receipt and hashlib.sha256(raw.read_bytes()).hexdigest() != receipt['sha256']:
            raise ValueError('Metadata source hash changed')
        receipts.append(receipt)
    for site in results['widths']:
        path = source / f'usgs-{site}-historical-field-stage.json'
        reply = json.loads(path.read_bytes())
        if any(link.get('rel') == 'next' for link in reply.get('links', [])):
            raise ValueError('Incomplete historical stage metadata')
        selected = {}
        for feature in reply['features']:
            r = feature['properties']
            if (r['monitoring_location_id'] != 'USGS-' + site or r['parameter_code'] != '00065'
                    or r['unit_of_measure'] != 'ft'):
                raise ValueError('Wrong field-stage identity/units')
            if r.get('qualifier') is not None or r.get('reading_type') != 'MeanGageHeight':
                continue
            t = datetime.fromisoformat(r['time']).timestamp()
            v = float(r['value'])
            if not np.isfinite(v):
                continue
            if t in selected and selected[t] != v:
                raise ValueError('Conflicting field-stage readings')
            selected[t] = v
        valid_width_times = [r[0] for r in data['width_measurements'][site]
                             if np.isfinite(r).all() and all(v > 0 for v in r[1:])]
        paired = [selected[t] for t in valid_width_times if t in selected]
        event = {}
        for name, w in results['windows'].items():
            offset = w['datum_check'][site].get('navd88_minus_local_stage_m', 0.)
            local = [(v - offset) / .3048 for v in w['covered_stage_ranges_m'][site]]
            event[name] = {'covered_local_gage_height_range_ft': local,
                          'outside_paired_historical_range': bool(local[0] < min(paired) or local[1] > max(paired))}
        rows[site] = {'paired_measurements': len(paired), 'total_width_measurements': len(valid_width_times),
            'paired_local_gage_height_range_ft': [min(paired), max(paired)],
            'matching': 'Exact UTC field-measurement time; MeanGageHeight only, unqualified finite values.',
            'vertical_datum': 'Unspecified local gage height in field records. Historical datum stability is not independently verified.',
            'events': event}
    return {'schema': 1, 'purpose': 'Representativeness and source-gap context only; no fitted widths or scored case changes.',
        'historical_field_stage': rows, 'source_receipts': receipts,
        'datum_caveat': 'NAVD88 and local copies are not independent instruments; a constant offset does not rule out a shared undocumented datum shift.',
        'survey_evidence': [
            {'layer': 53, 'vintage': 2010, 'scope': 'Sacramento Verona to Hamilton City, approximately117river miles.',
             'vertical_units': 'NAVD88 feet in attribute Z/model ELFTNAVD88; service geometry has no Z.',
             'use': 'Metadata only. Public point queries timed out; no survey points or bank-complete storage integrated.'},
            {'layer': 54, 'vintage': 2010, 'scope': 'Delta/American/Feather; reconnaissance reported access/vegetation obstacles in Natomas, Bear and Knights Landing Ridge Cut. Actual full coverage is not established here.',
             'use': 'Cannot substitute for full tributary/drain/floodplain geometry.'},
            {'layer': 47, 'vintage': 2019, 'scope': 'Partial Sutter Bypass singlebeam survey, April12–13.',
             'use': 'Not a current whole-bypass inventory.'}],
        'alternative_geometry_leads': [
            {'url': 'https://data.cnra.ca.gov/api/3/action/package_show?id=san-francisco-bay-and-sacramento-san-joaquin-delta-dem-for-modeling-version-4-3',
             'verified_metadata': 'DEM4.3 completed March2025; NAD83/UTM10 metres, NAVD88 metres. North Delta2m remains20201130, Yolo2m20200505. Source ages vary; not a2025 resurvey.',
             'status': 'Package metadata and exact download URLs retained. No new raster incorporated. Older4.2 source-shapefile download returned403; not bypassed.'},
            {'url': 'https://www.usgs.gov/data/bathymetry-and-acoustic-backscatter-data-sacramento-river-feather-river-knights-landing',
             'doi': '10.5066/F72B8W65', 'survey_date': '2011-02-01',
             'verified_metadata': 'Interferometric sidescan and RTK survey of approximately12river miles, Feather confluence/Verona to Knights Landing.',
             'status': 'Independent partial upper-reach acquisition lead; no downloaded grid or scored geometry change.'},
            {'url': 'https://pubs.usgs.gov/publication/ofr20171067',
             'verified_metadata': 'USGS2017 DEM reaches Knights Landing and includes Yolo; does not cover the complete Wilkins upper reach. Source surveys have different vintages.',
             'status': 'Published source/coverage documentation, not newly integrated geometry.'}],
        'additional_operations_leads': [
            {'station': 'A02926', 'name': 'RD1500 Drain to Sacramento Slough near Karnak',
             'url': 'https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02926&source=map',
             'published_stage_period': '1981-10-01/2003-10-01', 'published_daily_flow_period': '1975-10-01/2003-10-01',
             'current_event_flow': None, 'interpretation': 'Retired operator-location lead, not an observed2026 inflow.'}],
        'still_unmeasured': ['Modern Sutter and Natomas outlet flows', 'Actual Knights Landing gate discharge',
            'Colusa Drain/Ridge Cut stage-volume changes and lateral flows', 'Municipal/agricultural withdrawals and returns',
            'Fremont crest flow below rating', 'Sacramento Weir interval flow',
            'Tributary gauge-to-mouth, floodplain and bank storage']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'observations', 'results', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = summarize(args.source, args.observations, json.loads(args.results.read_text()))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', newline='\n')
