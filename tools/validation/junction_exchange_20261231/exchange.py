"""Offline passive-tracer routing test using only the two archived model fields.

All concentrations are cross-section conductivity proxies, not salt mass.
No downstream field is overwritten and the alternatives are not recursive.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

from fdmr_runner.cycle_fields import read_days
from fdmr_runner.ledger import stamp

DAY = 86400
STEP = 900
ISSUE = 1798679700
PUBLISHED = 1798683881  # Same publication receipt for both versions.
NODES = (121, 213, 86)
SCENARIOS = ("midpoint", "crossing", "aligned", "storage")


def load_versions(root):
    for model, path in (("reference", root), ("sturgeon", root/"versions/ours")):
        index = json.loads((path / "index.json").read_bytes())
        g = json.loads((path / "geometry/delta.json").read_bytes())
        r = next(r for r in index["reaches"] if r["id"] == "delta")
        axis = r["time"]
        assert stamp(index["now"]) == ISSUE and axis["step_s"] == STEP
        assert r["elements"] == len(g["elements"]) == len(g["lines"])
        cols = [i for i, ch in enumerate(g["elements"]) if {ch["up"], ch["down"]}.intersection(NODES)]
        records = [(g["elements"][i], np.array(g["lines"][i])) for i in cols]
        t0, dt, flow = read_days(path, "delta", axis["days"], ["flow_up", "flow_down"], "flow", cols)
        q0, dq, quality = read_days(path, "delta", axis["days"], ["ec"], "quality", cols)
        assert t0 == q0 and dt == dq == STEP
        ec = quality["ec"]
        t = np.arange(len(ec)) * dt + t0
        use = (t >= ISSUE - 25*3600) & (t <= PUBLISHED + 14*DAY)
        fields = [m[use] for m in [flow["flow_up"], flow["flow_down"], ec]]
        assert all(np.isfinite(m).all() for m in fields) and np.min(fields[-1]) >= 0
        manifest = {}
        for p in [path / "index.json", path / "geometry/delta.json"] + [
                path / "delta" / (d + suffix) for d in axis["days"]
                for suffix in (".fdf", ".quality.fdf")]:
            manifest[str(p.relative_to(path))] = hashlib.sha256(p.read_bytes()).hexdigest()
        yield model, index["model_version"], manifest, records, t[use], fields


def assemble(node, records, fields):
    """Positive means going into the junction. Direction vector points outward."""
    up, down, ec = fields
    branches, inward, tracer, vectors = [], [], [], []
    for i, (ch, points) in enumerate(records):
        if node not in (ch["up"], ch["down"]):
            continue
        reverse = ch["down"] == node
        line = points[::-1] if reverse else points
        d = (line[1:] - line[0]) * [np.cos(np.deg2rad(line[0, 1])), 1] * 111200
        # Ignore short endpoint snapping. Use the direction over the first 100 m.
        length = np.linalg.norm(d, axis=1)
        idx = int(np.argmax(length >= 100)) if max(length) >= 100 else int(np.argmax(length))
        assert length[idx] > 0
        vectors.append(d[idx] / length[idx])
        branches.append(ch["id"])
        inward.append(down[:, i] if reverse else -up[:, i])
        tracer.append(ec[:, i])
    vectors = np.array(vectors)
    alignment = -vectors @ vectors.T
    return branches, np.array(inward).T, np.array(tracer).T, alignment


def exchange(rate, concentration, seconds, strategy, alignment, capacity, memory):
    """Route matched volumes. Diagnose excess on either side without inventing lateral chemistry."""
    a, b = np.maximum(rate, 0) * seconds, np.maximum(-rate, 0) * seconds
    a_sum, b_sum = a.sum(), b.sum()
    water = min(a_sum, b_sum)
    gap = abs(a_sum - b_sum)
    if water == 0:
        return memory, 0., b*0, b*0, gap, 0.
    supply, demand = a * (water / a_sum), b * (water / b_sum)
    load = supply @ concentration
    before = memory
    if strategy == "aligned":
        # Route the straightest available pair first, capped at both capacities.
        remaining = demand.copy()
        export = np.zeros_like(demand)
        order = sorted(itertools.product(np.flatnonzero(a), np.flatnonzero(b)),
                       key=lambda ij: -alignment[ij])
        for i, j in order:
            parcel = min(supply[i], remaining[j])
            supply[i] -= parcel
            remaining[j] -= parcel
            export[j] += parcel * concentration[i]
        assert np.abs(remaining).sum() <= 1e-10 * water
    else:
        mean = load / water
        if strategy == "storage":
            # Exact well-mixed reservoir under piecewise constant concentration.
            fraction = -np.expm1(-water / capacity)
            memory = before + fraction * (mean - before)
            mean = mean - (mean - before) * fraction / (water / capacity)
        export = demand * mean
    assert export.min() >= -1e-8
    assert (export <= demand * max(concentration.max(), before) + 1e-7).all()
    assert (export >= demand * min(concentration.min(), before) - 1e-7).all()
    residual = abs(load - export.sum() - capacity * (memory - before))
    return memory, load, export, demand, gap, residual


def segments(q, ec, split):
    """Interpolated reversal fractions within each stored interval."""
    for k, (left, right) in enumerate(zip(q[:-1], q[1:])):
        rev = left * right < 0
        stops = sorted(set([0., 1.] + (left[rev] / (left[rev] - right[rev])).tolist())) if split else [0., 1.]
        for x, y in zip(stops, stops[1:]):
            mid = (x + y) / 2
            yield k, left + mid * (right - left), ec[k] + mid * (ec[k+1] - ec[k]), (y - x) * STEP


def routing(t, q, ec, alignment, strategy):
    prior = q[t < ISSUE]
    capacity = float(np.median(np.abs(prior).sum(axis=1)) * STEP / 2)
    assert capacity > 0
    memory = float(ec[0].mean())
    demands = np.zeros((len(t)-1, q.shape[1]))
    exports = np.zeros_like(demands)
    sources = np.zeros(len(t)-1)
    gap = errors = multiple = simultaneous = 0.
    for k, rates, values, seconds in segments(q, ec, strategy != "midpoint"):
        memory, load, sent, volume, unmatched, residual = exchange(
            rates, values, seconds, strategy, alignment, capacity, memory)
        if t[k] < PUBLISHED:
            continue
        gap += unmatched
        errors += residual
        both = (rates > 0).any() and (rates < 0).any()
        simultaneous += seconds * both
        multiple += seconds * ((rates > 0).sum() > 1 and (rates < 0).sum() > 1)
        demands[k] += volume
        exports[k] += sent
        sources[k] += load
    return dict(capacity_m3=capacity if strategy == "storage" else 0.,
                multi_in_multi_out_hours=multiple/3600, mixed_hours=simultaneous/3600,
                mismatch_fraction=gap/(gap + 2*demands.sum()),
                closure_fraction=errors/sources.sum()), demands, exports


def reversal_times(t, q):
    nonzero = np.nonzero(q)[0]
    changes = q[nonzero][:-1] * q[nonzero][1:] < 0
    left, right = nonzero[:-1][changes], nonzero[1:][changes]
    return t[left] + (t[right] - t[left]) * q[left] / (q[left] - q[right])


def analysis(node, records, t, fields):
    ids, q, ec, alignment = assemble(node, records, fields)
    post = t >= PUBLISHED
    target = t[:-1] >= PUBLISHED
    week2 = t[:-1] >= PUBLISHED + 7*DAY
    crossings = {i:reversal_times(t[post], q[post,j]) for j,i in enumerate(ids)}
    output = dict(branches={}, methods={})
    post_times = t[post]
    for j,i in enumerate(ids):
        offsets = {}
        for h in ids:
            if h==i or not len(crossings[h]) or not len(crossings[i]):
                continue
            diff = crossings[h][:,None] - crossings[i][None,:]
            minutes = diff[np.argmin(abs(diff), axis=0), np.arange(len(crossings[i]))] / 60
            offsets[str(h)] = dict(median_min=float(np.median(minutes)),
                                   median_abs_min=float(np.median(abs(minutes))))
        # Truncate at an integer number of complete local reversal cycles.
        times = crossings[i]
        cov = None
        if len(times) >= 3:
            sl = (post_times >= times[0]) & (post_times < times[2*((len(times)-1)//2)])
            flow, tracer = q[post,j][sl], ec[post,j][sl]
            cov = float(np.mean((flow-flow.mean()) * (tracer-tracer.mean())))
        output["branches"][str(i)] = dict(reversals=len(times), offset_to_other=offsets,
                                           inward_covariance=cov)
    for mode in SCENARIOS:
        checks, water, load = routing(t, q, ec, alignment, mode)
        assert checks["closure_fraction"] < 1.e-9
        output["methods"][mode] = checks
        if mode == "midpoint":
            baseline = load
        for j,i in enumerate(ids):
            row = output["branches"][str(i)]
            for label, index in (("all",target), ("second_week",week2)):
                ref = baseline[index,j].sum()
                row.setdefault(label,{})[mode] = dict(export_m3=float(water[index,j].sum()),
                    export_ec_m3=float(load[index,j].sum()),
                    change=float(load[index,j].sum() / ref - 1) if ref > 0 else None,
                    absolute_change=float(np.abs(load[index,j] - baseline[index,j]).sum() / ref) if ref > 0 else None)
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cycle",type=Path)
    p.add_argument("destination",type=Path)
    args = p.parse_args()
    out = dict(origin=ISSUE, public=PUBLISHED, models={})
    for model, revision, inputs, records, t, fields in load_versions(args.cycle):
        if "first_post" in out:
            assert out["first_post"] == int(t[t>=PUBLISHED][0]) and out["last_post"] == int(t[-1])
        out["first_post"], out["last_post"] = int(t[t>=PUBLISHED][0]), int(t[-1])
        result = {str(n):analysis(n, records, t, fields) for n in NODES}
        out["models"][model] = dict(version=revision, sha256=inputs, junctions=result)
    args.destination.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
