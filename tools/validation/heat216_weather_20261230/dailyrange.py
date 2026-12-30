"""Transfer slow donor increments and recover local thermal harmonics."""

import numpy as np
from campaign import LAYOUT, TARGETS, report
from gapbridge import predictors
from heatimpulse import evolve, infer, response
from networklag import clip, latest, regular, setup, transferred
from thermfront import centre

TIDE = 12.4206
MODES = ("combined", "diurnal", "lunar", "solar")
METHODS = (
    "channel",
    "damped",
    "local4",
    "hold4",
    *[k + str(h) for h in (0, 4) for k in ("unchanged", *MODES)],
)


def basis(hours):
    diurnal = 2 * np.pi * hours / 24
    tidal = 2 * np.pi * hours / TIDE
    return np.column_stack(
        (
            np.ones(len(hours)),
            hours / 24,
            np.sin(diurnal),
            np.cos(diurnal),
            np.sin(tidal),
            np.cos(tidal),
        )
    )


def fit(hours, observations):
    keep = np.isfinite(observations)
    t = hours[keep]
    b = basis(t)
    y = observations[keep]
    # Each quarter belongs to the hour ending at its upper integral hour.
    _, inv, n = np.unique(np.ceil(t), return_inverse=True, return_counts=True)
    if len(n) < 120:
        return None
    weight = 1 / np.sqrt(n[inv])
    y0, _, rank, v = np.linalg.lstsq(b * weight[:, None], y * weight, rcond=None)
    if rank != 6 or not np.isfinite(y0).all() or v[0] >= 1000 * v[-1]:
        return None
    return y0, len(n), float(v[0] / v[-1])


def radiance(sun, n):
    assert len(sun) == 672 + n
    if not np.isfinite(sun).all() or np.min(sun) < 0 or np.mean(sun[:672]) <= 0:
        return None
    out = np.ones(n)
    for start in range(0, n, 96):
        # Compare the same phases, including partial final days.
        phase = sun[:672].reshape(7, 96)[:, : min(96, n - start)]
        recent = phase.mean()
        if recent <= 0:
            return None
        out[start : start + 96] = sun[672 + start : 672 + start + 96].mean() / recent
    return out


def fast_terms(hours, last, coef, scale):
    b = basis(np.r_[last, hours])
    solar = b[:, 2:4] @ coef[2:4]
    lunar = b[:, 4:6] @ coef[4:6]
    a = solar[1:] - solar[0]
    t = lunar[1:] - lunar[0]
    return {
        "combined": a + t,
        "diurnal": a,
        "lunar": t,
        "solar": scale * solar[1:] - solar[0] + t if scale is not None else None,
    }


def predict(x, data, h, z):
    issue = int(x["history"][-1])
    cut = issue - h * 3600
    past = clip(x["history"], z, cut)
    times = (x["history"] - issue) / 3600
    leads = (x["times"] - issue) / 3600
    scale = radiance(data["air"][:, 3], len(leads))
    donors = regular(data, past) if not h else predictors(data, past, 4 * h)[0]["model"]
    cols = {LAYOUT[s]["channel"]: j for j, s in enumerate(TARGETS)}
    q = infer(x, donors, cols)
    log = {
        "cutoff": cut,
        "donors": sorted(donors),
        "targets": {},
        "scale": [float(scale.min()), float(scale.max())]
        if scale is not None
        else None,
    }
    preds = {}
    for j, s in enumerate(TARGETS):
        last, v = latest(x["history"], past[:, j], cut)
        if last is None:
            continue
        donors_here = sorted(set(donors) - {LAYOUT[s]["channel"]})
        y = x["temperature"][:, j]
        energy = x["remaining"][:, j]
        loc, damped = transferred(y, v, energy, [donors[k] for k in donors_here])
        out = (
            {"channel": y, "damped": damped}
            if not h
            else {"hold4": np.full_like(y, v), "local4": loc}
        )
        inputs = {"peers": len(donors_here), "last": last, "fallback": []}
        log["targets"][s] = inputs
        fit_result = fit(times, past[:, j])
        base = loc
        terms = {}
        if len(donors_here) >= 3:
            terms0 = np.median([q[k]["tendency"] for k in donors_here], axis=0)
            a, _ = response(x["derivative"][:, j], x["depth"][:, j])
            slow = evolve(terms0, a, np.ones_like(a))
            fast = y - centre(y)
            base = y + energy * (v + (fast - fast[0]) + slow - y)
            if fit_result:
                b, bins, condition = fit_result
                terms = fast_terms(leads, (last - issue) / 3600, b, scale)
                inputs.update(
                    hours=bins,
                    condition=condition,
                    diurnal=float(np.linalg.norm(b[2:4])),
                    tidal=float(np.linalg.norm(b[4:6])),
                )
        out["unchanged" + str(h)] = base
        for k in MODES:
            name = k + str(h)
            candidate = (
                None if terms.get(k) is None else y + energy * (v + terms[k] + slow - y)
            )
            if (
                candidate is None
                or not np.isfinite(candidate).all()
                or candidate.min() < -2
                or candidate.max() > 45
            ):
                out[name] = base
                inputs["fallback"].append(k)
            else:
                out[name] = candidate
        preds[s] = out
    return preds, log


def compute(d):
    proof, x, data = setup(d)
    p, proof["fresh"] = predict(x, data, 0, x["observed"])
    q, proof["late"] = predict(x, data, 4, x["observed"])
    poisoned = x["observed"].copy()
    poisoned[-16:, :] = 987.65
    z, rec = predict(x, data, 4, poisoned)
    assert rec == proof["late"] and q.keys() == z.keys()
    for s, out in q.items():
        for k, v in out.items():
            np.testing.assert_array_equal(v, z[s][k])
    return (
        {s: {k: (out | q[s])[k] for k in METHODS} for s, out in p.items() if s in q},
        x["times"],
        proof,
    )


if __name__ == "__main__":
    report("dailyrange", METHODS, compute)
