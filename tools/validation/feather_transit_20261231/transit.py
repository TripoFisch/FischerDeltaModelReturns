"""Delay the first-day transition until the upstream channel has responded."""
import numpy as np

from arrival import weights
from replay import DAY, H, NOW, STEP, SPEEDS, past, profiles, route
from fdmr_plugins.river_routing import model


def resolution(history, size):
    """A historical change scale for the relevant elapsed time, capped at half a day."""
    head = max(history)
    span = 36*H//STEP

    def measured(lag):
        data = [abs(history[i]-history[i-lag]) for i in history
                if i-lag >= NOW-span and i-lag in history]
        return float(np.median(data)) if len(data) >= 12 else None

    fallback = measured(H//STEP) or 0.
    limits = [measured(i) for i in range(1,12*H//STEP+1)]
    limits = [fallback if limit is None else limit for limit in limits]
    indices = np.minimum(np.arange(size)+NOW-head,len(limits)-1)
    return np.asarray(limits)[indices]


def estimators(history, prior, frozen, guided, change, tau):
    """Isolate the contribution of later information from the nearer confluence."""
    assert min(history)>=0 and max(history)<=NOW
    assert np.isfinite(tau) and tau>0 and len(change)==14*DAY//STEP
    assert frozen.shape==guided.shape==(len(SPEEDS),len(change)+NOW+1)
    assert prior.shape==(len(SPEEDS),NOW+1)
    np.testing.assert_allclose(guided[:,:NOW+1],frozen[:,:NOW+1])
    latest = max(history)
    base = history[latest]
    gamma, _ = weights(history,prior)
    lead = (np.arange(len(change))+1)*STEP
    handoff = np.clip((max(SPEEDS)*tau-lead) / ((max(SPEEDS)-min(SPEEDS))*tau),0.,1.)
    arrivals = frozen[:,NOW+1:] - frozen[:,latest,None]
    branch = guided[:,NOW+1:] - guided[:,latest,None]
    limit = resolution(history,len(change))
    # Positive if every clock indicates a rise. Negative when all indicate a fall.
    sparse = np.maximum(0.,np.min(branch,axis=0)-limit) - np.maximum(0.,-np.max(branch,axis=0)-limit)
    values = {"transit":gamma @ arrivals, "branch":gamma @ branch, "sparse":sparse}
    updated = {}
    for name, corrections in values.items():
        forecast = np.maximum(0.,change+handoff*(base+corrections-change))
        np.testing.assert_array_equal(forecast[handoff==0.],change[handoff==0.])
        assert np.isfinite(forecast).all()
        updated[name] = forecast
    return updated


def simulate(origin, records, geometry, agency, control):
    river, shape = geometry
    source, _ = past(records, origin, origin)
    assert source is not None
    guided = dict(source)
    guided["11421000"] = profiles(source, agency, origin)["11421000"]["join"]
    t, q = records["FSB"]
    assert t[-1]<=origin and np.all(np.diff(t)>0)
    history = {int(NOW+(s-origin)//STEP):float(v) for s,v in zip(t,q,strict=True)
               if (s-origin)%STEP==0 and origin-4*DAY<=s<=origin}
    assert history and NOW-max(history)<=6*H//STEP

    def waves(records, past_only=False):
        return np.array([route(origin, records, geometry, speed, False, past_only)[:,2] for speed in SPEEDS])

    before = source["GRL"][NOW-DAY//STEP+1:NOW+1]
    velocity = shape.velocity(max(model.MIN_WAVE_FLOW,float(np.median(before))))
    gauges = river["gauges_m"]
    tau = (gauges["FSB"]-gauges["GRL"]) / (model.WAVE_TO_WATER*velocity)
    updated = estimators(history,waves(source,True),waves(source),waves(guided),control["FSB_change"],tau)
    valid = np.arange(1,len(control["times"])+1)*STEP <= min(18*H,min(SPEEDS)*tau)
    np.testing.assert_array_equal(updated["transit"][valid],control["FSB_travelling"][valid])
    return {"FSB_"+s:x for s,x in updated.items()},tau
