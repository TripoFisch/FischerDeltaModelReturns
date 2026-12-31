"""Blind calculations of velocities followed by paired scoring at the support clock."""
from pathlib import Path
import json
import sys

import numpy as np

import column
import split
from contrast import L, P, CLOCK, build
from exchange_modes import GRADIENTS, manufactured, momentum, sample, vector


ORIGINS = ("raw", "sturgeon")


def read(path):
    return json.loads(path.read_bytes())


def complex_vector(data):
    return data[..., 0] + 1j*data[..., 1]


def make_context(root, site, physical):
    meta = read(L/"flowpack.json")[site]
    with np.load(root.parent/"layers219/vectors.npz") as vectors:
        at = np.searchsorted(vectors["grid"], CLOCK[::8])
        assert np.array_equal(vectors["grid"][at], CLOCK[::8])
        current = np.stack([complex_vector(vectors[site+"_"+o][at]) for o in ORIGINS], axis=1)
        tide = column.anomaly(vectors[site+"_level"])[at]
    axis = complex_vector(column.reference(meta))
    sensor = meta["deployment"]["measured_depth"] + tide
    y = column.sigma(meta, sensor)
    primary = int(meta["realtime"])-1
    section = read(L/"sections.json")["sections"][site]
    band = read(L/"split.json")[site]
    periods = column.groups(vector(current[:, 1]), column.reference(meta))
    eligible = periods["all"]
    cut = np.arange(len(at)) < (len(at)+84)//2
    periods["early"], periods["late"] = eligible & cut, eligible & ~cut
    periods["reversal"] |= np.r_[False, periods["reversal"][:-1]]
    exact = physical["good"][::8] & np.isfinite(physical["slow"][::8]).all(1)
    keep = {k: ok & exact for k, ok in periods.items()}
    keep["fallback"] = eligible
    return dict(site=site, meta=meta, current=current, tide=tide, sensor=sensor,
                primary=primary, y=y, axis=axis, section=section, at=at, band=band,
                physical=physical, keep=keep)


def geometry(ctx, width):
    band = ctx["band"]["strip"+str(width)]
    assert band["exploratory_active"]
    classes = band["classes"]
    z = np.array(classes["mean_depth_m"])
    w = np.array(classes["area"])
    z *= ctx["meta"]["mesh"]["depth_m"]/(w @ z)
    section = ctx["section"][str(width)]
    span = section["sampled_strips"]*4.
    latitude = section["station"][1]
    position = classes["class_at_sensor"]
    summary = dict(strict=band["strict_active"], support=classes["measured"],
                   class_id=position, inherited_m=z.tolist(), width_m=span,
                   width_fraction=w.tolist(), min_depth_m=float(z.min()+min(ctx["tide"])))
    return (ctx["current"], w, z, ctx["tide"], span, ctx["axis"], latitude), position, summary


def calculate(ctx, width):
    args, class_id, report = geometry(ctx, width)
    _, w, z, tide, span, _, _ = args
    out = {}
    for i, parent in enumerate(ORIGINS):
        U = ctx["current"][:, i]
        prior, peak = split.pair(vector(U), z, tide, w, span, shear=.01)
        local = complex_vector(prior[:, class_id])
        report[parent+"_band_residual"] = peak
        out[parent] = dict(mean=U[:, None]+0*ctx["y"],
                           log=complex_vector(column.analytic(vector(U), ctx["sensor"], ctx["y"], .001)),
                           band=complex_vector(column.analytic(vector(local), ctx["sensor"], ctx["y"], .001)))
    peaks = []
    speeds = []
    for suffix, labels, n in (("", GRADIENTS, 1), ("_fine", ("friction", "measured"), 2)):
        states, residuals, speeds_here = momentum(*args, labels, ctx["physical"], substeps=n)
        peaks.append(float(residuals.max()))
        speeds.append(float(speeds_here.max()))
        for i, parent in enumerate(ORIGINS):
            for k, method in enumerate(labels):
                pair = states[:, i*len(labels)+k, 2*class_id:2*class_id+2]
                out[parent][method+suffix] = sample(pair, ctx["sensor"], ctx["y"])
                if n == 1 and method in ("measured", "friction"):
                    out[parent][method+"_piece"] = sample(pair, ctx["sensor"], ctx["y"], True)
    report.update(transport_residual_m2s=max(peaks), maximum_speed_ms=max(speeds))
    return out, report


