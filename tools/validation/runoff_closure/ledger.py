"""Directed operations ledger: internal transfers cancel; missing water stays unknown.

All flux records are complete interval volumes in m3, never instantaneous samples
treated as interval means. Storage observations must occur at the exact endpoints.
"""
from __future__ import annotations

import math


EDGES = {
    'catchment_inflow': (None, 'reservoir'),
    'pardee_import': (None, 'reservoir'),
    'lake_precipitation': (None, 'reservoir'),
    'wastewater_to_lake': (None, 'reservoir'),
    'lake_evaporation': ('reservoir', None),
    'lake_seepage': ('reservoir', None),
    'emergency_lake_to_kreth_export': ('reservoir', None),
    'main36_total_meter': ('reservoir', 'main36'),
    'main36_net_irrigation_delivery': ('main36', None),
    'main36_leakage': ('main36', None),
    'resort_branch_withdrawal': ('main36', 'resort_fishfarm'),
    'resort_fishfarm_return': ('resort_fishfarm', 'creek'),
    'resort_fishfarm_consumptive_loss': ('resort_fishfarm', None),
    'weir': ('reservoir', 'creek'),
    'spill': ('reservoir', 'creek'),
    'caviar_fishfarm_withdrawal': ('reservoir', 'caviar_fishfarm'),
    'caviar_fishfarm_return': ('caviar_fishfarm', 'creek'),
    'caviar_fishfarm_consumptive_loss': ('caviar_fishfarm', None),
    'lateral_surface_inflow': (None, 'creek'),
    'creek_precipitation': (None, 'creek'),
    'creek_evaporation': ('creek', None),
    'drainage_return': (None, 'creek'),
    'downstream_irrigation_return': (None, 'creek'),
    'downstream_irrigation_withdrawal': ('creek', None),
    'channel_exchange_loss': ('creek', None),
    'gauge_outflow': ('creek', None),
}
NODES = {'reservoir', 'main36', 'resort_fishfarm', 'caviar_fishfarm', 'creek'}
ACCEPTED = {'observed', 'derived_complete', 'explicit_zero'}


def volume(record, start, end, *, signed=False):
    """Return a supported volume or a reason it remains unknown."""
    if not record:
        return None, 'not_provided'
    if record.get('status') not in ACCEPTED:
        return None, 'not_an_observed_complete_term'
    if record.get('qualifier') not in (None, '', []):
        return None, 'quality_flagged'
    if record.get('start') != start or record.get('end') != end or record.get('complete') is not True:
        return None, 'incomplete_or_different_time_support'
    if record.get('unit') != 'm3' or not record.get('source'):
        raise ValueError('volume requires m3 units and provenance')
    value = record.get('value')
    if value is None:
        return None, 'missing_value'
    value = float(value)
    if not math.isfinite(value) or (value < 0 and not signed):
        raise ValueError('invalid directed transfer volume')
    if record['status'] == 'explicit_zero' and (value != 0 or not record.get('reason')):
        raise ValueError('explicit zero requires zero value and physical/source reason')
    return value, None


def storage(record, timestamp):
    if not record:
        return None, 'not_provided'
    if record.get('status') not in ACCEPTED or record.get('qualifier') not in (None, '', []):
        return None, 'unsupported_or_quality_flagged'
    if record.get('time') != timestamp:
        return None, 'different_endpoint'
    if record.get('unit') != 'm3' or not record.get('source'):
        raise ValueError('storage requires m3 units and provenance')
    value = record.get('value')
    if value is None:
        return None, 'missing_value'
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError('invalid stored volume')
    if record['status'] == 'explicit_zero' and (value != 0 or not record.get('reason')):
        raise ValueError('zero storage needs a reason')
    return value, None


