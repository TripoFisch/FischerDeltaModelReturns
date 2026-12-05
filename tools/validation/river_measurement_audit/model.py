"""Exact signed-flow accounting and explicit, non-probabilistic sensitivity."""
from __future__ import annotations
from bisect import bisect_left, bisect_right
from collections import Counter
from math import isfinite


def sampled(times, values, at, max_gap):
    hi = bisect_left(times, at)
    if hi < len(times) and times[hi] == at:
        return float(values[hi])
    if hi == 0 or hi == len(times) or times[hi]-times[hi-1] > max_gap:
        return float('nan')
    a, b = float(values[hi-1]), float(values[hi])
    if not isfinite(a) or not isfinite(b):
        return float('nan')
    w = (at-times[hi-1])/(times[hi]-times[hi-1])
    return a*(1-w)+b*w


def integrate(times, values, max_gap, intervals, shift=0):
    """Split at native knots and zero crossings; never integrate over gaps.

    A positive shift moves recorded source timestamps later: Qnew(t)=Qold(t-shift).
    Output remains aligned one-for-one with the supplied original intervals.
    """
    times, values = list(map(float,times)), list(map(float,values))
    if len(times)!=len(values) or not times or not all(isfinite(t) for t in times) or any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('Ordered finite times and aligned values required')
    if max_gap <= 0 or not isfinite(max_gap) or not isfinite(shift):
        raise ValueError('Finite positive gap and finite clock shift required')
    result=[]
    for start,end in intervals:
        if not isfinite(start) or not isfinite(end) or end<=start:
            raise ValueError('Finite increasing intervals required')
        a,b=start-shift,end-shift
        knots=[a]+times[bisect_right(times,a):bisect_left(times,b)]+[b]
        q=[sampled(times,values,t,max_gap) for t in knots]
        good=all(isfinite(v) for v in q) and all(y-x<=max_gap for x,y in zip(knots,knots[1:]))
        if not good:
            result.append({'signed_m3':None,'absolute_m3':None})
            continue
        signed=absolute=0.0
        for x,y,qa,qb in zip(knots,knots[1:],q,q[1:]):
            dt=y-x
            signed += .5*(qa+qb)*dt
            absolute += (.5*(qa*qa+qb*qb)/(abs(qa)+abs(qb))*dt
                         if qa*qb<0 else .5*(abs(qa)+abs(qb))*dt)
        result.append({'signed_m3':signed,'absolute_m3':absolute})
    return result


def error_envelopes(signed, absolute, coefficients, fractions):
    if set(signed)!=set(absolute) or set(signed)!=set(coefficients):
        raise ValueError('Every boundary needs signed, absolute and coefficient values')
    if any(c not in (-1,1) for c in coefficients.values()):
        raise ValueError('Unit signed boundary coefficients required')
    if any(not isfinite(v) for v in [*signed.values(),*absolute.values()]):
        raise ValueError('Finite volumes required')
    if any(absolute[k]+1e-7<abs(v) for k,v in signed.items()):
        raise ValueError('Absolute flow volume cannot be below absolute signed volume')
    r=sum(coefficients[k]*v for k,v in signed.items())
    total=sum(absolute.values())
    cases=[]
    for fraction in fractions:
        if not isfinite(fraction) or not 0<=fraction<1:
            raise ValueError('Fraction must be in [0,1)')
        half=fraction*total
        cases.append({'fraction':fraction,'residual_lower_m3':r-half,'residual_upper_m3':r+half,
                      'includes_zero':abs(r)<=half,'source_half_width_m3':{k:fraction*v for k,v in absolute.items()}})
    return {'residual_m3':r,'absolute_boundary_volume_sum_m3':total,'cases':cases,
        'minimum_common_adverse_fraction_to_include_zero':abs(r)/total if total else None,
        'single_source_multiplicative_change_needed_to_close':{
            k:(-r/(coefficients[k]*v) if v else None) for k,v in signed.items()},
        'single_source_nonnegative_multiplier_feasible':{
            k:(1-r/(coefficients[k]*v)>=0 if v else None) for k,v in signed.items()},
        'meaning':'Required-error scales only; no error applied, no probability or site-specific bound asserted.'}


def visit_gate(row, site):
    """Reject guessed clocks, flagged values and non-discharge readings."""
    if row.get('monitoring_location_id')!='USGS-'+site:
        return 'wrong_station'
    if row.get('parameter_code')!='00060' or row.get('reading_type')!='Discharge':
        return 'not_discharge_measurement'
    if row.get('unit_of_measure') not in ('ft^3/s','ft3/s'):
        return 'unsupported_units'
    if row.get('qualifier') not in (None,''):
        return 'qualified_measurement'
    if not row.get('time_of_day') or not row.get('field_visit_id'):
        return 'missing_clock_or_visit_identity'
    try:
        if not isfinite(float(row['value'])):
            return 'nonfinite_measurement'
    except (ValueError,KeyError,TypeError):
        return 'missing_measurement'
    return None


def discharge_identity_counts(rows):
    """One visit can contain multiple explicit measurement times; never average them."""
    return Counter((r.get('field_visit_id'),r.get('time')) for r in rows
                   if r.get('parameter_code')=='00060' and r.get('reading_type')=='Discharge')
