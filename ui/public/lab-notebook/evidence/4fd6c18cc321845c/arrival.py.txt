"""Three independent lower-river forecasts from an observed pre-start hydrograph."""
import numpy as np

from replay import CLOCK, DAY, H, NOW, STEP, SPEEDS, past, profiles, route
from fdmr_plugins.river_routing import model


def weights(history, prior):
    """Fit arrival speed on earlier exact increments. No lookahead in lag selection."""
    ends = [i for i in range(NOW - 36 * H // STEP + 4, NOW + 1)
            if i in history and i-4 in history]
    if len(ends) < 12:
        return np.full(len(prior), 1. / len(prior)), len(ends)
    head = np.asarray(ends)
    dq = np.array([history[i] - history[i-4] for i in ends])
    scale = max(.001, .1 * np.median(abs(dq)))
    loss = np.median(abs(prior[:, head] - prior[:, head-4] - dq), axis=1)
    confidence = 1. / (scale + loss)
    return confidence / confidence.sum(), len(ends)


def update(history, prior, stopped, change, tau):
    """The pre-start outlet is a control for this station update, never imposed on the raw route."""
    assert min(history) >= 0 and max(history) <= NOW and np.isfinite(tau) and tau > 0
    assert prior.shape == (len(SPEEDS), NOW+1) and len(change) == 14 * DAY // STEP
    current = max(history)
    initial = history[current]
    count = DAY // STEP
    leads = np.arange(1, count+1) * STEP
    estimates = {}
    trend = change[:count]

    recent = [history[k] - prior[0, k] for k in history if k >= current - 3*H//STEP]
    diff = float(np.median(recent)) if len(recent) >= 4 else initial - prior[0, current]
    estimates["offset"] = trend + (1. - leads / DAY) * diff

    # Exact decay over a piecewise-constant step keeps the estimate a convex mixture.
    decay = -np.expm1(-STEP / tau)
    state = initial
    filtered = []
    for value in trend:
        state += decay * (value - state)
        filtered.append(state)
    blend = np.clip((DAY - leads) / (6 * H), 0., 1.)
    estimates["storage"] = trend + blend * (np.array(filtered) - trend)

    gamma, n = weights(history, prior)
    # Calculate both ends of each pulse in the same realization. The branch
    # speed in this run sees only past flows and their constant continuation.
    pulse = stopped[:, NOW+1:NOW+count+1] - stopped[:, current, None]
    arriving = initial + gamma @ pulse
    estimates["travelling"] = trend + blend * (arriving - trend)
    answer = {}
    for name, local in estimates.items():
        values = np.concatenate((np.maximum(0., local), change[count:]))
        assert np.isfinite(values).all()
        np.testing.assert_array_equal(values[count-1:], change[count-1:])
        answer[name] = values
    return answer, dict(tau_s=tau, prior_alignment=n, weights=gamma.tolist(), initial_offset=diff,
                        median_support=len(recent))


def candidates(origin, records, geometry, raw):
    river, shape = geometry
    source, ages = past(records, origin, origin)
    if source is None:
        raise ValueError("Insufficient pre-start history")
    t, y = records["FSB"]
    assert t[-1] <= origin and np.all(np.diff(t) > 0)
    observed = {int(NOW + (s-origin)//STEP): float(v) for s,v in zip(t,y)
                if (s-origin) % STEP == 0 and origin-4*DAY <= s <= origin}
    if not observed or NOW - max(observed) > 6*H//STEP:
        raise ValueError("No recent exact FSB reading")
    prior = np.array([route(origin, source, geometry, speed, False, True)[:,2] for speed in SPEEDS])
    stopped = np.array([route(origin, source, geometry, speed, False)[:,2] for speed in SPEEDS])
    gauges = river["gauges_m"]
    distance = gauges["FSB"] - gauges["GRL"]
    before = source["GRL"][NOW-DAY//STEP+1:NOW+1]
    velocity = shape.velocity(max(model.MIN_WAVE_FLOW, float(np.median(before))))
    tau = distance / (model.WAVE_TO_WATER * velocity)
    updates, details = update(observed, prior, stopped, raw, tau)
    details["ages"] = ages
    return updates, details


def simulate(origin, records, geometry, agency):
    """Same station setup as river_route_20261231. Return 15-minute post-start flow."""
    source, _ = past(records, origin, origin)
    if source is None:
        raise ValueError("Missing four-site support")
    forcing = profiles(source, agency, origin)
    if forcing is None:
        raise ValueError("Incomplete Feather guidance")
    data = {"times": origin + CLOCK[NOW+1:]}
    for k in ("GRL", "FSB"):
        data[k+"_hold"] = np.full(len(data["times"]), source[k][NOW])
    data["GRL_provider"] = forcing["GRL"]["guidance"][NOW+1:]
    for method in ("join", "change"):
        path = dict(source, GRL=forcing["GRL"][method])
        cells = route(origin, path, geometry, 1., True)[NOW+1:]
        data["GRL_"+method] = cells[:,1]
        data["GRL_upstream_"+method] = cells[:,0]
        branch = dict(path)
        branch["11421000"] = forcing["11421000"]["join"]
        downstream = route(origin, branch, geometry, 1., False)[NOW+1:]
        data["FSB_"+method] = downstream[:,2]
    updates, details = candidates(origin, records, geometry, data["FSB_change"])
    data.update({"FSB_"+key: values for key, values in updates.items()})
    return data, details
