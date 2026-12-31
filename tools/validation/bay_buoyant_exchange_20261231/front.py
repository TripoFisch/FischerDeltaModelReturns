"""Local density departures from the tide, tested with and without feedback."""
from pathlib import Path
import json
import sys

import numpy as np

from contrast import P, L, build
from exchange_modes import G, RHO, link, momentum, prepare, sample
from pressure import (ORIGINS, bootstrap, evaluate, geometry, make_context,
                      observations, read)
import sections


LABELS = ("friction", "measured", "front", "reverse", "flush", "overturn",
          "signed", "combined")


def centroid(ctx, width, bed):
    band = ctx["band"]["strip"+str(width)]["classes"]
    source = ctx["section"][str(width)]
    cross = source["sign"]*np.arange(float(source["offset_minmax_m"][0]),
                                      float(source["offset_minmax_m"][1])+1., 4.)
    ids = bed > band["threshold_m"]
    assert len(bed) == len(cross)
    assert np.allclose([bed[~ids].mean(), bed[ids].mean()], band["mean_depth_m"])
    return cross[ids].mean() - cross[~ids].mean()


def transverse(delta, h, distance):
    """Integrate hydrostatics at matched elevations over the common water column."""
    depth = np.minimum(np.outer(h, [.25, .75]).ravel(), h[0])
    upper = np.minimum(depth[None, :], .5*h[:, None])
    lower = depth[None, :] - upper
    integrated = (delta[:, 0:1]*upper[0] + delta[:, 1:2]*lower[0] -
                  delta[:, 2:3]*upper[1] - delta[:, 3:4]*lower[1])
    return (G/RHO) * integrated / distance


class Front:
    def __init__(self, ctx, width, distance, labels):
        args, self.band, _ = geometry(ctx, width)
        _, self.w, _, _, self.span, self.axis, _ = args
        self.dy = distance
        assert abs(distance) >= .1*self.span
        self.slopes = prepare(ctx["physical"], ["friction" if key == "friction"
                                                 else "measured" for key in labels])
        self.names = labels*len(ORIGINS)
        self.state = np.zeros((len(self.names), 4))
        self.vertical = np.zeros((len(self.slopes), len(self.names)))
        self.passive = np.tile(self.slopes, (1, len(ORIGINS), 2))
        self.peak = np.zeros(len(self.names))
        self.residual = np.zeros(len(self.names))

        def active(*modes):
            return np.isin(self.names, modes)[:, None]
        self.flush = active("flush", "combined")
        self.sign = active("front", "flush", "combined").astype(int)-active("reverse")
        self.convective = active("overturn", "signed", "combined")
        self.signed = active("signed", "combined")

    def forces(self, clock, prior, area, h, mixing, pressure, lateral, lengths, dt):
        work = prior/self.axis
        diff = self.state[:, 1::2] - self.state[:, 0::2]
        # Reduced-gravity exchange at destabilization. The stable branch
        # modifies turbulent exchange only, leaving the molecular floor.
        potential = .5*G/RHO*h*diff
        rich = np.maximum(potential, 0.)/np.maximum(
            abs(work[:, 1::2]-work[:, 0::2])**2, .001**2)
        floor = 2.e-5/h
        exchange = np.where(self.signed, floor+(mixing-floor)/(1.+4.*rich), mixing)
        exchange += self.convective*np.sqrt(np.maximum(-potential, 0.))
        scalar = np.repeat(np.eye(4)[None], len(prior), axis=0)
        link(scalar, 0, 1, area, dt*self.w[0]*exchange[:, 0])
        link(scalar, 2, 3, area, dt*self.w[1]*exchange[:, 1])
        for (i, j), overlap, rate in zip(((0, 2), (1, 2), (1, 3)), lengths, lateral):
            speed = abs(.5*(work[:, i].imag+work[:, j].imag))
            rate = rate + self.flush[:, 0]*speed*overlap/self.span
            link(scalar, i, j, area, dt*rate)
        speed = work.real - (work.real @ area / area.sum())[:, None]
        advected = self.state + dt*speed*self.passive[clock]
        advected -= (advected @ area / area.sum())[:, None]
        self.state = np.linalg.solve(scalar, advected[:, :, None])[:, :, 0]
        self.residual = np.maximum(self.residual, abs(self.state @ area))
        self.peak = np.maximum(self.peak, np.max(abs(self.state), axis=1))
        self.vertical[clock] = self.state[:, 2*self.band+1]-self.state[:, 2*self.band]
        side = transverse(self.state, h, self.dy)
        return pressure + self.sign*1j*self.axis*side, exchange


