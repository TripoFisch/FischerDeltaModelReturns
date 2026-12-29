"""Replay absolute and signed forecasts after moving a virtual receipt cutoff."""

import numpy as np
from engine import TRAIN, N, last

from clocks import entire, matrices
from stage import generation, measures, predicted


def run(w, k):
    prior = predicted("clocks", k)
    earlier = predicted("reservoir", k)
    info = {}
    fields = {f: {} for f in measures(w) if f != "mid"}
    fields["velocity"]["lunar"] = prior["velocity"]["lunar"]
    for lag in (0, 1, 6, 24):
        label = "h" + str(lag)
        m = N - 4 * lag
        row = {
            g: x.copy()
            for g, x in w.items()
            if g in ("flow", "upper", "bottom", "jump", "t")
        }
        for key in ("flow", "upper", "bottom", "jump"):
            row[key][m:] = np.nan
        A = matrices(row)[0]
        q = measures(row)
        age = {}
        for f, y in q.items():
            if f == "mid":
                continue
            x = entire(A, y)
            age[f] = int(
                (N - np.flatnonzero(np.isfinite(y.reshape(N, -1)).all(1))[-1]) * 15
            )
            if lag == 0:
                np.testing.assert_allclose(prior[f]["local_stress"], x[N:], atol=1.0e-8)
            fields[f]["control_" + label] = x[N:]
            fields[f]["held_" + label] = last(y)
            if f not in ("lower", "upper"):
                continue
            v = x[N:]
            d = y - x[:N]
            b = np.column_stack([np.ones(N), (TRAIN - 14 * 24 + lag) / 24.0])
            keep = np.isfinite(d)
            intercept, slope = np.linalg.lstsq(b[keep], d[keep], rcond=None)[0]
            closing = d[m - 100 : m]
            shift = np.nanmean(closing) if np.isfinite(closing).sum() >= 50 else 0.0
            agreed = (
                np.sign(shift) * min(abs(shift), abs(intercept))
                if shift * intercept > 0
                else 0.0
            )
            t = (TRAIN + lag) / 24.0
            expiry = 7 * (1 - np.exp(-t / 7))
            shared = v + agreed + slope * expiry
            z = d[:m]
            halves = 0.0
            if np.isfinite(z[-672:]).any() and np.isfinite(z[:-672]).any():
                halves = (np.nanmean(z[-672:]) - np.nanmean(z[:-672])) / (m / 192.0)
            arms = {
                "level": v + agreed,
                "drift": v + slope * expiry,
                "slope": shared,
                "transient": shared + (shift - agreed) * np.exp(-t * 24.0 / 24.8412),
                "halves": v + agreed + halves * expiry,
            }
            for tag, a in arms.items():
                fields[f][tag + "_" + label] = np.clip(a, 1.0, 60000.0)
            if lag == 0:
                for tag, base in [("slope", "slope"), ("level", "agreed")]:
                    np.testing.assert_allclose(
                        fields[f][tag + "_" + label], earlier[f][base], atol=1.0e-8
                    )
        info[label] = age
        if "delta" in fields:
            for tag, a in fields["lower"].items():
                if tag.endswith("_" + label) and not tag.startswith(
                    ("held", "control")
                ):
                    fields["delta"][tag] = a - fields["upper"][tag]
    return fields, info


if __name__ == "__main__":
    generation("delayed", run)
