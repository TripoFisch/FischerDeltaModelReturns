"""Independent one- and two-bank implementation of the local exchange test."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from contrast import P, L, build
from exchange_modes import G, RHO, link, log_mean, prepare, sample, series
from front import LABELS, contrast_score, transverse
from pressure import ORIGINS, evaluate, make_context, observations, read
from quality import load_tables
from sections import Survey, DX, MSL
from split import flags


def banks(ctx, width, atlas, station, tables):
    band = ctx["band"]["strip"+str(width)]["classes"]
    section = ctx["section"][str(width)]
    x0, x1 = section["offset_minmax_m"]
    cross = np.arange(x0, x1+DX, DX)
    left = section["sign"]*cross
    shifted = left+section["centre_range_m"]*section["sign"]
    observed, origin = atlas.sample(station, shifted)
    measured = flags(tables, origin, observed)
    z = MSL - observed[:, 0]
    assert sha256(z.astype("<f8").tobytes()).hexdigest() == section["depth_checksum"]
    deep = z > band["threshold_m"]
    side = left < left[deep].mean()
    margins = [~deep & side, ~deep & ~side]
    if min(x.mean() for x in margins) < .1:
        margins = [~deep]
    masks = margins + [deep]
    assert np.all(np.sum(masks, axis=0) == 1)

    def means(v):
        return np.array([v[mask].mean() for mask in masks])
    depth = means(z)
    centers = means(left)
    share = np.mean(masks, axis=1)
    distances = centers[-1] - centers[:-1]
    sigma = means(observed[:, 1])
    coverage = means(measured)
    width_m = len(z)*DX
    location = np.flatnonzero(np.array(masks)[:, cross == 0].ravel())
    assert len(location) == 1
    distinct = depth[-1]-depth[:-1] > sigma[-1]+sigma[:-1]
    strict = (distinct.all() and coverage.min() >= .5
              and measured[cross == 0].all() and band["distinct"])
    report = dict(measured=coverage.tolist(), depths=depth.tolist(), uncertainty=sigma.tolist(),
                  resolved=distinct.tolist(), strict=bool(strict), center_m=centers.tolist(),
                  share=share.tolist(), width_m=width_m, class_id=int(location[0]),
                  spacing_pass=bool(abs(distances).min() >= .1*width_m))
    return report


def solve(ctx, plan, labels, substeps=1):
    """Solve all banks under one common, time-dependent flow constraint."""
    w = np.array(plan["share"])
    z = np.array(plan["depths"])
    z *= ctx["meta"]["mesh"]["depth_m"]/(z @ w)
    assert min(z)+min(ctx["tide"]) > 0
    spacing = np.array(plan["center_m"])
    span = plan["width_m"]
    axis = ctx["axis"]
    dt = 900./substeps
    lat = ctx["section"]["1"]["station"][1]
    rotation = 2.*7.292115e-5*np.sin(np.deg2rad(lat))
    clock = prepare(ctx["physical"], ["friction" if k == "friction" else "measured"
                                       for k in labels])
    slope = np.tile(clock, (1, len(ORIGINS), len(w)))
    prescribed = np.repeat(series(ctx["current"], substeps), len(labels), axis=1)
    levels = series(ctx["tide"][:, None], substeps)[:, 0]
    count = len(labels)*len(ORIGINS)
    bands = len(w)
    size = bands*2
    sensor = plan["class_id"]
    depth_ids = np.array([2*sensor, 2*sensor+1])
    output = np.zeros((len(ctx["current"]), count, 2), complex)
    prior = np.repeat(prescribed[0, :, None], size, axis=1)
    output[0] = prior[:, depth_ids]
    delta = np.zeros((count, size))
    identity = np.tile(np.eye(size), (count, 1, 1))
    peak = np.zeros((3, count))

    def active(*modes):
        return np.isin(labels*len(ORIGINS), modes)[:, None]
    feedback = (active("front", "flush", "combined", "weighted").astype(int)
                - active("reverse"))
    flush = active("flush", "combined", "weighted")
    signed = active("signed", "combined", "weighted")
    convective = signed | active("overturn")
    for stage in range(1, len(levels)):
        slot = (stage+substeps-1)//substeps
        h = z + levels[stage]
        area = np.repeat(w*h/2, 2)
        target = area.sum()*prescribed[stage]
        # Momentum and scalar coupling matrices are assembled independently.
        matrix = identity*(1.+1j*rotation*dt)
        scalar = identity.copy()
        ll = log_mean(.5*h)
        friction = np.abs(prior[:, 1::2])*.4/ll
        drag = (dt*friction)*(.4/ll)*2./h
        energy = .5*G/RHO*h*(delta[:, 1::2]-delta[:, ::2])
        shear2 = abs(prior[:, 1::2]-prior[:, ::2])**2
        stable = np.maximum(energy, 0.)/np.maximum(shear2, 1.e-6)
        mixing = (2.e-5/h + .1*friction/(log_mean(h)-ll)/(1.+4.*stable*signed)
                  + np.sqrt(np.maximum(-energy, 0.))*convective)
        for b in range(bands):
            i = 2*b
            matrix[:, i+1, i+1] += drag[:, b]
            rate = dt*w[b]*mixing[:, b]
            link(matrix, i, i+1, area, rate)
            link(scalar, i, i+1, area, rate)
        local = prior/axis
        for b in range(bands-1):
            # For the two unequal water columns exchange momentum only between
            # layers sharing a wet vertical interval.
            for m, n in ((0, 0), (1, 0), (1, 1)):
                i, j = 2*b+m, size-2+n
                wet = .5*max(0., min(h[b]*(m+1), h[-1]*(n+1))-max(h[b]*m, h[-1]*n))
                rate = .01*abs(prior[:, i]-prior[:, j])*wet/span
                extra = .5*abs(local[:, i].imag+local[:, j].imag)*wet/span
                link(matrix, i, j, area, dt*rate)
                link(scalar, i, j, area, dt*(rate + flush[:, 0]*extra))

        # Solve for density departures in the mean-flow frame.
        relative = local.real - (local.real @ area / area.sum())[:, None]
        rhs = delta + dt*relative*slope[slot]
        rhs -= (rhs @ area / area.sum())[:, None]
        delta = np.linalg.solve(scalar, rhs[:, :, None])[:, :, 0]
        slope_sum = slope[slot].copy()
        slope_sum[:, 1::2] += 2*slope_sum[:, 0::2]
        pressure = axis*G/(4*RHO)*np.repeat(h, 2)*slope_sum

        for b in range(bands-1):
            # Each bank has one neighbor. The deep column feels the average
            # of its two slopes or the specified area-weighted alternative.
            pair = [2*b, 2*b+1, size-2, size-1]
            across = transverse(delta[:, pair], h[[b, -1]], spacing[-1]-spacing[b])
            effect = feedback*1j*axis*across
            weight = np.where(active("weighted"), w[b]/w[:-1].sum(), 1./(bands-1))
            pressure[:, 2*b:2*b+2] += effect[:, :2]
            pressure[:, -2:] += weight*effect[:, -2:]

        rhs = np.ones((count, size, 2), complex)
        rhs[:, :, 0] = prior + dt*pressure
        response = np.linalg.solve(matrix, rhs)
        free, unit = response[:, :, 0], response[:, :, 1]
        impulse = (target-free@area)/(unit@area)
        prior = free + impulse[:, None]*unit
        peak = np.maximum(peak, [abs(prior @ area-target), abs(delta @ area),
                                 abs(prior).max(1)])
        if stage % (8*substeps) == 0:
            output[stage//(8*substeps)] = prior[:, depth_ids]
    assert np.isfinite(peak).all() and np.max(peak[:2]) < 1.e-9
    return output, peak


def assess(ctx, plan):
    if not plan["spacing_pass"]:
        return None
    out = {}
    widths = len(plan["share"])
    for i, parent in enumerate(ORIGINS):
        out[parent] = dict(mean=ctx["current"][:, i, None]+0*ctx["y"])
    peak = np.zeros(3)
    cases = [("", LABELS + ("weighted",), 1)]
    if widths == 3:
        cases.append(("_fine", ("combined",), 2))
    for suffix, names, n in cases:
        layers, values = solve(ctx, plan, names, n)
        peak = np.maximum(peak, values.max(axis=1))
        for i, parent in enumerate(ORIGINS):
            for j, label in enumerate(names):
                pair = layers[:, i*len(names)+j, :]
                out[parent][label+suffix] = sample(pair, ctx["sensor"], ctx["y"])
    plan.update(transport_m2s=float(peak[0]), density_kg_m2=float(peak[1]),
                speed_ms=float(peak[2]), flagged=bool(peak[2] > 3.))
    return out


def run(root):
    report, forcing = build(root)
    assert report == read(P/"contrast.json")
    source = read(P/"front.json")
    folder = root.parent/"layers219"
    ref = read(L/"sections.json")
    tables, _ = load_tables(folder)
    output = {}
    with ExitStack() as stack:
        atlas = Survey(folder, ref["provenance"], stack)
        for site, values in forcing.items():
            ctx = make_context(root, site, values)
            station = read(folder/(site+".json"))["stations"][0]
            output[site] = {}
            for w in (1, 2):
                plan = banks(ctx, w, atlas, station, tables)
                output[site][w] = item = dict(plan=plan)
                candidates = assess(ctx, plan)
                if candidates is None:
                    continue
                obs = observations(root, ctx)
                score = evaluate(ctx, candidates, obs)
                if len(plan["share"]) == 2:
                    old = source[site][str(w)]["scores"]
                    for parent in ORIGINS:
                        for k in LABELS:
                            assert score[parent][k] == old[parent][k], (site, w, parent, k)
                    item["replicated"] = True
                    continue
                item.update(scores=score, comparison=contrast_score(ctx, candidates, obs))
                print(site, w, "triple branch", flush=True)
    return output


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:3])
    response = run(root)
    with dest.open("x") as f:
        json.dump(response, f, allow_nan=False)
        f.write("\n")
