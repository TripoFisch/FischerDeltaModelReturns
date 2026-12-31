"""Transfer the separate wave-clock update to a two-confluence reach."""
import numpy as np

from fdmr_plugins.river_routing import model
from fdmr_runner.forecast import extend
from replay import SPEEDS, DAY, H, STEP, CLOCK, NOW
from transit import estimators

MAIN = "11274550"
OUT = "11303500"
ARMS = ("11290000","11303000")
DONORS = (MAIN,*ARMS)
SITES = (*DONORS,OUT)


def donors(records,issue):
    """Interpolate only pre-start data. The post-start continuation is a constant."""
    flow = {}
    for name in SITES:
        t,y = records[name]
        if len(t)==0:
            return None
        if t[-1]>issue:
            raise ValueError("Future gauge data")
        if issue-t[-1]>6*H or len(set(t[t>=issue-36*H]//H))<20:
            return None
        assert t[0]>=issue-4*DAY and np.all(np.diff(t)>0) and np.isfinite(y).all()
        flow[name]=np.interp(issue+CLOCK,t,y)
    return flow


def boundary(before,agency,issue):
    """Replicate the one-day and change-based joins on this station clock."""
    t,values=agency
    assert t[0]<=issue<t[-1] and np.all(np.diff(t)==H)
    timeline = issue+CLOCK
    raw = np.interp(timeline,t,values)
    available = [float(v) if epoch<=t[-1] else None for epoch,v in zip(timeline,raw,strict=True)]
    old,end = extend(before,available,NOW,len(CLOCK),DAY//STEP)
    assert end is not None
    delta = before[NOW]-raw[NOW]
    elapsed = CLOCK[NOW:]/DAY
    departure = np.maximum.accumulate(abs(raw[NOW:]-raw[NOW]))
    retained = np.maximum(np.maximum(0.,1.-elapsed)*abs(delta),abs(delta)-departure)
    changed = before.copy()
    changed[NOW:] = np.maximum(0.,raw[NOW:]+np.sign(delta)*retained)
    return np.asarray(old),changed


def travel(data,lengths,shapes):
    velocity = {site:model.WAVE_TO_WATER*shapes[site].velocity(max(model.MIN_WAVE_FLOW,
                float(np.median(data[site][NOW-DAY//STEP+1:NOW+1])))) for site in DONORS}
    plain = {site:path[0]/velocity[MAIN] for site,path in lengths.items()}
    combined = {site:plain[site]+path[1]/velocity[site] for site,path in lengths.items()}
    return plain,combined


def waves(values,delays):
    """Add each donor once. A clock factor above unity lengthens the time."""
    return np.stack([sum(np.interp(CLOCK-delays[s]*scale,CLOCK,values[s])
                         for s in DONORS) for scale in SPEEDS])


def predict(records,issue,agency,lengths,shapes):
    baseline = donors(records,issue)
    if baseline is None:
        return None,{"excluded":"stale or insufficient history"}
    t,q=records[OUT]
    recent = {int(NOW+(s-issue)//STEP):float(v) for s,v in zip(t,q,strict=True) if (s-issue)%STEP==0}
    if not recent or (NOW-max(recent))*STEP>6*H:
        return None,{"excluded":"no timely exact outlet record"}
    controls={key:boundary(baseline[key],agency[key],issue) for key in DONORS}
    join={key:x[0] for key,x in controls.items()}
    changed={**join,MAIN:controls[MAIN][1]}
    result = {"times":issue+CLOCK[NOW+1:],
              "hold":np.full(len(CLOCK)-NOW-1,recent[max(recent)])}
    short,long = travel(baseline,lengths,shapes)
    timing = dict(confluence=short,measured=long)
    anchor = issue-(NOW-max(recent))*STEP
    lacking=[s for s in DONORS if anchor-max(SPEEDS)*long[s]<=records[s][0][0]]
    if lacking:
        return None,dict(timing,excluded="insufficient routed history",sites=lacking)
    for label,clock in timing.items():
        raw = waves(changed,clock)[0,NOW+1:]
        result[label+"_join"] = waves(join,clock)[0,NOW+1:]
        result[label+"_change"] = raw
        held = waves(baseline,clock)
        for omitted in (None,*ARMS):
            mixed = {s:(join[s] if s in ARMS and s!=omitted else baseline[s]) for s in DONORS}
            incoming = waves(mixed,clock)
            updated = estimators(recent,held[:,:NOW+1],held,incoming,raw,clock[MAIN])
            if omitted:
                result[label+"_without_"+omitted]=updated["branch"]
            else:
                result.update({label+"_"+name:v for name,v in updated.items()})
    return result,timing
