"""Quadratic reconstruction of paired stage error at an arbitrary fixed inlet support."""
import numpy as np

from inlet_inputs import CASES, MODELS, BANDS, SITES, inlet_tables, save, surveys

Laws = ("distance", "inertia", "friction", "distributed")


def curves():
    weights, obs = inlet_tables()
    # The expectation of (a + w b)^2 is a degree-two polynomial even after
    # demeaning because each same-date observation mask is kept fixed.
    anchor = ("exterior", "profile", "interior")
    P = np.vander([weights[k] for k in anchor], 3, increasing=True)
    polynomials = {}
    worst = 0.
    for case in CASES:
        for site in SITES:
            for band in BANDS:
                for mode in ("all", "hourly"):
                    for arm in MODELS:
                        recorded = {}
                        sizes = set()
                        for k in weights:
                            s = obs[case][k][site][band]["by_arm"][arm]
                            if mode == "hourly":
                                s = s["hourly"]
                            sizes.add(s["n"] if mode == "hourly" else s["pairs"])
                            recorded[k] = s["rmse"]
                        assert len(sizes) == 1
                        b = np.linalg.solve(P, np.square([recorded[k] for k in anchor]))
                        assert b[2] > -1.e-9
                        for k in ("minus50", "plus50"):
                            gap = abs(estimate(b, weights[k]) - recorded[k])
                            assert gap < 1.e-6
                            worst = max(worst, gap)
                        polynomials[case, site, band, mode, arm] = b
    return polynomials, worst


def estimate(b, w):
    value = b[0] + w*(b[1]+w*b[2])
    assert value >= -1.e-10
    return float(np.sqrt(max(value, 0.)))


def splits(geometry, delta):
    edge, B, A, R, point = geometry
    ds = np.diff(edge)
    total = (B*ds).sum()
    downstream = (total-np.cumsum(B*ds)+.5*B*ds)/total
    friction = 1./(A*A*R**(4./3.))
    def fraction(density):
        resistance = np.r_[0., np.cumsum(ds*density)]
        return np.interp(point+delta, edge, resistance)/resistance[-1]
    return dict(distance=fraction(1.), inertia=fraction(1./A),
                friction=fraction(friction), distributed=fraction(friction*downstream**2))


def main():
    table, check = curves()
    survey, detail, scores = {}, {}, {}
    for label, (geometry, proof) in surveys():
        survey[label] = proof
        if geometry is None:
            continue
        for delta in (-50, 0, 50):
            key = label + "_" + str(delta)
            weights = splits(geometry, delta)
            survey[label].setdefault("positions", {})[delta] = weights
            out = scores[key] = {}
            for law, weight in weights.items():
                results = out[law] = {}
                for site in SITES:
                    station = results[site] = {}
                    for arm in MODELS:
                        cmp = station[arm] = {}
                        for mode in ("all","hourly"):
                            for band in BANDS:
                                def values(a):
                                    return np.array([estimate(table[c,site,band,mode,a], weight)
                                                     for c in CASES])
                                y = values(arm)
                                prior = values("base")
                                veto = y>1.05*prior
                                cmp[band+"_"+mode] = [y.mean(), int((y<prior-1.e-10).sum()),
                                                       int(veto.sum()), float(max(y/prior)-1.)]
                                if label in ("center-1.0", "fine", "nearest"):
                                    detail["/".join((key,law,site,arm,band,mode))] = y
        if label == "center-1.0":
            for law, by_site in scores[label+"_0"].items():
                print(law, [round(x,5) for x in survey[label]["positions"][0].values()],
                      [[round(by_site[s][a]["whole_all"][0], 5) for s in SITES] for a in MODELS])
    save("section-audit", dict(cases=CASES, arms=MODELS, skipped=[k for k,v in survey.items()
            if "positions" not in v], checks=2*len(table), max_ft=check, survey=survey))
    save("pressure-by-case", dict(cases=CASES, units="centered RMSE, feet", data=detail))
    save("pressure-summary", dict(fields=["mean_ft","wins","over_5pct","largest_fractional_loss"],
                                  results=scores))


if __name__ == "__main__":
    main()
