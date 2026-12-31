"""Keep the 24-hour source estimate distinct from transport and measurement error."""
import json
import math
from pathlib import Path
import sys

import numpy as np

import floods as f
import routing as old
import screen
import waves

NAMES = ("aligned", "balance", "ratio", "local", "distributed")


def cascade(x, u, m):
    """Keep one day before and three days after the trigger after the earlier delay."""
    z = x[:-9*m]-u
    if m == 1:
        y, r = old.route(z, 2)
    else:
        a = math.exp(-1/(2*m))
        y = np.empty_like(z)
        first, second = 0., 0.
        for i, value in enumerate(z):
            first = a*first+(1-a)*value
            second = a*second+(1-a)*first
            y[i] = second
        r = 3600/m * (math.fsum(z-y) - (first+second)*a/(1-a))
    return y[-96*m:]+u, r


def adjustments(up, outlet, prior, extra):
    """Return source rates. prior contains 24h of strictly pre-trigger downstream flow."""
    n = len(prior)
    if len(up) != len(outlet) or len(up) != 4*n or n < 1 or extra < 0:
        raise ValueError("Input interval or area ratio mismatch")
    gain = prior-outlet[:n]
    aligned = float(np.median(gain))
    constant = np.full_like(outlet, aligned, dtype=float)
    yield "aligned", constant
    yield "balance", np.full_like(outlet, float(np.mean(gain)), dtype=float)
    base = float(outlet[:n].sum())
    if base > 0:
        ratio = min(1+extra, max(0., float(prior.sum())/base))
        yield "ratio", (ratio-1)*outlet
    else:
        yield "ratio", constant
    for name, q in (("local", outlet), ("distributed", (up+outlet)/2)):
        source = extra*q
        yield name, source+float(np.mean(gain-source[:n]))


def simulate(up, prior, u, b, m, geom, n, extra):
    """Run hosts with pre-trigger water information only."""
    q, r = cascade(up, u, m)
    sections = tuple(waves.section(geom["fits"][s], "shelf") for s in f.SITES)
    spatial, residual, _ = waves.solve(up, 3600/m, sections, geom["length"], n)
    for name, host, resid in (("cascade", q, r), ("shelf", spatial[-96*m:], residual)):
        if name == "shelf":
            raw = host[-72*m:]+b-u
            yield name, np.maximum(0., raw), resid, float(np.maximum(0., -raw).sum()*3600/m), {}
        for method, addition in adjustments(up[-96*m:], host, prior, extra):
            source = addition[-72*m:]
            routed = host[-72*m:]
            adjusted = routed+source
            y = np.maximum(0., adjusted)
            clip = float(np.maximum(0., -adjusted).sum()*3600/m)
            error = math.fsum(y-routed-source)*3600/m-clip
            if abs(error)+abs(resid) >= 1e-5:
                raise ArithmeticError("Water account did not close")
            flags = dict(sourceVolume=math.fsum(source)*3600/m, outletResidual=error,
                         baseVolume=(b-u)*72*3600)
            yield name+"_"+method, y, resid, clip, flags


def evaluate(event, m, geom, n, extra):
    date, (x, y) = event
    prior = y[24*m:48*m].copy()

    def model(up, u, b, step):
        return simulate(up, prior, u, b, step, geom, n, extra)

    return f.event(date, x, y, m, model)


def report(rows):
    if not rows:
        return {}
    scores = f.compare(rows)
    for k, v in scores.items():
        if "_" not in k:
            continue
        v["againstCascade"] = screen.versus(rows, k, "cascade")
        sample = [r["methods"][k] for r in rows]
        v["absSource"] = float(np.mean([abs(x["sourceVolume"]) for x in sample]))
        v["maxJointResidual"] = max(abs(x["balance"])+abs(x["outletResidual"]) for x in sample)
    return scores


def screen_water(runs, geometry, label, extra):
    output = {}
    for n, m in ((32, 1), (16, 1), (64, 1), (32, 4)):
        if m not in runs:
            continue
        rows = [evaluate(e, m, geometry, n, extra) for e in runs[m]]
        key = f"{label}_{n}_{m}"
        output[key] = report(rows)
        if n == 32:
            for row in rows:
                for control in ("hold", "store", "fixed"):
                    del row["methods"][control]
            output[key+"_events"] = rows
    return output


def settings(path):
    v = Path(__file__).resolve().parents[1]
    geometry = json.loads((v/"cache_geometry_20261231/geometry.json").read_bytes())
    a, b = json.loads(path.read_bytes())
    if (a["site"], b["site"]) != f.SITES:
        raise ValueError("Unexpected metadata stations")
    return v, geometry, b["areaMi2"]/a["areaMi2"]-1


def main(root, db, metadata, dest):
    v, geom, extra = settings(metadata)
    earlier = json.loads((v/"cache_archive_20261231/early.json").read_bytes())
    passage = json.loads((v/"cache_passage_20261231/result.json").read_bytes())
    cases, receipt = screen.archive(root/"records", "early", earlier)
    published = screen.passages(db, passage)
    f.write(dest, dict(receipt=receipt, areaRatio=extra, **screen_water(cases, geom, "early", extra),
                       **screen_water({1:published}, geom, "prior", extra)))


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:]))