def bootstrap(a, b, ok):
    use = ok & np.isfinite(a) & np.isfinite(b)
    if use.sum() < 24:
        return None
    # Keep all gaps in the window. Only skip the common spin-up.
    x = np.where(use, abs(a)**2, 0.)[84:]
    y = np.where(use, abs(b)**2, 0.)[84:]
    n = len(x)
    rng = np.random.default_rng(20261231)
    start = rng.integers(0, n, (2000, int(np.ceil(n/84))))
    length = np.full(start.shape[1], 84)
    length[-1] = n - (len(length)-1)*84

    def blocks(data):
        prefix = np.r_[0., np.cumsum(np.tile(data, 2))]
        return np.sum(prefix[start+length]-prefix[start], axis=1)
    count = blocks(use[84:].astype(int))
    k = count > 0
    delta = 100.*(np.sqrt(blocks(x)[k]/count[k])-np.sqrt(blocks(y)[k]/count[k]))
    return dict(pairs=int(use.sum()), delta=float(100*(np.sqrt(x.sum()/use.sum()) -
                                                      np.sqrt(y.sum()/use.sum()))),
                interval=np.percentile(delta, [2.5, 97.5]).tolist())


def evaluate(ctx, candidates, obs):
    p = ctx["primary"]
    keep = ctx["keep"]
    axis = ctx["axis"]
    pair = (column.bin_pair(vector(obs), keep)
            if ctx["meta"]["deployment"]["orientation"] == "down" else [])
    result = dict(bin=p+1, contrast=[q+1 for q in pair])
    for origin, outputs in candidates.items():
        scores = {}
        for label, pred in outputs.items():
            assert np.isfinite(pred[np.isfinite(obs)]).all()
            methods = {}
            for key, phase in keep.items():
                good = phase & np.isfinite(obs[:, p])
                a = pred[good, p]
                b = obs[good, p]
                value = dict(n=int(len(a)))
                if len(a) >= 24:
                    value["rmse"] = round(float(100*np.sqrt(np.mean(abs(a-b)**2))), 6)
                    if key in ("all", "reversal", "slack"):
                        value["direction_misses"] = int(np.sum(
                            np.real(a/axis)*np.real(b/axis) < 0))
                        value["bias_along"] = round(float(np.mean(np.real((a-b)/axis))*100), 6)
                        value["bias_left"] = round(float(np.mean(np.imag((a-b)/axis))*100), 6)
                methods[key] = value
            if pair:
                x, y = pair
                diff = (pred[:, x]-pred[:, y])-(obs[:, x]-obs[:, y])
                ok = np.isfinite(diff) & keep["all"]
                methods["vertical"] = dict(n=int(ok.sum()))
                if ok.sum() >= 24:
                    methods["vertical"]["rmse"] = round(float(100*np.sqrt(np.mean(abs(diff[ok])**2))), 6)
            scores[label] = methods
        result[origin] = scores

    def residual(o, key):
        return candidates[o][key][:, p]-obs[:, p]
    baseline = residual("sturgeon", "measured")
    result["comparison"] = dict(
        no_pressure=bootstrap(baseline, residual("sturgeon", "friction"), keep["all"]),
        raw_matched=bootstrap(baseline, residual("raw", "measured"), keep["all"]),
        sturgeon_mean=bootstrap(baseline, residual("sturgeon", "mean"), keep["all"]),
        raw_mean=bootstrap(baseline, residual("raw", "mean"), keep["all"]))
    return result


def observations(root, ctx):
    with np.load(root.parent/"layers219/vectors.npz") as source:
        result = complex_vector(source[ctx["site"]+"_measured"][ctx["at"]])
    return np.where(np.isfinite(ctx["y"]), result, np.nan)


def run(root):
    source, slopes = build(root)
    assert source == read(P/"contrast.json")
    result = {}
    assert manufactured()
    for site, forcing in slopes.items():
        ctx = make_context(root, site, forcing)
        cases = {w: calculate(ctx, w) for w in (1, 2)}
        obs = observations(root, ctx)
        result[site] = {}
        for w, (predicted, meta) in cases.items():
            score = evaluate(ctx, predicted, obs)
            result[site][w] = dict(section=meta, scores=score)
            print(site, w, score["sturgeon"]["measured"]["all"], flush=True)
    return result


if __name__ == "__main__":
    data, dest = map(Path, sys.argv[1:3])
    report = run(data)
    with dest.open("x") as f:
        json.dump(report, f, allow_nan=False)
        f.write("\n")
