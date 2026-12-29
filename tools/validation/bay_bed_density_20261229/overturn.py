"""A field diagnostic for straining, with the preceding measured shear quarantined from the solvers."""

import json
from pathlib import Path

import numpy as np

from alternatives import assess
from bearing import stamp
from compare import prior
from fetch import MO, SITES, ST
from gradient import avg, chord, read, solve, unpack


def limited(t, u, ec, h, jump, sign=0):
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
        if sign and sign * previous * ec[i] <= 0:
            length_ratio = 1.0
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
    small = (0.95 * lo - 1.05 * up)[192:]
    lo = (avg(ec[a][:, 0]) - avg(ec[b][:, 0]))[192:] / length
    keep = np.isfinite(j + change + inst + regional + u + lo)
    p = np.where(keep, inst, np.nan)
    lag = np.where(keep, lo, np.nan)
    ref = solve(t, u, p, h, 1.0)
    np.testing.assert_allclose(limited(t, u, p, h, j * 0, 1), ref, atol=1e-12)
    methods = {
        "regional": solve(t, u, np.where(keep, regional, np.nan), h, 1.0),
        "neutral": ref,
        "length": limited(t, u, p, h, j),
        "stable": limited(t, u, p, h, j, 1),
        "opposite": limited(t, u, p, h, j, -1),
        "measured": limited(t, u, p, h, np.where(change > 0, j, 0.0)),
        "offset": limited(t, u, p, h, small, 1),
        "neutral25": solve(t, u, lag, h, 1.0),
        "stable25": limited(t, u, lag, h, j, 1),
    }
    out = assess(t, pair, methods)

    def oppose(delta):
        return keep & (abs(delta) >= abs(u) + 0.02)

    obs = (pair[:, 0] - pair[:, 1]) * 0.5
    target = oppose(obs)
    for i, r in enumerate(out["halves"]):
        k = keep & (np.arange(len(u)) // 1344 == i)
        if not k.any():
            continue
        r["correct"] = {
            name: int(sum(k & target & oppose(v) & (obs * v > 0)))
            for name, v in methods.items()
        }
        r["false"] = {name: r["opposite"][name] - n for name, n in r["correct"].items()}
        r["missed"] = {
            name: r["opposite"]["observed"] - n for name, n in r["correct"].items()
        }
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
    Path("overturn.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
