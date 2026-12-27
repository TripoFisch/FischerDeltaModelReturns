"""Initialize the salt gradient into adjoining channels before forecast transport."""
from copy import copy
import math

import numpy as np

from .tidal_return import TidalReturn


def mixing_length(net, j, volume, flow):
    """Estimate a mixing length from the preceding tidal day's velocity."""
    if not np.isfinite(volume).all() or np.any(volume <= 0):
        raise ValueError("tidal mixing needs a wet approach")
    speed = flow.mean(axis=1)*net.length[j]/volume
    if not np.isfinite(speed).all():
        raise ValueError("invalid approach velocity")
    # For sinusoidal flow the RMS excursion is RMS velocity / angular
    # frequency. Exclude the mean flow. Limit the extra length to a
    # quarter reach and retain the input dispersion length as a floor.
    excursion = float(np.std(speed))*44712/(2*np.pi)
    return float(max(net.dispersion[j], min(excursion, 0.25*net.length[j])))


def extend(grid, tr, volumes, flows, stations, analysis, config):
    """Taper a valid starting increment from the marsh to its neighbours.

    The declared ends must face the original set of corrected channels.
    Only this tracer's mixing and storage change. Water, grid geometry
    and any other tracers on the same network keep their original values.
    """
    site = config["site"]
    gauges = [g for g in analysis["gauges"] if g["site"] == site]
    if len(gauges) != 1:
        raise ValueError("approach requires one starting gauge")
    report = gauges[0]
    if "difference" not in report:
        return
    net = tr.net
    index = grid.channel_ids.index
    base = [index(c) for s in stations if s["site"] == site for c in s["channels"]]
    nodes = set(net.up[base]) | set(net.down[base])
    used = {c for s in stations for c in s["channels"]}
    updates = []
    for name, ends in (("from_up", net.up), ("from_down", net.down)):
        for channel in config[name]:
            i = index(channel)
            if channel in used or ends[i] not in nodes:
                raise ValueError("overlapping or disconnected salt approach")
            used.add(channel)
            sl = slice(net.first[i], net.last[i]+1)
            v, x = tr.v[sl], tr.c[sl]
            if not np.isfinite(x).all() or np.any(x < 0):
                raise ValueError("invalid conductivity before taper")
            weight = 1 - (np.arange(len(v)) + .5)/len(v)
            if name == "from_down":
                weight = weight[::-1]
            raw = .9 * report["difference"] * weight
            inc = np.where(v > 0, np.clip(raw, -2*x/3, 2*x), 0.)
            updates.append((sl, inc, float(inc @ v), int(np.sum(inc != raw))))
    channel = config["mixing"]
    if channel not in config["from_up"] + config["from_down"]:
        raise ValueError("mixing channel must be a salt approach")
    j = index(channel)
    length = mixing_length(net, j, volumes[:, j], flows[:, j])
    # Estimate mixing separately for each reversing branch. The outer
    # end of a feeder may touch the marsh without sharing its salt start.
    tidal = {}
    for branch in config.get("tidal_mixing", []):
        k = index(branch)
        if branch == channel or branch in tidal or not ({net.up[k], net.down[k]} & nodes):
            raise ValueError("repeated or disconnected tidal mixing channel")
        tidal[branch] = mixing_length(net, k, volumes[:, k], flows[:, k])
    before = tr.mass()
    for sl, inc, load, limited in updates:
        tr.c[sl] += inc
        report["added"] += load
        report["limited"] += limited
        analysis["added"] += load
        tr.added += load
    if not math.isclose(tr.mass()-before, sum(u[2] for u in updates), abs_tol=1e-11*max(1., before)):
        raise ValueError("unaccounted salt in approach")
    tr.net = copy(net)
    tr.net.dispersion = net.dispersion.copy()
    tr.net.dispersion[j] = length
    report["mix_length"] = length
    if tidal:
        for branch, value in tidal.items():
            tr.net.dispersion[index(branch)] = value
        report["tidal_lengths_m"] = {str(k): v for k, v in tidal.items()}
    if exchange := config.get("return_flow"):
        if exchange["branch"] not in [grid.channel_ids[i] for i in base]:
            raise ValueError("return branch must belong to the corrected marsh")
        pocket = TidalReturn(grid, tr, volumes, approach=channel, **exchange)
        if pocket.store > 0:
            tr.tidal_return = pocket
            report["return_volume_m3"] = pocket.store
