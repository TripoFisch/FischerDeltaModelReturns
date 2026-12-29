"""Prior calibration, water passage and complementary signal components."""

import readout as earlier_run
from readout import (
    BANDS as BANDS,
    HERE,
    SCR,
    SHORT as SHORT,
    digest,
    earlier,
    json,
    labels as labels,
    np,
    old as old,
    pd as pd,
    physical,
    pr as pr,
    prior_inputs,
    route,
    save,
    stresses,
    uniform_filter1d,
)

proxy = SCR / "secondread"
proxy.mkdir(exist_ok=True)


def blend(c, src, meta, physical_stress):
    t, y, n, clock, field = prior_inputs(c, "restartstrongrecent")
    start = clock[0] - 900
    lead = (clock - start)[:, None] / 3600
    path, length, flip, back, cross = route(c)
    with np.load(SCR / (c + "-motion.npz")) as ref:
        half = np.maximum(1.0e-6, ref["amp"])
    A = src["steady_ideal_tide"]
    B = src["meter_harmonic"]
    valid = np.isfinite(B)
    B = np.where(valid, B, A)
    weights = np.zeros(43)
    for r in meta["issues"]:
        weights[r["index"]] = r["weight"]
    S = {}
    for st in stresses:
        impulse = (
            src["steady_" + st + "_impulse"]
            if st == "ideal"
            else physical_stress[st][1]
        )
        front = src["steady_" + st + "_tide"]
        step = front - impulse
        recent = np.ones(43)
        movement = np.zeros(43)
        spread = np.zeros(43)
        width = np.zeros(43)
        drift = np.zeros(43)
        for j in range(43):
            it = earlier(t, y[:, j], start, "ideal" if st == "spike" else st)
            if it is None:
                continue
            h, z = it
            if st == "spike":
                z[-1] *= 1.30
            now = z[h > -25]
            recent[j] = max(1.0, now.mean())
            movement[j] = abs(now.mean() - z.mean())
            spread[j] = now.std()
            width[j] = np.ptp(z)
            drift[j] = now.mean() - field[:100, j].mean()
        if st == "ideal":
            amplitude = spread.copy()
            rng = width.copy()
            gap = drift.copy()
        mx = abs(step).max(axis=0)
        base = 0.03 * recent
        # Subtract the scale before applying the same pulse response.
        age = -np.expm1(-lead / 6.2103) * np.exp(-lead / 12.4206)
        f = np.maximum(0.0, 1.0 - base * age.max() / np.maximum(mx, 1e-12))
        box = dict(
            quiet=f,
            short=np.exp(-lead / 12.4206),
            active=(movement > base),
            limit=np.minimum(1.0, spread * age.max() / np.maximum(mx, 1e-12)),
            off=0.0,
        )
        for k, v in box.items():
            S["input_" + st + "_" + k] = impulse + v * step
    filt = lambda z: uniform_filter1d(z, 99, axis=0, mode="reflect")
    a, b = filt(A), filt(B)
    bg = 0.5 * (b - a)
    tide = 0.5 * (B - A) - bg
    np.testing.assert_allclose(A + bg + tide, (A + B) * 0.5, atol=1e-8)
    aa = (A - a)[:100].std(axis=0)
    ab = (B - b)[:100].std(axis=0)
    w = abs(ab - amplitude) < abs(aa - amplitude)
    wash = abs(a - a[0]) / np.maximum(1.0, rng)
    halfwave = (B - A) * 0.5
    dist = abs(path) / half
    signal = ab * ab / (ab**2 + amplitude**2 + 1.0e-9)
    anchor = np.sign(bg) * np.minimum(abs(bg), abs(gap)) * (gap * bg > 0)
    response = dict(
        both=halfwave,
        level=bg,
        phase=tide,
        local=tide * w,
        amp=bg + tide * w,
        trust=halfwave * weights,
        noise=halfwave * signal,
        inverse=halfwave * (1 - weights),
        small=halfwave * 0.25,
        range=halfwave / (1 + wash**2),
        clip=np.clip(halfwave, -rng * 0.5, rng * 0.5),
        early=halfwave * np.exp(-lead / 24.8412),
        retreat=halfwave * np.exp(-lead / 168.0),
        recent=anchor,
        revisit=anchor * np.exp(-dist),
        flush=anchor * np.exp(-length / half),
        variance=anchor / (1 + wash**2),
        net=anchor * np.exp(-np.maximum.accumulate(dist, axis=0)),
        none=bg * 0,
    )
    for k, v in response.items():
        S["comb_" + k] = np.where(valid, np.maximum(0.0, A + v), A)
    np.testing.assert_array_equal(S["comb_none"], A)
    # The known half blend has a second prior availability gate.
    use = np.isfinite(B) & (rng > 0)
    np.testing.assert_allclose(S["comb_both"][use], src["mixed_equal"][use], atol=1e-8)
    return S


def run():
    lock = json.loads((HERE / "common-readout.json").read_bytes())
    reports = {}
    for c, row in lock.items():
        with np.load(earlier_run.proxy / (c + ".npz")) as f:
            src = dict(f.items())
        assert {k: digest(a) for k, a in src.items()} == row["hash"]
        physical_stress = physical(c, "restartstrongrecent")
        z = blend(c, src, row, physical_stress)
        z["steady_ideal_tide"] = src["steady_ideal_tide"]
        for k, s in z.items():
            assert np.isfinite(s).all() and s.min() >= 0
        np.savez_compressed(proxy / (c + ".npz"), **z)
        reports[c] = dict(hash={k: digest(a) for k, a in z.items()})
    save("second-readout.json", reports)


if __name__ == "__main__":
    run()