def resolve_weir(total, components, start, end):
    """The total weir already contains all generators and the cone valve."""
    value, _ = volume(total, start, end)
    if value is not None:
        return {**total, 'accounting': 'total_weir_used; generators_and_cone_not_added'}
    expected = {'generator1', 'generator2', 'generator3', 'generator4', 'cone_valve'}
    if set(components) - expected:
        raise ValueError('unknown weir component')
    values = {name: volume(components.get(name), start, end)[0] for name in expected}
    if any(value is None for value in values.values()):
        return {'status': 'missing', 'reason': 'neither total weir nor every constituent is supported'}
    return {'value': sum(values.values()), 'unit': 'm3', 'status': 'derived_complete',
            'start': start, 'end': end, 'complete': True,
            'source': {name: components[name]['source'] for name in sorted(expected)},
            'accounting': 'sum_of_complete_generators_and_cone; total_weir_not_added'}


def budget(period, selected):
    """Audit one control volume without inferring any missing term from residuals."""
    selected = set(selected)
    if not selected or not selected <= NODES:
        raise ValueError('unknown or empty control volume')
    start, end = period['start'], period['end']
    if end <= start:
        raise ValueError('positive interval required')
    transfers = dict(period.get('transfers', {}))
    if set(transfers) - set(EDGES):
        raise ValueError('unknown transfer; do not silently drop a water flux')
    if 'weir_components' in period:
        transfers['weir'] = resolve_weir(transfers.get('weir'), period['weir_components'], start, end)
    known, unknown, canceled = {}, {}, []
    signed_sum = 0.
    for name, (source, target) in EDGES.items():
        coefficient = int(target in selected) - int(source in selected)
        if not coefficient:
            if source in selected and target in selected:
                canceled.append(name)
            continue
        record = transfers.get(name)
        value, reason = volume(record, start, end, signed=name == 'channel_exchange_loss')
        meter_scope = {'main36_total_meter': 'upstream_of_resort_branch',
                       'main36_net_irrigation_delivery': 'net_delivery_after_resort_branch'}.get(name)
        if value is not None and meter_scope and record.get('meter_scope') != meter_scope:
            value, reason = None, 'main_meter_scope_unresolved'
        if value is None:
            unknown[name] = {'coefficient': coefficient, 'reason': reason}
        else:
            known[name] = {'value_m3': value, 'coefficient': coefficient}
            signed_sum += coefficient * value
    for node in sorted(selected):
        observations = period.get('storage', {}).get(node, {})
        for endpoint, timestamp, coefficient in [('initial', start, 1), ('final', end, -1)]:
            name = node + '_' + endpoint + '_storage'
            value, reason = storage(observations.get(endpoint), timestamp)
            if value is None:
                unknown[name] = {'coefficient': coefficient, 'reason': reason}
            else:
                known[name] = {'value_m3': value, 'coefficient': coefficient}
                signed_sum += coefficient * value
    return {'start': start, 'end': end, 'nodes': sorted(selected),
            'status': 'complete_observed_terms' if not unknown else 'unresolved_missing_terms',
            'known_terms': known, 'unknown_terms': unknown,
            'internally_canceled_transfers': canceled, 'known_signed_sum_m3': signed_sum,
            'residual_m3': signed_sum if not unknown else None,
            'control_volume_scope': 'Selected lake/main/farm/creek network, not the geographical watershed. Net irrigation delivery leaves this network even if fields lie within the catchment; field storage/ET are outside and any return must cross an observed boundary separately.',
            'equation': 'initial storage + inflows - outflows - final storage = residual; unknown terms are not zero',
            'interpretation': 'Even complete observations may leave measurement error or omitted physics; no residual is fitted to an operations or soil parameter.'}


def audit(evidence):
    """Separate lake, downstream creek, and expanded network control volumes.

    Main36 total withdrawal includes its Resort branch when the meter is upstream
    of that branch. Net irrigation delivery is a different downstream edge. The
    Caviar farm is supplied by a separate lake outlet. An unidentified meter
    scope cannot populate either main edge without independent provenance. Main
    leakage, possible emergency lake-to-Kreth supply, and creek precipitation/ET
    remain unknown unless measured or independently established negligible.
    """
    return {period['name']: {name: budget(period, nodes) for name, nodes in {
        'lake': ['reservoir'], 'creek': ['creek'],
        'lake_main_fishfarms_creek': sorted(NODES)}.items()}
        for period in evidence.get('periods', [])}
