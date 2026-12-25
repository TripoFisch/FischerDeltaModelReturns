"""Benicia. Test freshwater timing, tidal buoyancy and shallow storage."""

import sys
from unittest.mock import patch

import flushing
import numpy as np
import season
from support import save

from period10 import OLD, source

CURRENT = "free-strait-survey-reach-width-surface-pulse"
G = 9.81 * 0.00076 * (31.6 - 0.14)


def budget(k, fresh, cost, width, cube, block, reach, incident, flags):
    # No change to boundary flows. Vary the estimate of the freshwater
    # load available to restrain tidal mixing over the approach cells.
    if "delay" in flags or "travel" in flags:
        lag = 100 if "delay" in flags else 200
        end = max(0, k - lag)
        cost = G * np.mean(fresh[max(0, end - 99) : end + 1])
    if "instant" in flags:
        cost = G * fresh[k]
    if "spread" in flags or "buffer" in flags:
        n = 200 if "spread" in flags else 300
        cost = G * np.mean(fresh[max(0, k - n + 1) : k + 1])
    if "density" in flags:
        s = np.asarray(block.salinities())[reach]
        cost = cost * np.clip((s[:, 2] - 0.14) / (31.6 - 0.14), 0, 1)
    if "gate" in flags or "ocean" in flags:
        sal = np.asarray(block.salinities())
        # Available source contrast at the downstream end of this reach
        # or at the offshore end of the entire model.
        i = 0 if "ocean" in flags else reach.start - 1
        cost *= np.clip((sal[i, 2] - 0.14) / (31.6 - 0.14), 0, 1)
    if "mean" in flags or "average" in flags:
        # Tide-average width over the reach rather than local width.
        w = width.mean() if "mean" in flags else np.median(width)
        cost = cost * width / w
    if "stress" in flags or "work" in flags or "shear" in flags:
        # Map each incident face to its owner on both sides before
        # averaging mixing power in the reach.
        a = np.array(block.areas())
        owner, face, count = incident
        v = np.array(block.velocities())[face]
        weights = a[owner] / np.maximum(1e-10, a[owner].sum(1, keepdims=True))
        speed = (weights * v**2).sum(1) ** 1.5
        if "work" in flags:
            speed = (weights * abs(v) ** 3).sum(1)
        watts = (np.bincount(owner, speed, minlength=len(count)) / count)[reach]
        if "shear" in flags:
            watts = (watts + cube) * 0.5
        cost = cost * cube / np.maximum(watts, 1e-12)
    if "incoming" in flags or "outgoing" in flags:
        owner, face, count = incident
        flow = np.asarray(block.flows())[face].sum(1)
        ebb = (np.bincount(owner, flow, minlength=len(count)) < 0)[reach]
        cost = np.where(ebb if "incoming" in flags else ~ebb, np.inf, cost)
    if set(flags) & {
        "pulseflow",
        "freshet",
        "delayed",
        "rising",
        "falling",
        "surge",
        "fall",
        "lagged",
    }:
        # Compare the present buoyancy flux with a previous tidal day
        # or the preceding three days. On the rising limb freshwater
        # can spread over a layer of marine water still in storage.
        stop = max(0, k - 100)
        span = 300 if "lagged" in flags or "delayed" in flags else 100
        old = G * np.mean(fresh[max(0, stop - span + 1) : stop + 1])
        change = cost - old
        if "rising" in flags:
            change = max(0, change)
        if "falling" in flags:
            change = min(0, change)
        if "fall" in flags:
            change = -change
        if "freshet" in flags or "delayed" in flags:
            change *= 2
        if "surge" in flags:
            change *= 0.5
        cost = max(0, cost + change)
    if set(flags) & {"quadratic", "cubic", "scaled", "threshold", "damped", "gradient"}:
        # Test a sharper dependence of the effective buoyancy cost on
        # discharge. The transition flow is a calibration parameter.
        scale = 1200 if "scaled" in flags or "gradient" in flags else 1500
        ratio = cost / (G * scale)
        if "cubic" in flags:
            cost *= ratio**2
        elif "threshold" in flags:
            cost *= max(1, ratio)
        elif "damped" in flags or "gradient" in flags:
            cost *= np.sqrt(ratio)
        else:
            cost *= ratio
    if set(flags) & {
        "flash",
        "high",
        "routing",
        "stable",
        "channel",
        "limit",
        "rapid",
        "peak",
        "soft",
    }:
        q = cost / G
        reference = 2000 if "high" in flags or "soft" in flags else 1500
        tail = max(0, k - 100)
        prior = np.mean(fresh[max(0, tail - 299) : tail + 1])
        change = max(0, q - prior)
        if "flash" in flags:
            cost *= min(1, q / reference) + change / max(1, prior)
        if "high" in flags:
            cost *= q / reference
        if "soft" in flags:
            cost *= np.sqrt(q / reference)
        if "limit" in flags:
            cost *= min(1, q / reference)
        if "channel" in flags:
            cost *= min(q, reference + change) / reference
        if "rapid" in flags:
            cost *= min(1, q / reference) + 2 * change / reference
        if "peak" in flags:
            cost *= 1 + change / max(1, prior)
        if "routing" in flags:
            cost *= min(1, q / reference) + max(0, q / max(prior, 1) - 1) ** 2
        if "stable" in flags:
            cost *= min(1, q / reference) + abs(q - prior) / reference
    if set(flags) & {
        "range",
        "variance",
        "event",
        "cycle",
        "envelope",
        "crest",
        "response",
        "plume",
        "inertia",
        "head",
    }:
        # An anomalous pulse is distinct from sustained discharge.
        # Bound the quadratic enhancement above the crossover by
        # freshwater variability in the trailing window.
        q = cost / G
        length = 200 if "cycle" in flags else 500 if "envelope" in flags else 300
        tail = np.asarray(fresh[max(0, k - length + 1) : k + 1])
        span = np.ptp(tail)
        if "variance" in flags:
            span = 2 * tail.std()
        if "crest" in flags:
            span = tail.max() - q
        if "head" in flags:
            span = max(0, q - tail.min())
        reference = 1200 if set(flags) & {"event", "plume", "inertia"} else 1500
        factor = min(q, reference + span) / reference
        if set(flags) & {"response", "inertia"}:
            factor = min(q / reference, 1 + span / max(q, 1))
        if "plume" in flags:
            factor = min(q / reference, 1 + 2 * tail.std() / reference)
        cost *= factor
    if set(flags) & {"smoothed", "tides", "weekly", "extreme", "robust", "springtime"}:
        # Filter subtidal discharge first so that reversible motion at
        # gauging stations does not masquerade as a river flood.
        q = cost / G
        length = 700 if "weekly" in flags else 500
        tail = np.asarray(fresh[max(0, k - length + 1) : k + 1])
        if len(tail) >= 100:
            smoothed = np.convolve(tail, np.ones(100) / 100, mode="valid")
            span = np.ptp(smoothed)
            if "robust" in flags:
                span = max(0, span - 0.1 * q)
            if "extreme" in flags:
                span = span if span > 0.25 * q else 0.0
        else:
            span = 0.0
        reference = 1200 if "tides" in flags or "springtime" in flags else 1500
        if "springtime" in flags:
            span = span if span > 0.25 * q else 0.0
        cost *= min(q, reference + span) / reference
    return cost


