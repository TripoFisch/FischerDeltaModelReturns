"""A field diagnostic for straining, with the preceding measured shear quarantined from the solvers."""

import json
from pathlib import Path

import numpy as np

from alternatives import assess
from bearing import stamp
from compare import prior, stratified
from fetch import MO, SITES, ST
from gradient import chord, read, solve, unpack


def limited(t, u, ec, h, jump):
    distance = 1.0
    steady = False
    # Lower-minus-mean horizontal momentum. With equal layer thickness
    # the pressure drive is a quarter of g H times the density slope.
    drag = 9.81 / 50**2
    drive = 0.25 * 9.81 * h * (0.00075 / 1500.0) * ec / distance
    delta = np.full_like(u, np.nan)
    previous, stirring = 0.0, 0.0
    for i in range(len(t)):
        if not (np.isfinite(u[i]) and np.isfinite(drive[i])):
            previous, stirring = 0.0, 0.0
            continue
        dt = 60 * (t[i] - t[i - 1]) if i else 0
        if not i or not np.isfinite(delta[i - 1]):
            stirring = np.sqrt(drag) * abs(u[i])
            dt = 0
        # The mixing speed decays over the turnover time of the old eddy.
        eq = np.sqrt(drag) * abs(u[i])
        stirring += (eq - stirring) * (-np.expm1(-dt * max(stirring, eq) / h))
        freq = np.sqrt(9.81 * max(0.0, jump[i]) * 0.00075 / 1500 / (0.5 * h))
        length_ratio = min(1.0, stirring / (freq * 0.1 * h)) if freq > 0 else 1.0
        rate = 8 * stirring / (15 * h) * length_ratio
        # With v=u+delta solve A*v + B*abs(v)*v = D exactly for fixed u.
        # The steady control drops only the shear tendency.
        if dt or steady:
            inv = 0.0 if steady else 1.0 / dt
            a, b = inv + rate, drag / h
            d = drive[i] + inv * previous + a * u[i]
            previous = 2 * d / max(1e-12, a + np.sqrt(a * a + 4 * b * abs(d))) - u[i]
        delta[i] = previous
    return delta


def observations(pair, inst, change, valid):
    delta = 0.5 * (pair[:, 0] - pair[:, 1])
    u = pair.mean(1)
    driver = 1800 * np.roll(delta * inst, 1)
    driver[0] = np.nan
    out = []
    for k in range(2):
        r = {}
        for name, q in [
            ("flood", u >= 0.05),
            ("slack", abs(u) < 0.05),
            ("ebb", u <= -0.05),
        ]:
            good = valid & q & (np.arange(len(u)) // 1344 == k) & np.isfinite(driver)
            if not good.any():
                continue
            x = driver[good]
            y = change[good]
            r[name] = {
                "n": len(x),
                "same_sign": int(sum(x * y > 0)),
                "growing": int(sum(y > 0)),
                "strain_abs": abs(x).mean(),
                "measured_abs": abs(y).mean(),
                "strain": x.mean(),
                "measured": y.mean(),
            }
        out.append(r)
    return out


def test(m, s, t, regional, ec, profiles):
    pair = np.load(ST / (s + m + ".npy"))
    h = profiles[s][m]["sampled_m"]
    u = pair.mean(1)
    a, b = ("CM31", "TOL") if s == "TOL" else ("CM24", "CM31")
    _, length = chord(a, b)
    inst = (ec[a][192:, 0] - ec[b][192:, 0]) / length
    lo, up = ec[s].T
    jump = lo - up
    j = jump[192:]
    change = j - jump[191:-1]
    hour = j - jump[188:-4]
    small = (0.95 * lo - 1.05 * up)[192:]
    keep = np.isfinite(j + change + hour + inst + regional + u)
    p = np.where(keep, inst, np.nan)
    ref = solve(t, u, p, h, 1.0)
    np.testing.assert_allclose(limited(t, u, p, h, j * 0), ref, atol=1e-12)
    methods = {
        "regional": solve(t, u, np.where(keep, regional, np.nan), h, 1.0),
        "neutral": ref,
        "critical": stratified(t, u, p, h, 1.0, j),
        "growth": stratified(t, u, p, h, 1.0, np.where(change > 0, j, 0.0)),
        "hour": stratified(t, u, p, h, 1.0, np.where(hour > 0, j, 0.0)),
        "decay": stratified(t, u, p, h, 1.0, np.where(change < 0, j, 0.0)),
        "length": limited(t, u, p, h, j),
        "offset": limited(t, u, p, h, small),
    }
    out = assess(t, pair, methods)
    out["strain"] = observations(pair, inst, change, keep)
    return out


def main():
    profiles, series, receipts = read("bearing"), read("sensors"), read("water")
    report = {}
    for m in MO:
        t = stamp(m + "-01") + np.arange(2688) * 15
        sea, _ = prior("MRZ", m, t)
        land, _ = prior("MAL", m, t)
        ec = {k: unpack(m, k, series, receipts)[0] for k in SITES}
        for s in ("CM24", "TOL"):
            if "full" in profiles[s][m]:
                report[m + "-" + s] = test(m, s, t, (sea - land) / 30000, ec, profiles)
    Path("strain.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
