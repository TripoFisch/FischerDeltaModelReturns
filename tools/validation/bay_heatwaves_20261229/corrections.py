"""Keep weather corrections causal, including each prior proxy release."""

import numpy as np
from air_exchange import early, proxy
from heat_climate import background, daily

from archive_hw import BASE, DAY, get, read, save, scenarios
from heat_age import D, apply, heat, output, smooth
from stores import CLOCK, init


def taper(x):
    return 0.5 * x["alpha"][None, :, None, None] ** CLOCK


def adjusted(x, dev=None):
    launch = x["met"][:, :1]
    W = init(x)[0][:, :, -1:]
    if dev is None:
        dev = np.zeros_like(x["met"][:, 1:])
    raw = x["met"][:, 1:] + dev
    changed = smooth(raw) - smooth(x["met"][:, 1:])
    response = taper(x) * heat(changed, x)
    ref = smooth(W + (launch[:, None, :] - W) * x["alpha"][:, None] ** D)
    revised = response + (0.5 - taper(x)) * heat(smooth(raw)[:, None, :] - ref, x)
    return response, revised


def estimate(met):
    # For forecast i at lead d, only air proxies ending strictly before i.
    count = len(met)
    change = np.zeros((count, 14, 3))
    for d in D:
        errors = met[:-d, d] - met[d:, 0]
        for i in range(d + 4, count):
            r = errors[max(0, i - d - 14) : i - d]
            center = np.median(r)
            se = 1.4826 * np.median(abs(r - center)) / len(r) ** 0.5
            change[i, d - 1] = [
                center,
                r.mean(),
                np.sign(center) * max(0, abs(center) - se),
            ]
    return change


def bias(year, season, x):
    shift = estimate(x["met"])
    for j, key in enumerate(("median", "mean", "shrink")):
        for f, adjustment in zip(
            ("bias", "contrast"), adjusted(x, -shift[..., j]), strict=True
        ):
            yield f + key, apply(x, adjustment)


def aligned(x):
    W = init(x)[0][:, :, -1:]
    met = x["met"]
    seq = []
    for lag in range(3):
        # Same valid day, older cycle. Smooth in the issuing cycle's own clock.
        older = np.concatenate(
            [np.zeros((lag, met.shape[1])), met[: len(met) - lag]], axis=0
        )
        ref = smooth(W + (older[:, None, :1] - W) * x["alpha"][:, None] ** D)
        value = np.full_like(ref, np.nan)
        value[lag:, :, : 14 - lag] = (smooth(older[:, 1:])[:, None, :] - ref)[
            lag:, :, lag:
        ]
        seq.append(value)
    return np.array(seq)


def repeated(year, season, x):
    seq = aligned(x)
    a, b = seq[:2]
    same = np.sign(a) * np.minimum(abs(a), abs(b))
    mean = seq.mean(axis=0)
    rms = np.mean(seq**2, axis=0) ** 0.5
    for key, v in (
        ("mutual", np.where(a * b > 0, same, 0)),
        ("middle", np.median(seq, axis=0)),
        ("strength", mean * abs(mean) / np.where(rms > 0, rms, 1.0)),
    ):
        v = np.nan_to_num(v)
        yield key, apply(x, (0.5 - taper(x)) * heat(v, x))


def residue_fit(x):
    models = read("climate-coefficients.json")
    raw = read("air-history.json")
    weights = read("air-weights.json")
    names = x["names"]
    examples = {s: [] for s in names}
    for y in (2021, 2022):
        t = np.array(early(y))
        B = background(t - DAY / 2)
        met = np.array([proxy(i, raw) for i in t]) - B @ weights["air"]
        with np.load(BASE / f"climate-{y}.npz") as inputs:
            for j, s in enumerate(names):
                if not x["alpha"][j]:
                    continue
                a = daily(inputs[s], t) - B @ models[s]["wave"]
                error = a[1:] - x["alpha"][j] * a[:-1] - x["gain"][j] * met[1:]
                pairs = np.stack((error[:-1], error[1:]), -1)
                examples[s].append(pairs[np.isfinite(pairs).all(-1)])
    fitted = {}
    for s, pairs in examples.items():
        if not pairs:
            continue
        xy = np.vstack(pairs)
        x, y = xy.T
        r = np.corrcoef(x, y)[0, 1]
        fitted[s] = {
            "n": len(x),
            "r": float(np.clip(r, -1, 1)),
            "rms": np.mean(y * y) ** 0.5,
        }
    save("momentum-fits.json", fitted)


def residuals(x):
    w = init(x)[0]
    missed = np.full((*w.shape[:2], 3), np.nan)
    for i in range(3):
        q = w[:, :, 13 - i] - x["alpha"] * w[:, :, 12 - i]
        missed[i:, :, i] = q[i:] - x["gain"] * x["met"][: len(q) - i, :1]
    return np.where(x["active"][:, :, None], missed, np.nan)


def momentum(year, season, x):
    prev = get("momentum-fits.json")
    r = np.array([prev.get(s, {"r": 0})["r"] for s in x["names"]])
    e = residuals(x)
    mean = np.median(e, -1)
    group = np.full_like(mean, np.nan)
    for k in ("interior", "rivers"):
        ix = x[k]
        for j in ix:
            values = mean[:, ix[ix != j]]
            ok = np.isfinite(values).sum(1) >= 3
            if ok.any():
                group[ok, j] = np.nanmedian(values[ok], axis=1)
    shared = np.where(
        mean * group > 0, np.sign(mean) * np.minimum(abs(mean), abs(group)), 0.0
    )
    for name, start, coef in (
        ("autocorrelation", e[..., 0], r),
        ("trend", mean, x["alpha"]),
        ("accord", shared, x["alpha"]),
    ):
        h = np.zeros((*mean.shape, 15))
        for d in D:
            h[:, :, d] = x["alpha"] * h[:, :, d - 1] + coef**d * np.nan_to_num(start)
        from heat_age import lift

        yield name, apply(x, adjusted(x)[1] + 0.5 * lift(h))


if __name__ == "__main__":
    output("bias-trials", bias)
    output("consensus", repeated)
    residue_fit(next(scenarios())[-1])
    output("momentum", momentum)