def calculated(ctx, width, bed):
    args, at, summary = geometry(ctx, width)
    dy = centroid(ctx, width, bed)
    summary["deep_minus_shallow_m"] = float(dy)
    if abs(dy) < .1*args[4]:
        return None, summary
    peaks = {}
    phases = {}
    result = {}
    for i, parent in enumerate(ORIGINS):
        result[parent] = dict(mean=ctx["current"][:, i, None]+0*ctx["y"])
        phases[parent] = {}
        peaks[parent] = {}
    for suffix, names, n in (("", LABELS, 1), ("_fine", ("front", "combined"), 2)):
        front = Front(ctx, width, dy, names)
        states, residuals, peaks_here = momentum(*args, names, ctx["physical"], substeps=n,
                                                 extension=front)
        assert np.isfinite(front.peak).all() and front.residual.max() < 1.e-9
        ref = ctx["physical"]["strat"][::8]
        keep = ctx["keep"]["all"] & np.isfinite(ref)
        for i, parent in enumerate(ORIGINS):
            for j, name in enumerate(names):
                k = i*len(names)+j
                tag = name+suffix
                result[parent][tag] = sample(states[:, k, 2*at:2*at+2], ctx["sensor"], ctx["y"])
                peaks[parent][tag] = dict(transport_m2s=float(residuals[k]),
                                          density_kg_m2=float(front.residual[k]),
                                          speed_ms=float(peaks_here[k]),
                                          flag=bool(peaks_here[k] > 3.),
                                          anomaly_kg_m3=float(front.peak[k]))
                contrast = front.vertical[::8, k]
                a, b = contrast[keep], ref[keep]
                phases[parent][tag] = dict(
                    n=int(keep.sum()), observed_mean=float(b.mean()), mean=float(a.mean()),
                    rms=float(np.sqrt(np.mean((a-b)**2))), negative=int(np.sum(a < 0.)),
                    correlation=(float(np.corrcoef(a, b)[0, 1]) if a.std()*b.std() > 0. else None))
    summary.update(peaks=peaks, regional_density=phases)
    return result, summary


def synthetic():
    # Uniform departures cancel even across dissimilar layer interfaces.
    h = np.array([8., 15.])
    u = np.ones((1, 4))
    assert not transverse(u, h, 10.).any()
    u[0, :2] = 2.
    a = transverse(u, h, 10.)
    assert np.allclose(a, -transverse(u, h, -10.))
    assert np.all(a > 0.) and np.isclose(a.max(), 8.*G/(RHO*10.))
    return True


def contrast_score(ctx, data, obs):
    i = ctx["primary"]
    control = data["sturgeon"]["measured"][:, i]-obs[:, i]
    paired = ctx["keep"]["all"]
    output = {}
    for label in LABELS[2:]:
        e = data["sturgeon"][label][:, i]-obs[:, i]
        raw = data["raw"][label][:, i]-obs[:, i]
        output[label] = dict(pressure=bootstrap(e, control, paired),
                             matched_raw=bootstrap(e, raw, paired))
    return output


def run(root):
    report, slopes = build(root)
    assert report == read(P/"contrast.json")
    assert synthetic()
    info = read(L/"flowpack.json")
    study, beds = sections.load(root, root.parent/"layers219", info)
    assert json.loads(json.dumps(study)) == read(L/"sections.json")
    base = read(P/"pressure.json")
    result = {}
    for site, forcing in slopes.items():
        ctx = make_context(root, site, forcing)
        trials = {w: calculated(ctx, w, beds[site, w][0]) for w in (1, 2)}
        obs = observations(root, ctx)
        result[site] = {}
        for w, (data, section) in trials.items():
            result[site][w] = row = dict(section=section)
            if data is None:
                continue
            score = evaluate(ctx, data, obs)
            for origin in ORIGINS:
                for method in ("mean", "friction", "measured"):
                    assert score[origin][method] == base[site][str(w)]["scores"][origin][method]
            row.update(scores=score, differences=contrast_score(ctx, data, obs))
            print(site, w, section["deep_minus_shallow_m"], flush=True)
    return result


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:3])
    with_report = run(root)
    with dest.open("x") as f:
        json.dump(with_report, f, allow_nan=False)
        f.write("\n")
