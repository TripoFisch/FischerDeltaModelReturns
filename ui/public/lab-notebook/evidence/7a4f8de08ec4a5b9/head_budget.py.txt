"""Factor the complex flow error without modifying either forecast."""
from pathlib import Path
import json
import sys

import numpy as np

from fork_project import SITES as CODES
from get_meter import DATES, SITES, sha
from meter_audit import times, parse
from meter_phase import tide, PERIOD, MODES


def parts(measured, predicted, x, y):
    # measured = x * true_gain, predicted = y * model_gain
    err = predicted - measured
    row = dict(head_m=[abs(x), abs(y)], flow_m3s=[abs(measured), abs(predicted)],
               vector_error=abs(err), peak_offset_h=float(np.angle(predicted / measured) * PERIOD / (2 * np.pi)))
    if min(abs(x), abs(y)) < .01:
        row["weak"] = True
        return row
    a, b = measured / x, predicted / y
    values = {}
    for name, f in (("measured", 0.), ("midpoint", .5), ("model", 1.)):
        h = ((1 - f) * a + f * b) * (y - x)
        g = (f * x + (1 - f) * y) * (b - a)
        assert abs(h + g - err) <= 1.e-9
        values[name] = dict(head=[h.real, h.imag], transfer=[g.real, g.imag],
                            head_on_error=(h * err.conjugate()).real / abs(err) if err else None)
    # A 1 cm perturbation of the observed complex elevation in any direction
    # shifts this diagnostic by at most |b| times that amount.
    remaining = abs(b * x - measured)
    row.update(weak=False, parts=values, remaining=remaining, bound_m3s=.01 * abs(b),
               half=bool(remaining <= .5 * abs(err)), worse=bool(remaining > abs(err)))
    return row


def sources(z, j):
    return {"local": z[j], "common": .5 * (z[0] + z[1]), "difference": z[0] - z[1]}


def review(src, folder, pins):
    out = {}
    for date in DATES:
        case = out[date] = {}
        p = src / (date + ".json")
        assert sha(p) == pins["pages"][p.name]["sha256"]
        t = times(date)
        series, _ = parse(json.loads(p.read_bytes()), t)
        with np.load(folder / (date + ".npz"), allow_pickle=False) as f:
            np.testing.assert_array_equal(t, f["t"])
            ix = [list(CODES).index(s) for s in SITES]
            for j, site in enumerate(SITES):
                valid = np.isfinite(series[site, 20] + series[site, 21] + series["SUT", 1] + series["SSS", 1])
                station = case[site] = {}
                for band, selection, need in [("all", slice(None), 1008), ("week1", slice(0, 672), 504),
                                                ("week2", slice(672, None), 504)]:
                    ok = np.flatnonzero(valid[selection]) + (selection.start or 0)
                    row = station[band] = dict(n=len(ok))
                    if len(ok) < need:
                        continue
                    x = sources([tide(t[ok], series[s, 1][ok]) for s in SITES], j)
                    q = tide(t[ok], series[site, 20][ok])
                    for m in MODES:
                        w = f[m][ok]
                        y = sources([tide(t[ok], w[:, k, 1]) for k in ix], j)
                        r = tide(t[ok], w[:, ix[j], 0])
                        row[m] = {k: parts(q, r, x[k], y[k]) for k in x}
    return out


if __name__ == "__main__":
    pins = json.loads(Path(sys.argv[3]).read_bytes())
    print(json.dumps(review(Path(sys.argv[1]), Path(sys.argv[2]), pins), indent=1, allow_nan=False))