def run(p, method):
    flags = method.split("-")
    original = flushing.inventory

    def exchange(v, x, area, bed, prev, now, y, tau, share, dt):
        # Keep a fixed salt inventory. The active volume participating
        # in subtidal exchange can be limited by depth or tidal excursions.
        h = max(-bed, 0.35)
        # Cells 11 and 15 (west of the strait) have the two largest basins.
        west = area >= 54e6
        if ("west" in flags and not west) or ("east" in flags and west):
            return original(v, x, area, bed, prev, now, y, tau, share, dt)
        if "half" in flags and "pulse" not in flags:
            tau *= 2
        if "cycle" in flags:
            tau = 6.21 * 3600
        if "partial" in flags:
            tau *= 4 / 3
        water = max(0, (now + prev) / 2 - bed)
        ri = 0.00076 * 9.81 * h * abs(x - y) / (area / tau**2)
        if "buoyant" in flags:
            tau *= 1 + ri
        if "stratified" in flags:
            tau *= (1 + 5 * ri) ** 2
        if "restrained" in flags:
            tau *= 1 + 5 * ri
        if "fresh" in flags:
            tau *= 1 + 5 * ri if y > x else 1
        if "salt" in flags:
            tau *= 1 + 5 * ri if x > y else 1
        if "flats" in flags and not west:
            tau = np.inf
        if "marsh" in flags and not west:
            tau = 12.42 * 3600
        if "wet" in flags:
            tau = tau * h / max(water, 1e-10)
        if "area" in flags:
            tau = tau * h / max(min(water, h), 1e-10)
        if "slope" in flags:
            tau = tau * (h / max(water, 1e-10)) ** 2
        if "drain" in flags:
            tau = tau * h / max(min(water, h), 1e-10) if now < prev else tau
        if "rise" in flags:
            tau = tau * h / max(min(water, h), 1e-10) if now > prev else tau
        if "lunar" in flags:
            tau = 12.42 * 1800
        if "passage" in flags:
            tau = np.sqrt(area) / 0.2
        if "excursion" in flags:
            tau = np.sqrt(area) / 0.4
        if "return" in flags and now > prev:
            tau = np.inf
        if "fill" in flags and now < prev:
            tau = np.inf
        if "prism" in flags:
            tau = np.inf
        if "neap" in flags:
            tau *= 2
        if "turn" in flags:
            tau = 12.42 * 3600
        return original(v, x, area, bed, prev, now, y, tau, share, dt)

    def adjust(*args):
        return budget(*args, flags)

    def stirring_share(enable, cost, width, cube, watts):
        # Contrast direct weighting by the available energy with the
        # corresponding velocity and the surviving fraction of tidal power.
        if "speed" in flags:
            enable = np.cbrt(enable)
        if "energy" in flags:
            enable = enable ** (2 / 3)
        if "square" in flags:
            enable = enable**2
        if "critical" in flags:
            enable = enable > 0
        if "cut" in flags:
            enable = enable > 0.5
        if "half" in flags and "pulse" in flags:
            enable = np.maximum(0, 2 * enable - 1)
        if set(flags) & {
            "reserve",
            "surplus",
            "deficit",
            "fraction",
            "power",
            "trend",
            "ramp",
        }:
            # A tidal-mean budget controls whether the intermittent mixing
            # pulse can overcome the accumulated stratification. Normalize
            # by the tidal mean over the same nine approach cells.
            ref = watts.mean()
            ratio = cost / max(ref, 1e-10)
            if "reserve" in flags:
                enable = enable * (cost <= watts.max())
            if "surplus" in flags:
                enable = enable * (ratio <= 1)
            if "deficit" in flags:
                enable = enable * (cost <= watts)
            if "fraction" in flags:
                enable = enable * 2 / (1 + ratio)
            if "power" in flags:
                enable = np.where(cost > watts, enable**2, np.sqrt(enable))
            if "trend" in flags:
                enable = np.where(ratio > 1, enable**2, np.sqrt(enable))
            if "ramp" in flags:
                enable = enable ** np.clip(ratio, 0.5, 2)
        if set(flags) & {"kinetic", "attenuate", "bulk", "steep", "balanced", "local"}:
            ratio = cost / max(watts.mean(), 1e-10)
            if "local" in flags:
                ratio = cost / np.maximum(watts, 1e-10)
            if "bulk" in flags:
                ratio = cost / max(watts.max(), 1e-10)
            if "kinetic" in flags:
                enable *= np.sqrt(2 / (1 + ratio))
            if "attenuate" in flags:
                enable *= np.minimum(1, 2 / (1 + ratio))
            if "steep" in flags:
                enable *= 2 / (1 + ratio**2)
            if "balanced" in flags:
                enable *= np.minimum(2, 1 / np.maximum(1.0e-10, ratio))
            if set(flags) & {"local", "bulk"}:
                enable *= 2 / (1 + ratio)
        return np.minimum(enable, 1.0)

    import ebb

    closure = ebb.closure

    def strait(block, dt, region, incident, mode, diag, sections):
        for trial in ("straining", "reduced", "tidal", "counterflow", "strain"):
            if trial in flags:
                mode = mode.replace("surface", trial)
        if "both" in flags:
            mode = mode.replace("surface", "both")
        if "bed" in flags:
            mode += "-bed"
        if "interface" in flags:
            mode += "-interface"
        return closure(block, dt, region, incident, mode, diag, sections)

    from contextlib import nullcontext

    import benicia

    state = {}

    def initial(self, sac, sjr):
        # Compress the initial salt distribution in high flow. The
        # first day belongs to spin-up, four days before scoring starts.
        q = float(np.mean(sac + sjr)) - 145.0
        reference = 300.0 if "dry" in flags else 600.0
        exponent = 1 / 7 if "short" in flags else 1 / 3
        state["initial_front_km"] = 46.5 * (reference / max(q, reference)) ** exponent
        return state["initial_front_km"]

    start = (
        patch.object(benicia.Trial, "initial_intrusion", initial, create=True)
        if "init" in flags
        else nullcontext()
    )
    with (
        start,
        patch.object(ebb, "closure", strait),
        patch.object(season, "source", source),
        patch.object(flushing, "inventory", exchange),
    ):
        r = season.run(
            p,
            "base" if method == "base" else CURRENT,
            buoyancy=adjust,
            stirring_share=stirring_share,
        )
    r.update(state)
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["bay"]:
        r = run(p, method)
        print(method, p, [round(v["rmse"]) for v in r["all"].values()], flush=True)
        save(f"bay_{method}_{p}", r)
