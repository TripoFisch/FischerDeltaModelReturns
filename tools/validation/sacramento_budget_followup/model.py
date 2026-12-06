"""Exact fixed-mask source representations; no fitted flow or missing support."""
from bisect import bisect_left, bisect_right
import math

COEFFICIENTS={'11390500':1,'feather_below_yuba':1,'bear':1,'CDR':1,'RCS':-1,'FWB':-1,'BSL':1,'11425500':-1}

def validate_intervals(intervals):
    previous=-math.inf
    for a,b in intervals:
        if not all(math.isfinite(x) for x in (a,b)) or not previous<=a<b:
            raise ValueError('Ordered disjoint finite intervals required')
        previous=b

def integrate(series,intervals,operator='linear',shift=0):
    """Integrate native spans, refusing every bad knot and unsupported gap.

    Holds use the endpoints of the *native source span*, even when a target
    interval clips that span. No synthetic union-knot value replaces a hold.
    """
    if operator not in ('linear','left','right'):raise ValueError('Unknown operator')
    validate_intervals(intervals)
    ts=[float(t)+shift for t in series['times']];qs=series['values'];gap=series['max_gap_s']
    if (len(ts)!=len(qs) or len(ts)<2 or not all(math.isfinite(t) for t in ts)
            or any(a>=b for a,b in zip(ts,ts[1:])) or not math.isfinite(gap) or gap<=0):
        raise ValueError('Invalid source support')
    rows=[]
    for a,b in intervals:
        if a<ts[0] or b>ts[-1]:rows.append(None);continue
        cuts=[a,*ts[bisect_right(ts,a):bisect_left(ts,b)],b];parts=[]
        for lo,hi in zip(cuts,cuts[1:]):
            j=bisect_right(ts,lo)-1
            if j<0 or j+1>=len(ts) or ts[j+1]-ts[j]>gap:
                parts=None;break
            q0,q1=qs[j:j+2]
            if q0 is None or q1 is None or not all(math.isfinite(q) for q in (q0,q1)):
                parts=None;break
            if operator=='linear':
                qa=q0+(q1-q0)*(lo-ts[j])/(ts[j+1]-ts[j])
                qb=q0+(q1-q0)*(hi-ts[j])/(ts[j+1]-ts[j])
                parts.append((qa+qb)*.5*(hi-lo))
            else:parts.append((q0 if operator=='left' else q1)*(hi-lo))
        rows.append(math.fsum(parts) if parts is not None else None)
    return rows

def total(rows):
    return math.fsum(rows) if rows and all(x is not None for x in rows) else None

def residuals(volumes):
    if set(COEFFICIENTS)-set(volumes):raise ValueError('Missing explicit boundary')
    up=math.fsum(COEFFICIENTS[k]*volumes[k] for k in COEFFICIENTS)
    down=volumes['11425500']+volumes['american']-volumes['11447650']
    return {'wilkins_verona':up,'verona_freeport':down,'wilkins_freeport':up+down}

def gate_state(values):
    """Telemetry classification only: a closed slide is not measured zero flow."""
    if len(values)!=10 or any(v is None or not math.isfinite(v) or not 0<=v<=100 for v in values):
        return 'unknown'
    return 'all_ten_zero' if all(v==0 for v in values) else 'at_least_one_positive'
