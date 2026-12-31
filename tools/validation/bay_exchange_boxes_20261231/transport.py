"""Two fixed reservoirs with time-dependent water volume and nonnegative transfers."""
import numpy as np

from grid import HOUR, check


PERIOD = 24.8412
BRANCHES = ("storage", "counterflow", "projected")


def fields(patch, eta, velocity, quality=None):
    """Reduce the grid to a small time sequence, with both faces of each budget."""
    depth = patch.depth+eta
    volumes, means = patch.volumes(depth, quality)
    area, flux, donor = patch.sections(depth, velocity, quality)
    result = dict(volume=volumes, section=area, transport=flux, stage=depth[:, patch.node])
    if quality is not None:
        check(np.isfinite(quality).all(), "missing water quality")
        result.update(box=means, node=quality[:, patch.node], donor=donor)
    return result


def lunar(sequence, hours):
    """Use a previously supplied phase on each step. No value after anchor."""
    check(len(sequence) >= 26 and np.min(hours) >= 0, "insufficient history")
    phase = 25-np.mod(-np.asarray(hours, float), PERIOD)
    left = np.minimum(np.floor(phase).astype(int), 24)
    right = left+1
    w = (phase-left).reshape((-1,)+(1,)*(sequence.ndim-1))
    return (1-w)*sequence[-26:][left]+w*sequence[-26:][right]


def exchange(volume, area, flux):
    """Forward positive from deep to shallow and from outside to each box.

    Project the three net rates onto the two volume constraints. The objective
    is squared change of normal velocity integrated over wet area. Multiplying
    the normal equation by all three areas handles one fully closed section.
    """
    change = np.diff(volume, axis=0)
    a = .5*(area[1:]+area[:-1])
    observed = (.5*HOUR)*(flux[1:]+flux[:-1])
    net = observed[:, :, 0]-observed[:, :, 1]
    opposed = np.minimum(observed[:, :, 0], observed[:, :, 1])
    s, c = change.T
    throat, shore, channel = a.T
    denom = shore*channel+throat*(shore+channel)
    check(np.min(denom) > 0 and np.min(channel) > 0 and np.min(throat) > 0,
          "insufficient wet faces")
    q = (net[:, 0]*shore*channel + (s-net[:, 1])*throat*channel +
         (net[:, 2]-c)*throat*shore)/denom
    # In a closed shoal perimeter force zero exterior flux without roundoff.
    q = np.where(shore > 0, q, s)
    prism = np.column_stack((s, np.zeros_like(s), c+s))
    projected = np.column_stack((q, s-q, c+q))
    requested = np.stack([prism, prism, projected], axis=1)
    shared = np.zeros_like(requested)
    shared[:, 1, 0] = opposed[:, 0]
    shared[:, 2, :] = opposed
    inward = np.maximum(requested, 0.)+shared
    outward = np.maximum(-requested, 0.)+shared
    check(np.all((a[:, None, :] > 0) | ((inward == 0.) & (outward == 0.))), "closed-face flow")
    closure = np.stack([requested[:, :, 0]+requested[:, :, 1],
                        requested[:, :, 2]-requested[:, :, 0]], axis=-1)
    residual = np.max(np.abs(closure-change[:, None, :])/volume[1:, None, :])
    check(residual < 1.e-9, "water balance")
    gross = float(observed.sum())
    report = dict(water_error=float(residual), gross_m3=gross,
                  projection_m3=float(np.abs(projected-net).sum()),
                  correction=float(np.abs(projected-net).sum()/gross) if gross else None,
                  opposing_m3=float(opposed[:, 0].sum()),
                  shoal_prism_m3=float(np.abs(s).sum()),
                  through_shoal_m3=float(np.abs(projected[:, 1]).sum()),
                  volume_min=volume.min(axis=0).tolist(), volume_max=volume.max(axis=0).tolist())
    return inward, outward, report


def advance(initial, volume, inward, outward, donor):
    """Implicit donor concentrations. Each output is bounded with no clipping."""
    # M-matrix rows have strictly positive excess equal to old volume and imports.
    a = volume[1:, None, 0]+outward[:, :, 0]+outward[:, :, 1]
    d = volume[1:, None, 1]+inward[:, :, 0]+outward[:, :, 2]
    b, c = inward[:, :, 0], outward[:, :, 0]
    determinant = a*d-b*c
    check(np.min(determinant) > 0 and np.min(volume) > 0, "singular wet balance")
    imports = inward[:, :, 1:, None]*donor[:, None, :, :]
    output = np.empty((len(volume), inward.shape[1], 2, initial.shape[-1]))
    output[0] = initial
    for i in range(len(imports)):
        source = output[i]*volume[i, :, None]+imports[i]
        x, y = source[:, 0], source[:, 1]
        output[i+1, :, 0] = (d[i, :, None]*x+b[i, :, None]*y)/determinant[i, :, None]
        output[i+1, :, 1] = (c[i, :, None]*x+a[i, :, None]*y)/determinant[i, :, None]
    content = output*volume[:, None, :, None]
    exports = output[1:]*outward[:, :, 1:, None]
    budget = np.diff(content, axis=0)-imports+exports
    internal = (inward[:, :, 0, None]*output[1:, :, 1]
                - outward[:, :, 0, None]*output[1:, :, 0])
    budget[:, :, 0] -= internal
    budget[:, :, 1] += internal
    norm = np.maximum(1., np.abs(content[1:])+np.abs(content[:-1])+np.abs(imports)+np.abs(exports))
    error = np.max(np.abs(budget)/norm)
    check(error < 1.e-9, "tracer budget")
    low = np.minimum(output[:-1].min(axis=2), donor.min(axis=1)[:, None, :])
    high = np.maximum(output[:-1].max(axis=2), donor.max(axis=1)[:, None, :])
    excess = max(0., float(np.max(low-output[1:].min(axis=2))),
                 float(np.max(output[1:].max(axis=2)-high)))
    check(np.isfinite(output).all() and excess <= 1.e-9, "bounds")
    return output[1:], dict(content_error=float(error), outside=float(excess))


def simulate(past, nstep, forced=None):
    """Earlier fields end at the source hour. Optional supplied hydraulics include time zero."""
    hours = np.arange(nstep+1)
    if forced is None:
        forced = {k:lunar(past[k], hours) for k in ("volume", "transport", "section", "stage")}
    check(set(forced) == {"volume", "transport", "section", "stage"}, "unexpected forcing")
    for key in forced:
        check(len(forced[key]) == nstep+1 and np.allclose(forced[key][0], past[key][-1],
                                                          rtol=0, atol=1.e-6), "anchor mismatch")
    inward, outward, checks = exchange(forced["volume"], forced["section"], forced["transport"])
    raw = lunar(past["donor"], hours)
    donor = .5*(raw[1:]+raw[:-1])
    missing = ~np.isfinite(donor)
    if missing.any():
        check(not np.any(missing.any(axis=2)[:, None, :] & (inward[:, :, 1:] > 0)),
              "missing donor")
        donor = np.where(missing, past["box"][-1], donor)
    solution, bounds = advance(past["box"][-1], forced["volume"], inward, outward, donor)
    checks.update(bounds)
    fields = dict(model=solution, periodic_box=lunar(past["box"], hours[1:]),
                  periodic_node=lunar(past["node"], hours[1:]), initial_box=past["box"][-1],
                  initial_node=past["node"][-1], level=forced["stage"][1:],
                  initial_level=past["stage"][-1])
    return fields, checks
