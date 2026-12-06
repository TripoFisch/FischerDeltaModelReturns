"""Join unchanged evidence on identical support; never fit a missing flux."""
from __future__ import annotations
import hashlib
import json
import math


def mask_hash(intervals):
    return hashlib.sha256(json.dumps(intervals, separators=(',', ':')).encode()).hexdigest()


def validate_mask(intervals):
    if not intervals:
        raise ValueError('An empty mask cannot support attribution')
    end = -math.inf
    for a, b in intervals:
        if not math.isfinite(a) or not math.isfinite(b) or a < end or b <= a:
            raise ValueError('Intervals must be finite, ordered and nonoverlapping')
        end = b
    return math.fsum(b-a for a,b in intervals)


def translate_scenarios(residual, storage_gain, absolute_boundary_volume, fractions):
    if not all(math.isfinite(x) for x in (residual, storage_gain, absolute_boundary_volume)):
        raise ValueError('Missing evidence cannot be treated as zero')
    if absolute_boundary_volume < abs(residual)-1e-6:
        raise ValueError('Absolute boundary volume cannot be smaller than signed residual')
    corrected = residual-storage_gain
    scenarios = []
    for fraction in fractions:
        if not math.isfinite(fraction) or not 0 <= fraction < 1:
            raise ValueError('Invalid fractional scenario')
        half = fraction*absolute_boundary_volume
        scenarios.append({'fraction':fraction,'lower_m3':corrected-half,'upper_m3':corrected+half,
                          'includes_zero':abs(corrected)<=half})
    return {'residual_m3':corrected,'scenarios':scenarios,
            'required_common_adverse_fraction':abs(corrected)/absolute_boundary_volume if absolute_boundary_volume else None}


def join_window(measurement, storage, fractions, storage_cases, coefficients):
    intervals = measurement['covered_intervals_utc_seconds']
    seconds = validate_mask(intervals)
    old_mask = storage['storage']['covered_intervals_utc_seconds']
    if old_mask != intervals:
        raise ValueError('Exact interval masks differ; equal hours are insufficient')
    expected_hash = mask_hash(intervals)
    if measurement['mask_sha256'] != expected_hash or storage['original_mask_sha256'] != expected_hash:
        raise ValueError('Original mask identity failed')
    if not storage['storage']['original_mask_retained']:
        raise ValueError('Storage lost original mask support')
    if any(abs(seconds-x*3600)>1e-6 for x in (measurement['covered_hours'], storage['covered_hours'])):
        raise ValueError('Coverage seconds disagree')
    signed = measurement['signed_boundary_volume_m3']
    absolute = measurement['absolute_boundary_volume_m3']
    if set(signed) != set(coefficients) or set(absolute) != set(coefficients):
        raise ValueError('Boundary station mapping differs')
    if any(c not in (-1,1) for c in coefficients.values()):
        raise ValueError('Boundary signs must be explicit unit coefficients')
    if any(not math.isfinite(v) for v in [*signed.values(),*absolute.values()]):
        raise ValueError('Missing boundary volume')
    if any(absolute[k] < abs(signed[k])-1e-6 for k in signed):
        raise ValueError('Reversing flow lost absolute volume')
    residual = math.fsum(signed[k]*coefficients[k] for k in signed)
    old = storage['bslexpanded_residual_m3']
    if abs(residual-old['wilkins_verona'])>1e-5:
        raise ValueError('Old boundary ledger does not reproduce')
    cases = {}
    for name in storage_cases:
        case = storage['storage']['cases'][name]
        gain = case['storage_change_m3']
        unresolved = {k:old[k]-gain[k] for k in old}
        if any(abs(unresolved[k]-case['unresolved_residual_m3'][k])>1e-5 for k in old):
            raise ValueError('Storage sign or prior result mismatch')
        cancellation = unresolved['wilkins_verona']+unresolved['verona_freeport']-unresolved['wilkins_freeport']
        if abs(cancellation)>1e-5:
            raise ValueError('Internal Verona boundary fails cancellation')
        joint = translate_scenarios(residual,gain['wilkins_verona'],math.fsum(absolute.values()),fractions)
        for row in joint['scenarios']:
            row.update(lower_m3s=row['lower_m3']/seconds,upper_m3s=row['upper_m3']/seconds)
        cases[name] = {'storage_change_m3':gain,'residual_m3':unresolved,
            'residual_m3s':{k:v/seconds for k,v in unresolved.items()},
            'absolute_residual_reduction_m3s':{k:(abs(old[k])-abs(v))/seconds for k,v in unresolved.items()},
            'upper_joint_sensitivity':joint,'exterior_cancellation_error_m3':cancellation}
    return {'hours':seconds/3600,'mask_sha256':expected_hash,'interval_count':len(intervals),
            'signed_boundary_m3':signed,'absolute_boundary_m3':absolute,'cases':cases,
            'uncertainty_scope':'Deterministic measured-flow scenarios conditional on each old geometry; not confidence intervals or total uncertainty bounds.'}
